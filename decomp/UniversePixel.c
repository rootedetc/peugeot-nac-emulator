// decompiled from: libUniversePlugin_Pixel.so arch=ARM/little/32/v8
//==== _init @ 0001b744 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_0001bc84();
  return iVar1;
}



//==== entry @ 0001bc14 size=104

void processEntry entry(void)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  qInitResources_QmlFiles();
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  __aeabi_atexit(&DAT_003e7aa8,&LAB_0002e9a0,&DAT_003e7aa0);
  return;
}



//==== FUN_0001bc84 @ 0001bc84 size=40

/* WARNING: Removing unreachable block (ram,0x0001bc98) */

void FUN_0001bc84(void)

{
  __gmon_start__();
  return;
}



//==== FUN_0001bca8 @ 0001bca8 size=68

/* WARNING: Removing unreachable block (ram,0x0001bcd4) */
/* WARNING: Removing unreachable block (ram,0x0001bce0) */
/* WARNING: Removing unreachable block (ram,0x0001bce4) */

void FUN_0001bca8(void)

{
  return;
}



//==== _FINI_0 @ 0001bd58 size=84

void _FINI_0(void)

{
  if (_edata == '\0') {
    __cxa_finalize(DAT_003e7aa0);
    FUN_0001bca8();
    _edata = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 0001bdc0 size=136

/* WARNING: Removing unreachable block (ram,0x0001bd2c) */
/* WARNING: Removing unreachable block (ram,0x0001bd38) */
/* WARNING: Removing unreachable block (ram,0x0001bd3c) */

void _INIT_0(void)

{
  if (DAT_003e6488 != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



//==== getUniverseName @ 0001be08 size=88

void getUniverseName(undefined4 *param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = __stack_chk_guard;
  uVar2 = QString::fromAscii_helper("Pixel",5);
  *param_1 = uVar2;
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== getAmbiance @ 0001be6c size=1900

void getAmbiance(uint param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  undefined4 uVar3;
  int iVar4;
  QObject *this;
  QTextStream *local_4c;
  QDebug local_48 [4];
  QTextStream *local_44;
  QTextStream *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  switch(param_1) {
  case 0:
    this = operator_new(0x514);
    settings_2571_Label_SkinName_Pixel_ambiance_1::settings_2571_Label_SkinName_Pixel_ambiance_1
              ((settings_2571_Label_SkinName_Pixel_ambiance_1 *)this);
    break;
  case 1:
    this = operator_new(0x514);
    settings_2571_Label_SkinName_Pixel_ambiance_2::settings_2571_Label_SkinName_Pixel_ambiance_2
              ((settings_2571_Label_SkinName_Pixel_ambiance_2 *)this);
    break;
  case 2:
    this = operator_new(0x514);
    settings_2571_Label_SkinName_Pixel_ambiance_3::settings_2571_Label_SkinName_Pixel_ambiance_3
              ((settings_2571_Label_SkinName_Pixel_ambiance_3 *)this);
    break;
  case 3:
    this = operator_new(0x514);
    settings_2571_Label_SkinName_Pixel_ambiance_4::settings_2571_Label_SkinName_Pixel_ambiance_4
              ((settings_2571_Label_SkinName_Pixel_ambiance_4 *)this);
    break;
  case 4:
    this = operator_new(0x514);
    settings_2571_Label_SkinName_Pixel_ambiance_5::settings_2571_Label_SkinName_Pixel_ambiance_5
              ((settings_2571_Label_SkinName_Pixel_ambiance_5 *)this);
    break;
  case 5:
    this = operator_new(0x514);
    settings_2571_Label_SkinName_Pixel_ambiance_6::settings_2571_Label_SkinName_Pixel_ambiance_6
              ((settings_2571_Label_SkinName_Pixel_ambiance_6 *)this);
    break;
  case 6:
    this = operator_new(0xc);
    QObject::QObject(this,(QObject *)0x0);
    *(undefined ***)this = &PTR_metaObject_003e6fe8;
    uVar3 = QString::fromAscii_helper("ambiance_1/",0xb);
    *(undefined4 *)(this + 8) = uVar3;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar2 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4aa20);
    QTextStream::operator<<(pQVar2,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_0001c51c:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar4 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001c51c;
    }
    if (local_40[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  case 7:
    this = operator_new(0xc);
    QObject::QObject(this,(QObject *)0x0);
    *(undefined ***)this = &PTR_metaObject_003e7048;
    uVar3 = QString::fromAscii_helper("ambiance_1/",0xb);
    *(undefined4 *)(this + 8) = uVar3;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar2 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4aa4c);
    QTextStream::operator<<(pQVar2,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_0001c530:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar4 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001c530;
    }
    if (local_40[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  case 8:
    this = operator_new(0x514);
    ambiance_BOOST_name::ambiance_BOOST_name((ambiance_BOOST_name *)this);
    break;
  case 9:
    this = operator_new(0x514);
    ambiance_RELAX_name::ambiance_RELAX_name((ambiance_RELAX_name *)this);
    break;
  case 10:
    this = operator_new(0xc);
    QObject::QObject(this,(QObject *)0x0);
    *(undefined ***)this = &PTR_metaObject_003e70a8;
    uVar3 = QString::fromAscii_helper("ambiance_1/",0xb);
    *(undefined4 *)(this + 8) = uVar3;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar2 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4aa78);
    QTextStream::operator<<(pQVar2,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_0001c544:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar4 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001c544;
    }
    if (local_40[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  default:
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::warning();
    pQVar2 = local_44;
    QString::fromUtf8_helper((char *)&local_40,0x4aaa4);
    QTextStream::operator<<(pQVar2,(QString *)&local_40);
    if (*(int *)local_40 == 0) {
LAB_0001c508:
      QArrayData::deallocate((QArrayData *)local_40,2,4);
    }
    else if (*(int *)local_40 != -1) {
      do {
        iVar4 = *(int *)local_40;
        bVar1 = (bool)hasExclusiveAccess(local_40);
      } while (!bVar1);
      *(int *)local_40 = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001c508;
    }
    if (local_44[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_44,' ');
    }
    pQVar2 = local_44;
    QString::fromUtf8_helper((char *)&local_3c,0x4b4bc);
    QTextStream::operator<<(pQVar2,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_0001c4c0:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar4 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001c4c0;
    }
    if (local_44[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_44,' ');
    }
    QTextStream::operator<<(local_44,param_1);
    if (local_44[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_44,' ');
    }
    this = (QObject *)0x0;
    QDebug::~QDebug((QDebug *)&local_44);
  }
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  local_38 = 2;
  local_28 = "default";
  QMessageLogger::debug();
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_40,0x4aaa4);
  QTextStream::operator<<(pQVar2,(QString *)&local_40);
  if (*(int *)local_40 == 0) {
LAB_0001c038:
    QArrayData::deallocate((QArrayData *)local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar4 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001c038;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_3c,0x4b4fc);
  QTextStream::operator<<(pQVar2,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_0001c094;
    do {
      iVar4 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0001c094;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_0001c094:
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  *(int *)(local_4c + 0xc) = *(int *)(local_4c + 0xc) + 1;
  operator<<((QDebug *)&local_44,local_48,this);
  QDebug::~QDebug((QDebug *)&local_44);
  QDebug::~QDebug(local_48);
  QDebug::~QDebug((QDebug *)&local_4c);
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== getAmbianceName @ 0001c740 size=2016

void getAmbianceName(QString *param_1,uint param_2)

{
  bool bVar1;
  QTextStream *pQVar2;
  int iVar3;
  QTextStream *local_78;
  QTextStream *local_74;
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
  QArrayData *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  *(undefined4 **)param_1 = &QArrayData::shared_null;
  switch(param_2) {
  case 0:
    QString::fromUtf8_helper((char *)&local_70,0x4b508);
    QString::operator=(param_1,(QString *)&local_70);
    local_4c = local_70;
    if (*(int *)local_70 == 0) {
LAB_0001c84c:
      QArrayData::deallocate(local_4c,2,4);
    }
    else if (*(int *)local_70 != -1) {
      do {
        iVar3 = *(int *)local_70;
        bVar1 = (bool)hasExclusiveAccess(local_70);
      } while (!bVar1);
      *(int *)local_70 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c84c;
    }
    break;
  case 1:
    QString::fromUtf8_helper((char *)&local_6c,0x4b538);
    QString::operator=(param_1,(QString *)&local_6c);
    local_4c = local_6c;
    if (*(int *)local_6c == 0) goto LAB_0001c84c;
    if (*(int *)local_6c != -1) {
      do {
        iVar3 = *(int *)local_6c;
        bVar1 = (bool)hasExclusiveAccess(local_6c);
      } while (!bVar1);
      *(int *)local_6c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c84c;
    }
    break;
  case 2:
    QString::fromUtf8_helper((char *)&local_68,0x4b568);
    QString::operator=(param_1,(QString *)&local_68);
    local_4c = local_68;
    if (*(int *)local_68 == 0) goto LAB_0001c84c;
    if (*(int *)local_68 != -1) {
      do {
        iVar3 = *(int *)local_68;
        bVar1 = (bool)hasExclusiveAccess(local_68);
      } while (!bVar1);
      *(int *)local_68 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c84c;
    }
    break;
  case 3:
    QString::fromUtf8_helper((char *)&local_64,0x4b598);
    QString::operator=(param_1,(QString *)&local_64);
    local_4c = local_64;
    if (*(int *)local_64 == 0) goto LAB_0001c84c;
    if (*(int *)local_64 != -1) {
      do {
        iVar3 = *(int *)local_64;
        bVar1 = (bool)hasExclusiveAccess(local_64);
      } while (!bVar1);
      *(int *)local_64 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c84c;
    }
    break;
  case 4:
    QString::fromUtf8_helper((char *)&local_60,0x4b5c8);
    QString::operator=(param_1,(QString *)&local_60);
    local_4c = local_60;
    if (*(int *)local_60 == 0) goto LAB_0001c84c;
    if (*(int *)local_60 != -1) {
      do {
        iVar3 = *(int *)local_60;
        bVar1 = (bool)hasExclusiveAccess(local_60);
      } while (!bVar1);
      *(int *)local_60 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c84c;
    }
    break;
  case 5:
    QString::fromUtf8_helper((char *)&local_5c,0x4b5f8);
    QString::operator=(param_1,(QString *)&local_5c);
    local_4c = local_5c;
    if (*(int *)local_5c == 0) goto LAB_0001c84c;
    if (*(int *)local_5c != -1) {
      do {
        iVar3 = *(int *)local_5c;
        bVar1 = (bool)hasExclusiveAccess(local_5c);
      } while (!bVar1);
      *(int *)local_5c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c84c;
    }
    break;
  case 6:
    QString::fromUtf8_helper((char *)&local_58,0x4b628);
    QString::operator=(param_1,(QString *)&local_58);
    local_4c = local_58;
    if (*(int *)local_58 == 0) goto LAB_0001c84c;
    if (*(int *)local_58 != -1) {
      do {
        iVar3 = *(int *)local_58;
        bVar1 = (bool)hasExclusiveAccess(local_58);
      } while (!bVar1);
      *(int *)local_58 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c84c;
    }
    break;
  case 7:
    QString::fromUtf8_helper((char *)&local_54,0x4b63c);
    QString::operator=(param_1,(QString *)&local_54);
    local_4c = local_54;
    if (*(int *)local_54 == 0) goto LAB_0001c84c;
    if (*(int *)local_54 != -1) {
      do {
        iVar3 = *(int *)local_54;
        bVar1 = (bool)hasExclusiveAccess(local_54);
      } while (!bVar1);
      *(int *)local_54 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c84c;
    }
    break;
  case 8:
    QString::fromUtf8_helper((char *)&local_50,0x4b650);
    QString::operator=(param_1,(QString *)&local_50);
    local_4c = local_50;
    if (*(int *)local_50 == 0) goto LAB_0001c84c;
    if (*(int *)local_50 != -1) {
      do {
        iVar3 = *(int *)local_50;
        bVar1 = (bool)hasExclusiveAccess(local_50);
      } while (!bVar1);
      *(int *)local_50 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c84c;
    }
    break;
  case 9:
    QString::fromUtf8_helper((char *)&local_4c,0x4b664);
    QString::operator=(param_1,(QString *)&local_4c);
    if (*(int *)local_4c == 0) goto LAB_0001c84c;
    if (*(int *)local_4c != -1) {
      do {
        iVar3 = *(int *)local_4c;
        bVar1 = (bool)hasExclusiveAccess(local_4c);
      } while (!bVar1);
      *(int *)local_4c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c84c;
    }
    break;
  case 10:
    QString::fromUtf8_helper((char *)&local_38,0x4b678);
    QString::operator=(param_1,(QString *)&local_38);
    if (*(int *)local_38 == 0) {
LAB_0001c808:
      QArrayData::deallocate(local_38,2,4);
    }
    else if (*(int *)local_38 != -1) {
      do {
        iVar3 = *(int *)local_38;
        bVar1 = (bool)hasExclusiveAccess(local_38);
      } while (!bVar1);
      *(int *)local_38 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001c808;
    }
    break;
  default:
    local_38 = (QArrayData *)0x2;
    local_28 = "default";
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::warning();
    pQVar2 = local_78;
    QString::fromUtf8_helper((char *)&local_48,0x4aac4);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0001ceb0:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar3 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001ceb0;
    }
    if (local_78[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_78,' ');
    }
    pQVar2 = local_78;
    QString::fromUtf8_helper((char *)&local_44,0x4b4bc);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0001ce40:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar3 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0001ce40;
    }
    if (local_78[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_78,' ');
    }
    QTextStream::operator<<(local_78,param_2);
    if (local_78[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_78,' ');
    }
    QDebug::~QDebug((QDebug *)&local_78);
  }
  local_34 = 0;
  local_28 = "default";
  local_30 = 0;
  local_38 = (QArrayData *)0x2;
  local_2c = 0;
  QMessageLogger::debug();
  pQVar2 = local_74;
  QString::fromUtf8_helper((char *)&local_40,0x4aac4);
  QTextStream::operator<<(pQVar2,(QString *)&local_40);
  if (*(int *)local_40 == 0) {
LAB_0001c8cc:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001c8cc;
  }
  if (local_74[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_74,' ');
  }
  pQVar2 = local_74;
  QString::fromUtf8_helper((char *)&local_3c,0x4b4fc);
  QTextStream::operator<<(pQVar2,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_0001c928;
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0001c928;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_0001c928:
  if (local_74[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_74,' ');
  }
  QDebug::putString((QChar *)&local_74,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (local_74[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_74,' ');
  }
  QDebug::~QDebug((QDebug *)&local_74);
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== ~QString @ 0001d048 size=140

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
    if (*(int *)pQVar3 == -1) goto LAB_0001d088;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0001d088;
    pQVar3 = *(QArrayData **)this;
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0001d088:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== QColor @ 0001d0dc size=192

/* QColor::QColor(char const*) */

void __thiscall QColor::QColor(QColor *this,char *param_1)

{
  bool bVar1;
  int iVar2;
  size_t sVar3;
  QArrayData *pQVar4;
  int iVar5;
  
  iVar2 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    sVar3 = 0;
  }
  else {
    sVar3 = strlen(param_1);
  }
  pQVar4 = (QArrayData *)QString::fromLatin1_helper(param_1,sVar3);
  ::QColor::setNamedColor((QString *)this);
  if (*(int *)pQVar4 != 0) {
    if (*(int *)pQVar4 == -1) goto LAB_0001d150;
    do {
      iVar5 = *(int *)pQVar4;
      bVar1 = (bool)hasExclusiveAccess(pQVar4);
    } while (!bVar1);
    *(int *)pQVar4 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_0001d150;
  }
  QArrayData::deallocate(pQVar4,2,4);
LAB_0001d150:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== settings_2571_Label_SkinName_Pixel_ambiance_1 @ 0001d1b0 size=5260

/* settings_2571_Label_SkinName_Pixel_ambiance_1::settings_2571_Label_SkinName_Pixel_ambiance_1() */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_1::settings_2571_Label_SkinName_Pixel_ambiance_1
          (settings_2571_Label_SkinName_Pixel_ambiance_1 *this)

{
  bool bVar1;
  QTextStream *this_00;
  undefined4 uVar2;
  int iVar3;
  QTextStream *local_c0;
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
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(undefined ***)this = &PTR_metaObject_003e7348;
  uVar2 = QString::fromAscii_helper("ambiance_1/common_util/",0x17);
  *(undefined4 *)(this + 8) = uVar2;
  uVar2 = QString::fromAscii_helper("1.1",3);
  *(undefined4 *)(this + 0xc) = uVar2;
  uVar2 = QString::fromAscii_helper("0.8",3);
  *(undefined4 *)(this + 0x10) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot",7);
  *(undefined4 *)(this + 0x14) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot Light",0xd);
  *(undefined4 *)(this + 0x18) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed",0x11);
  *(undefined4 *)(this + 0x1c) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed Thin",0x16);
  *(undefined4 *)(this + 0x20) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_1/",0xb);
  *(undefined4 *)(this + 0x24) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_1/PICTOS_tactile/",0x1a);
  *(undefined4 *)(this + 0x28) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_1/PICTOS_disable/",0x1a);
  *(undefined4 *)(this + 0x2c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_1/PICTOS_click/",0x18);
  *(undefined4 *)(this + 0x30) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_1/PICTOS_info/",0x17);
  *(undefined4 *)(this + 0x34) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_1/POI_tactile/",0x17);
  *(undefined4 *)(this + 0x38) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_1/POI_click/",0x15);
  *(undefined4 *)(this + 0x3c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_1/POI_disable/",0x17);
  *(undefined4 *)(this + 0x40) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_1/POI_info/",0x14);
  *(undefined4 *)(this + 0x44) = uVar2;
  uVar2 = QString::fromAscii_helper("",0);
  *(undefined4 *)(this + 0x48) = uVar2;
  uVar2 = QString::fromAscii_helper("_click",6);
  *(undefined4 *)(this + 0x4c) = uVar2;
  uVar2 = QString::fromAscii_helper("_disable",8);
  *(undefined4 *)(this + 0x50) = uVar2;
  *(undefined2 *)(this + 0x54) = 0x18;
  *(undefined2 *)(this + 0x80) = 0x18;
  *(undefined2 *)(this + 0x56) = 0x1f;
  *(undefined2 *)(this + 0x86) = 0x1f;
  *(undefined2 *)(this + 0x58) = 8;
  *(undefined2 *)(this + 0x5a) = 2;
  *(undefined2 *)(this + 0x5c) = 0x8c;
  *(undefined2 *)(this + 0x6a) = 0x8c;
  *(undefined2 *)(this + 0x5e) = 0;
  *(undefined2 *)(this + 0x60) = 0;
  *(undefined2 *)(this + 0x66) = 0;
  *(undefined2 *)(this + 0x68) = 0;
  *(undefined2 *)(this + 0x6c) = 0;
  *(undefined2 *)(this + 0x62) = 0xb4;
  *(undefined2 *)(this + 100) = 0x3c;
  *(undefined2 *)(this + 0x6e) = 10;
  *(undefined2 *)(this + 0x70) = 0xc;
  *(undefined2 *)(this + 0x72) = 0xe;
  *(undefined2 *)(this + 0x74) = 0x10;
  *(undefined2 *)(this + 0x76) = 0x12;
  *(undefined2 *)(this + 0x78) = 0x13;
  *(undefined2 *)(this + 0x7a) = 0x14;
  *(undefined2 *)(this + 0x7c) = 0x15;
  *(undefined2 *)(this + 0x7e) = 0x16;
  *(undefined2 *)(this + 0x82) = 0x1a;
  *(undefined2 *)(this + 0x84) = 0x1e;
  *(undefined2 *)(this + 0x88) = 0x21;
  *(undefined2 *)(this + 0x8a) = 0x22;
  *(undefined2 *)(this + 0x8c) = 0x24;
  *(undefined2 *)(this + 0x8e) = 0x26;
  *(undefined2 *)(this + 0x90) = 0x2a;
  *(undefined2 *)(this + 0x92) = 0x30;
  *(undefined2 *)(this + 0x94) = 0x34;
  *(undefined2 *)(this + 0x98) = 0x38;
  *(undefined2 *)(this + 0xb2) = 700;
  *(undefined2 *)(this + 0xd0) = 700;
  *(undefined2 *)(this + 0x96) = 0x36;
  *(undefined2 *)(this + 0x9a) = 0x3a;
  *(undefined2 *)(this + 0x9c) = 1;
  *(undefined2 *)(this + 0x9e) = 1;
  *(undefined2 *)(this + 0xa0) = 1;
  *(undefined2 *)(this + 0xa2) = 1;
  *(undefined2 *)(this + 0xa4) = 0x32;
  *(undefined2 *)(this + 0xc2) = 0x32;
  *(undefined2 *)(this + 0xa6) = 100;
  *(undefined2 *)(this + 0xc4) = 100;
  *(undefined2 *)(this + 0xa8) = 200;
  *(undefined2 *)(this + 0xc6) = 200;
  *(undefined2 *)(this + 0xaa) = 300;
  *(undefined2 *)(this + 200) = 300;
  *(undefined2 *)(this + 0xac) = 400;
  *(undefined2 *)(this + 0xca) = 400;
  *(undefined2 *)(this + 0xae) = 500;
  *(undefined2 *)(this + 0xcc) = 500;
  *(undefined2 *)(this + 0xb0) = 600;
  *(undefined2 *)(this + 0xce) = 600;
  *(undefined2 *)(this + 0xb6) = 900;
  *(undefined2 *)(this + 0xd4) = 900;
  *(undefined2 *)(this + 0xb4) = 800;
  *(undefined2 *)(this + 0xd2) = 800;
  *(undefined2 *)(this + 0xb8) = 1000;
  *(undefined2 *)(this + 0xd6) = 1000;
  *(undefined2 *)(this + 0xba) = 0x44c;
  *(undefined2 *)(this + 0xbc) = 0x4b0;
  *(undefined2 *)(this + 0xbe) = 0x514;
  *(undefined2 *)(this + 0xc0) = 2000;
  *(undefined2 *)(this + 0xd8) = 0x44c;
  *(undefined2 *)(this + 0xda) = 0x4b0;
  *(undefined2 *)(this + 0xdc) = 0x514;
  *(undefined2 *)(this + 0xe2) = 2000;
  *(undefined2 *)(this + 0xde) = 0x578;
  *(undefined2 *)(this + 0xe0) = 0x5dc;
  local_bc = (QArrayData *)QString::fromLatin1_helper("#058fe6",7);
  QColor::setNamedColor((QString *)(this + 0xe4));
  if (*(int *)local_bc == 0) {
LAB_0001d57c:
    QArrayData::deallocate(local_bc,2,4);
  }
  else if (*(int *)local_bc != -1) {
    do {
      iVar3 = *(int *)local_bc;
      bVar1 = (bool)hasExclusiveAccess(local_bc);
    } while (!bVar1);
    *(int *)local_bc = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d57c;
  }
  local_b8 = (QArrayData *)QString::fromLatin1_helper("#058fe6",7);
  QColor::setNamedColor((QString *)(this + 0xf4));
  if (*(int *)local_b8 == 0) {
LAB_0001d5c0:
    QArrayData::deallocate(local_b8,2,4);
  }
  else if (*(int *)local_b8 != -1) {
    do {
      iVar3 = *(int *)local_b8;
      bVar1 = (bool)hasExclusiveAccess(local_b8);
    } while (!bVar1);
    *(int *)local_b8 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d5c0;
  }
  QColor::QColor((QColor *)(this + 0x104),"#000000");
  local_b4 = (QArrayData *)QString::fromLatin1_helper("#7a8aa4",7);
  QColor::setNamedColor((QString *)(this + 0x114));
  if (*(int *)local_b4 == 0) {
LAB_0001d614:
    QArrayData::deallocate(local_b4,2,4);
  }
  else if (*(int *)local_b4 != -1) {
    do {
      iVar3 = *(int *)local_b4;
      bVar1 = (bool)hasExclusiveAccess(local_b4);
    } while (!bVar1);
    *(int *)local_b4 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d614;
  }
  local_b0 = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x124));
  if (*(int *)local_b0 == 0) {
LAB_0001d658:
    QArrayData::deallocate(local_b0,2,4);
  }
  else if (*(int *)local_b0 != -1) {
    do {
      iVar3 = *(int *)local_b0;
      bVar1 = (bool)hasExclusiveAccess(local_b0);
    } while (!bVar1);
    *(int *)local_b0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d658;
  }
  local_ac = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x134));
  if (*(int *)local_ac == 0) {
LAB_0001d69c:
    QArrayData::deallocate(local_ac,2,4);
  }
  else if (*(int *)local_ac != -1) {
    do {
      iVar3 = *(int *)local_ac;
      bVar1 = (bool)hasExclusiveAccess(local_ac);
    } while (!bVar1);
    *(int *)local_ac = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d69c;
  }
  local_a8 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x144));
  if (*(int *)local_a8 == 0) {
LAB_0001d6e0:
    QArrayData::deallocate(local_a8,2,4);
  }
  else if (*(int *)local_a8 != -1) {
    do {
      iVar3 = *(int *)local_a8;
      bVar1 = (bool)hasExclusiveAccess(local_a8);
    } while (!bVar1);
    *(int *)local_a8 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d6e0;
  }
  local_a4 = (QArrayData *)QString::fromLatin1_helper("#00000000",9);
  QColor::setNamedColor((QString *)(this + 0x154));
  if (*(int *)local_a4 == 0) {
LAB_0001d724:
    QArrayData::deallocate(local_a4,2,4);
  }
  else if (*(int *)local_a4 != -1) {
    do {
      iVar3 = *(int *)local_a4;
      bVar1 = (bool)hasExclusiveAccess(local_a4);
    } while (!bVar1);
    *(int *)local_a4 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d724;
  }
  QColor::QColor((QColor *)(this + 0x164),"#eeeeff");
  QColor::QColor((QColor *)(this + 0x174),"#000000");
  QColor::QColor((QColor *)(this + 0x184),"#7a8aa4");
  QColor::QColor((QColor *)(this + 0x194),"#000000");
  QColor::QColor((QColor *)(this + 0x1a4),"#058fe6");
  QColor::QColor((QColor *)(this + 0x1b4),"#eeeeff");
  local_a0 = (QArrayData *)QString::fromLatin1_helper("#27282E",7);
  QColor::setNamedColor((QString *)(this + 0x1c4));
  if (*(int *)local_a0 == 0) {
LAB_0001d7c8:
    QArrayData::deallocate(local_a0,2,4);
  }
  else if (*(int *)local_a0 != -1) {
    do {
      iVar3 = *(int *)local_a0;
      bVar1 = (bool)hasExclusiveAccess(local_a0);
    } while (!bVar1);
    *(int *)local_a0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d7c8;
  }
  QColor::QColor((QColor *)(this + 0x1d4),"#058fe6");
  local_9c = (QArrayData *)QString::fromLatin1_helper("#058fe6",7);
  QColor::setNamedColor((QString *)(this + 0x1e4));
  if (*(int *)local_9c == 0) {
LAB_0001d81c:
    QArrayData::deallocate(local_9c,2,4);
  }
  else if (*(int *)local_9c != -1) {
    do {
      iVar3 = *(int *)local_9c;
      bVar1 = (bool)hasExclusiveAccess(local_9c);
    } while (!bVar1);
    *(int *)local_9c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d81c;
  }
  QColor::QColor((QColor *)(this + 500),"#eeeeff");
  local_98 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x204));
  if (*(int *)local_98 == 0) {
LAB_0001d870:
    QArrayData::deallocate(local_98,2,4);
  }
  else if (*(int *)local_98 != -1) {
    do {
      iVar3 = *(int *)local_98;
      bVar1 = (bool)hasExclusiveAccess(local_98);
    } while (!bVar1);
    *(int *)local_98 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d870;
  }
  local_94 = (QArrayData *)QString::fromLatin1_helper("#27282E",7);
  QColor::setNamedColor((QString *)(this + 0x214));
  if (*(int *)local_94 == 0) {
LAB_0001d8b4:
    QArrayData::deallocate(local_94,2,4);
  }
  else if (*(int *)local_94 != -1) {
    do {
      iVar3 = *(int *)local_94;
      bVar1 = (bool)hasExclusiveAccess(local_94);
    } while (!bVar1);
    *(int *)local_94 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d8b4;
  }
  QColor::QColor((QColor *)(this + 0x224),"#058fe6");
  local_90 = (QArrayData *)QString::fromLatin1_helper("#058fe6",7);
  QColor::setNamedColor((QString *)(this + 0x234));
  if (*(int *)local_90 == 0) {
LAB_0001d908:
    QArrayData::deallocate(local_90,2,4);
  }
  else if (*(int *)local_90 != -1) {
    do {
      iVar3 = *(int *)local_90;
      bVar1 = (bool)hasExclusiveAccess(local_90);
    } while (!bVar1);
    *(int *)local_90 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d908;
  }
  QColor::QColor((QColor *)(this + 0x244),"#058fe6");
  local_8c = (QArrayData *)QString::fromLatin1_helper("#058fe6",7);
  QColor::setNamedColor((QString *)(this + 0x254));
  if (*(int *)local_8c == 0) {
LAB_0001d95c:
    QArrayData::deallocate(local_8c,2,4);
  }
  else if (*(int *)local_8c != -1) {
    do {
      iVar3 = *(int *)local_8c;
      bVar1 = (bool)hasExclusiveAccess(local_8c);
    } while (!bVar1);
    *(int *)local_8c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d95c;
  }
  local_88 = (QArrayData *)QString::fromLatin1_helper("#058fe6",7);
  QColor::setNamedColor((QString *)(this + 0x264));
  if (*(int *)local_88 == 0) {
LAB_0001d9a0:
    QArrayData::deallocate(local_88,2,4);
  }
  else if (*(int *)local_88 != -1) {
    do {
      iVar3 = *(int *)local_88;
      bVar1 = (bool)hasExclusiveAccess(local_88);
    } while (!bVar1);
    *(int *)local_88 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d9a0;
  }
  local_84 = (QArrayData *)QString::fromLatin1_helper("#011d2e",7);
  QColor::setNamedColor((QString *)(this + 0x274));
  if (*(int *)local_84 == 0) {
LAB_0001d9e4:
    QArrayData::deallocate(local_84,2,4);
  }
  else if (*(int *)local_84 != -1) {
    do {
      iVar3 = *(int *)local_84;
      bVar1 = (bool)hasExclusiveAccess(local_84);
    } while (!bVar1);
    *(int *)local_84 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001d9e4;
  }
  local_80 = (QArrayData *)QString::fromLatin1_helper("#011d2e",7);
  QColor::setNamedColor((QString *)(this + 0x284));
  if (*(int *)local_80 == 0) {
LAB_0001da28:
    QArrayData::deallocate(local_80,2,4);
  }
  else if (*(int *)local_80 != -1) {
    do {
      iVar3 = *(int *)local_80;
      bVar1 = (bool)hasExclusiveAccess(local_80);
    } while (!bVar1);
    *(int *)local_80 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001da28;
  }
  local_7c = (QArrayData *)QString::fromLatin1_helper("#7a8aa4",7);
  QColor::setNamedColor((QString *)(this + 0x294));
  if (*(int *)local_7c == 0) {
LAB_0001da6c:
    QArrayData::deallocate(local_7c,2,4);
  }
  else if (*(int *)local_7c != -1) {
    do {
      iVar3 = *(int *)local_7c;
      bVar1 = (bool)hasExclusiveAccess(local_7c);
    } while (!bVar1);
    *(int *)local_7c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001da6c;
  }
  QColor::QColor((QColor *)(this + 0x2a4),"#058fe6");
  local_78 = (QArrayData *)QString::fromLatin1_helper("#023d57",7);
  QColor::setNamedColor((QString *)(this + 0x2b4));
  if (*(int *)local_78 == 0) {
LAB_0001dac0:
    QArrayData::deallocate(local_78,2,4);
  }
  else if (*(int *)local_78 != -1) {
    do {
      iVar3 = *(int *)local_78;
      bVar1 = (bool)hasExclusiveAccess(local_78);
    } while (!bVar1);
    *(int *)local_78 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001dac0;
  }
  QColor::QColor((QColor *)(this + 0x2c4),"#058fe6");
  QColor::QColor((QColor *)(this + 0x2d4),"#023d57");
  QColor::QColor((QColor *)(this + 0x2e4),"#023d57");
  QColor::QColor((QColor *)(this + 0x2f4),"#058fe6");
  QColor::QColor((QColor *)(this + 0x304),"#058fe6");
  QColor::QColor((QColor *)(this + 0x314),"#058fe6");
  QColor::QColor((QColor *)(this + 0x324),"#011d2e");
  QColor::QColor((QColor *)(this + 0x334),"#7a8aa4");
  QColor::QColor((QColor *)(this + 0x344),"#4884ff");
  QColor::QColor((QColor *)(this + 0x354),"#d4941a");
  QColor::QColor((QColor *)(this + 0x364),"#e727b3");
  QColor::QColor((QColor *)(this + 0x374),"#1bc47a");
  local_74 = (QArrayData *)QString::fromLatin1_helper("#f6ff04",7);
  QColor::setNamedColor((QString *)(this + 900));
  if (*(int *)local_74 == 0) {
LAB_0001dbc4:
    QArrayData::deallocate(local_74,2,4);
  }
  else if (*(int *)local_74 != -1) {
    do {
      iVar3 = *(int *)local_74;
      bVar1 = (bool)hasExclusiveAccess(local_74);
    } while (!bVar1);
    *(int *)local_74 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001dbc4;
  }
  QColor::QColor((QColor *)(this + 0x394),"#058fe6");
  QColor::QColor((QColor *)(this + 0x3a4),"#058fe6");
  local_70 = (QArrayData *)QString::fromLatin1_helper("#058fe6",7);
  QColor::setNamedColor((QString *)(this + 0x3b4));
  if (*(int *)local_70 == 0) {
LAB_0001dc28:
    QArrayData::deallocate(local_70,2,4);
  }
  else if (*(int *)local_70 != -1) {
    do {
      iVar3 = *(int *)local_70;
      bVar1 = (bool)hasExclusiveAccess(local_70);
    } while (!bVar1);
    *(int *)local_70 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001dc28;
  }
  local_6c = (QArrayData *)QString::fromLatin1_helper("#7a8aa4",7);
  QColor::setNamedColor((QString *)(this + 0x3c4));
  if (*(int *)local_6c == 0) {
LAB_0001dc6c:
    QArrayData::deallocate(local_6c,2,4);
  }
  else if (*(int *)local_6c != -1) {
    do {
      iVar3 = *(int *)local_6c;
      bVar1 = (bool)hasExclusiveAccess(local_6c);
    } while (!bVar1);
    *(int *)local_6c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001dc6c;
  }
  QColor::QColor((QColor *)(this + 0x3d4),"#7a8aa4");
  QColor::QColor((QColor *)(this + 0x3e4),"#ee6900");
  QColor::QColor((QColor *)(this + 0x3f4),"#ee6900");
  QColor::QColor((QColor *)(this + 0x404),"#000000");
  local_68 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x414));
  if (*(int *)local_68 == 0) {
LAB_0001dcf8:
    QArrayData::deallocate(local_68,2,4);
  }
  else if (*(int *)local_68 != -1) {
    do {
      iVar3 = *(int *)local_68;
      bVar1 = (bool)hasExclusiveAccess(local_68);
    } while (!bVar1);
    *(int *)local_68 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001dcf8;
  }
  local_64 = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x424));
  if (*(int *)local_64 == 0) {
LAB_0001dd40:
    QArrayData::deallocate(local_64,2,4);
  }
  else if (*(int *)local_64 != -1) {
    do {
      iVar3 = *(int *)local_64;
      bVar1 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar1);
    *(int *)local_64 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001dd40;
  }
  local_60 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x434));
  if (*(int *)local_60 == 0) {
LAB_0001dd88:
    QArrayData::deallocate(local_60,2,4);
  }
  else if (*(int *)local_60 != -1) {
    do {
      iVar3 = *(int *)local_60;
      bVar1 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar1);
    *(int *)local_60 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001dd88;
  }
  QColor::QColor((QColor *)(this + 0x444),"#00000000");
  local_5c = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x454));
  if (*(int *)local_5c == 0) {
LAB_0001dde4:
    QArrayData::deallocate(local_5c,2,4);
  }
  else if (*(int *)local_5c != -1) {
    do {
      iVar3 = *(int *)local_5c;
      bVar1 = (bool)hasExclusiveAccess(local_5c);
    } while (!bVar1);
    *(int *)local_5c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001dde4;
  }
  local_58 = (QArrayData *)QString::fromLatin1_helper("#058fe6",7);
  QColor::setNamedColor((QString *)(this + 0x464));
  if (*(int *)local_58 == 0) {
LAB_0001de2c:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar3 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001de2c;
  }
  local_54 = (QArrayData *)QString::fromLatin1_helper("#058fe6",7);
  QColor::setNamedColor((QString *)(this + 0x474));
  if (*(int *)local_54 == 0) {
LAB_0001de74:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar3 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001de74;
  }
  local_50 = (QArrayData *)QString::fromLatin1_helper("#1b5a81",7);
  QColor::setNamedColor((QString *)(this + 0x484));
  if (*(int *)local_50 == 0) {
LAB_0001debc:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar3 = *(int *)local_50;
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *(int *)local_50 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001debc;
  }
  QColor::QColor((QColor *)(this + 0x494),"#1b5a81");
  QColor::QColor((QColor *)(this + 0x4a4),"#03cf49");
  QColor::QColor((QColor *)(this + 0x4b4),"#03cf49");
  QColor::QColor((QColor *)(this + 0x4c4),"#d41945");
  local_4c = (QArrayData *)QString::fromLatin1_helper("#ee6900",7);
  QColor::setNamedColor((QString *)(this + 0x4d4));
  if (*(int *)local_4c == 0) {
LAB_0001df54:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001df54;
  }
  QColor::QColor((QColor *)(this + 0x4e4),"#d41945");
  local_48 = (QArrayData *)QString::fromLatin1_helper("#4fb5e2",7);
  QColor::setNamedColor((QString *)(this + 0x4f4));
  if (*(int *)local_48 == 0) {
LAB_0001dfb0:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001dfb0;
  }
  local_40 = (QArrayData *)QString::fromLatin1_helper("#404141",7);
  QColor::setNamedColor((QString *)(this + 0x504));
  if (*(int *)local_40 == 0) {
LAB_0001dff8:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001dff8;
  }
  local_40 = (QArrayData *)0x2;
  local_30 = "default";
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_c0;
  QString::fromUtf8_helper((char *)&local_44,0x4a788);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_0001e078;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0001e078;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_0001e078:
  if (local_c0[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_c0,' ');
  }
  QDebug::~QDebug((QDebug *)&local_c0);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== settings_2571_Label_SkinName_Pixel_ambiance_2 @ 0001ea24 size=6136

/* settings_2571_Label_SkinName_Pixel_ambiance_2::settings_2571_Label_SkinName_Pixel_ambiance_2() */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_2::settings_2571_Label_SkinName_Pixel_ambiance_2
          (settings_2571_Label_SkinName_Pixel_ambiance_2 *this)

{
  bool bVar1;
  QTextStream *this_00;
  undefined4 uVar2;
  int iVar3;
  QTextStream *local_e4;
  QArrayData *local_e0;
  QArrayData *local_dc;
  QArrayData *local_d8;
  QArrayData *local_d4;
  QArrayData *local_d0;
  QArrayData *local_cc;
  QArrayData *local_c8;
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
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(undefined ***)this = &PTR_metaObject_003e73a8;
  uVar2 = QString::fromAscii_helper("ambiance_2/common_util/",0x17);
  *(undefined4 *)(this + 8) = uVar2;
  uVar2 = QString::fromAscii_helper("1.1",3);
  *(undefined4 *)(this + 0xc) = uVar2;
  uVar2 = QString::fromAscii_helper("0.8",3);
  *(undefined4 *)(this + 0x10) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot",7);
  *(undefined4 *)(this + 0x14) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot Light",0xd);
  *(undefined4 *)(this + 0x18) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed",0x11);
  *(undefined4 *)(this + 0x1c) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed Thin",0x16);
  *(undefined4 *)(this + 0x20) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_2/",0xb);
  *(undefined4 *)(this + 0x24) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_2/PICTOS_tactile/",0x1a);
  *(undefined4 *)(this + 0x28) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_2/PICTOS_disable/",0x1a);
  *(undefined4 *)(this + 0x2c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_2/PICTOS_click/",0x18);
  *(undefined4 *)(this + 0x30) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_2/PICTOS_info/",0x17);
  *(undefined4 *)(this + 0x34) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_2/POI_tactile/",0x17);
  *(undefined4 *)(this + 0x38) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_2/POI_click/",0x15);
  *(undefined4 *)(this + 0x3c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_2/POI_disable/",0x17);
  *(undefined4 *)(this + 0x40) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_2/POI_info/",0x14);
  *(undefined4 *)(this + 0x44) = uVar2;
  uVar2 = QString::fromAscii_helper("",0);
  *(undefined4 *)(this + 0x48) = uVar2;
  uVar2 = QString::fromAscii_helper("_click",6);
  *(undefined4 *)(this + 0x4c) = uVar2;
  uVar2 = QString::fromAscii_helper("_disable",8);
  *(undefined4 *)(this + 0x50) = uVar2;
  *(undefined2 *)(this + 0x54) = 0x18;
  *(undefined2 *)(this + 0x80) = 0x18;
  *(undefined2 *)(this + 0x56) = 0x1f;
  *(undefined2 *)(this + 0x86) = 0x1f;
  *(undefined2 *)(this + 0x58) = 8;
  *(undefined2 *)(this + 0x5a) = 2;
  *(undefined2 *)(this + 0x5c) = 0x8c;
  *(undefined2 *)(this + 0x6a) = 0x8c;
  *(undefined2 *)(this + 0x5e) = 0;
  *(undefined2 *)(this + 0x60) = 0;
  *(undefined2 *)(this + 0x66) = 0;
  *(undefined2 *)(this + 0x68) = 0;
  *(undefined2 *)(this + 0x6c) = 0;
  *(undefined2 *)(this + 0x62) = 0xb4;
  *(undefined2 *)(this + 100) = 0x3c;
  *(undefined2 *)(this + 0x6e) = 10;
  *(undefined2 *)(this + 0x70) = 0xc;
  *(undefined2 *)(this + 0x72) = 0xe;
  *(undefined2 *)(this + 0x74) = 0x10;
  *(undefined2 *)(this + 0x76) = 0x12;
  *(undefined2 *)(this + 0x78) = 0x13;
  *(undefined2 *)(this + 0x7a) = 0x14;
  *(undefined2 *)(this + 0x7c) = 0x15;
  *(undefined2 *)(this + 0x7e) = 0x16;
  *(undefined2 *)(this + 0x82) = 0x1a;
  *(undefined2 *)(this + 0x84) = 0x1e;
  *(undefined2 *)(this + 0x88) = 0x21;
  *(undefined2 *)(this + 0x8a) = 0x22;
  *(undefined2 *)(this + 0x8c) = 0x24;
  *(undefined2 *)(this + 0x8e) = 0x26;
  *(undefined2 *)(this + 0x90) = 0x2a;
  *(undefined2 *)(this + 0x92) = 0x30;
  *(undefined2 *)(this + 0x94) = 0x34;
  *(undefined2 *)(this + 0x98) = 0x38;
  *(undefined2 *)(this + 0xb2) = 700;
  *(undefined2 *)(this + 0xd0) = 700;
  *(undefined2 *)(this + 0x96) = 0x36;
  *(undefined2 *)(this + 0x9a) = 0x3a;
  *(undefined2 *)(this + 0x9c) = 1;
  *(undefined2 *)(this + 0x9e) = 1;
  *(undefined2 *)(this + 0xa0) = 1;
  *(undefined2 *)(this + 0xa2) = 1;
  *(undefined2 *)(this + 0xa4) = 0x32;
  *(undefined2 *)(this + 0xc2) = 0x32;
  *(undefined2 *)(this + 0xa6) = 100;
  *(undefined2 *)(this + 0xc4) = 100;
  *(undefined2 *)(this + 0xa8) = 200;
  *(undefined2 *)(this + 0xc6) = 200;
  *(undefined2 *)(this + 0xaa) = 300;
  *(undefined2 *)(this + 200) = 300;
  *(undefined2 *)(this + 0xac) = 400;
  *(undefined2 *)(this + 0xca) = 400;
  *(undefined2 *)(this + 0xae) = 500;
  *(undefined2 *)(this + 0xcc) = 500;
  *(undefined2 *)(this + 0xb0) = 600;
  *(undefined2 *)(this + 0xce) = 600;
  *(undefined2 *)(this + 0xb6) = 900;
  *(undefined2 *)(this + 0xd4) = 900;
  *(undefined2 *)(this + 0xb4) = 800;
  *(undefined2 *)(this + 0xd2) = 800;
  *(undefined2 *)(this + 0xb8) = 1000;
  *(undefined2 *)(this + 0xd6) = 1000;
  *(undefined2 *)(this + 0xba) = 0x44c;
  *(undefined2 *)(this + 0xbc) = 0x4b0;
  *(undefined2 *)(this + 0xbe) = 0x514;
  *(undefined2 *)(this + 0xc0) = 2000;
  *(undefined2 *)(this + 0xd8) = 0x44c;
  *(undefined2 *)(this + 0xda) = 0x4b0;
  *(undefined2 *)(this + 0xdc) = 0x514;
  *(undefined2 *)(this + 0xe2) = 2000;
  *(undefined2 *)(this + 0xde) = 0x578;
  *(undefined2 *)(this + 0xe0) = 0x5dc;
  local_e0 = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0xe4));
  if (*(int *)local_e0 == 0) {
LAB_0001edf0:
    QArrayData::deallocate(local_e0,2,4);
  }
  else if (*(int *)local_e0 != -1) {
    do {
      iVar3 = *(int *)local_e0;
      bVar1 = (bool)hasExclusiveAccess(local_e0);
    } while (!bVar1);
    *(int *)local_e0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001edf0;
  }
  QColor::QColor((QColor *)(this + 0xf4),"#7a5d58");
  QColor::QColor((QColor *)(this + 0x104),"#000000");
  local_dc = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x114));
  if (*(int *)local_dc == 0) {
LAB_0001ee54:
    QArrayData::deallocate(local_dc,2,4);
  }
  else if (*(int *)local_dc != -1) {
    do {
      iVar3 = *(int *)local_dc;
      bVar1 = (bool)hasExclusiveAccess(local_dc);
    } while (!bVar1);
    *(int *)local_dc = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001ee54;
  }
  local_d8 = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x124));
  if (*(int *)local_d8 == 0) {
LAB_0001ee98:
    QArrayData::deallocate(local_d8,2,4);
  }
  else if (*(int *)local_d8 != -1) {
    do {
      iVar3 = *(int *)local_d8;
      bVar1 = (bool)hasExclusiveAccess(local_d8);
    } while (!bVar1);
    *(int *)local_d8 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001ee98;
  }
  local_d4 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x134));
  if (*(int *)local_d4 == 0) {
LAB_0001eedc:
    QArrayData::deallocate(local_d4,2,4);
  }
  else if (*(int *)local_d4 != -1) {
    do {
      iVar3 = *(int *)local_d4;
      bVar1 = (bool)hasExclusiveAccess(local_d4);
    } while (!bVar1);
    *(int *)local_d4 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001eedc;
  }
  local_d0 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x144));
  if (*(int *)local_d0 == 0) {
LAB_0001ef20:
    QArrayData::deallocate(local_d0,2,4);
  }
  else if (*(int *)local_d0 != -1) {
    do {
      iVar3 = *(int *)local_d0;
      bVar1 = (bool)hasExclusiveAccess(local_d0);
    } while (!bVar1);
    *(int *)local_d0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001ef20;
  }
  local_cc = (QArrayData *)QString::fromLatin1_helper("#00000000",9);
  QColor::setNamedColor((QString *)(this + 0x154));
  if (*(int *)local_cc == 0) {
LAB_0001ef64:
    QArrayData::deallocate(local_cc,2,4);
  }
  else if (*(int *)local_cc != -1) {
    do {
      iVar3 = *(int *)local_cc;
      bVar1 = (bool)hasExclusiveAccess(local_cc);
    } while (!bVar1);
    *(int *)local_cc = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001ef64;
  }
  local_c8 = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x164));
  if (*(int *)local_c8 == 0) {
LAB_0001efa8:
    QArrayData::deallocate(local_c8,2,4);
  }
  else if (*(int *)local_c8 != -1) {
    do {
      iVar3 = *(int *)local_c8;
      bVar1 = (bool)hasExclusiveAccess(local_c8);
    } while (!bVar1);
    *(int *)local_c8 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001efa8;
  }
  local_c4 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x174));
  if (*(int *)local_c4 == 0) {
LAB_0001efec:
    QArrayData::deallocate(local_c4,2,4);
  }
  else if (*(int *)local_c4 != -1) {
    do {
      iVar3 = *(int *)local_c4;
      bVar1 = (bool)hasExclusiveAccess(local_c4);
    } while (!bVar1);
    *(int *)local_c4 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001efec;
  }
  local_c0 = (QArrayData *)QString::fromLatin1_helper("#777788",7);
  QColor::setNamedColor((QString *)(this + 0x184));
  if (*(int *)local_c0 == 0) {
LAB_0001f030:
    QArrayData::deallocate(local_c0,2,4);
  }
  else if (*(int *)local_c0 != -1) {
    do {
      iVar3 = *(int *)local_c0;
      bVar1 = (bool)hasExclusiveAccess(local_c0);
    } while (!bVar1);
    *(int *)local_c0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f030;
  }
  local_bc = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x194));
  if (*(int *)local_bc == 0) {
LAB_0001f074:
    QArrayData::deallocate(local_bc,2,4);
  }
  else if (*(int *)local_bc != -1) {
    do {
      iVar3 = *(int *)local_bc;
      bVar1 = (bool)hasExclusiveAccess(local_bc);
    } while (!bVar1);
    *(int *)local_bc = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f074;
  }
  local_b8 = (QArrayData *)QString::fromLatin1_helper("#bf9a8b",7);
  QColor::setNamedColor((QString *)(this + 0x1a4));
  if (*(int *)local_b8 == 0) {
LAB_0001f0b8:
    QArrayData::deallocate(local_b8,2,4);
  }
  else if (*(int *)local_b8 != -1) {
    do {
      iVar3 = *(int *)local_b8;
      bVar1 = (bool)hasExclusiveAccess(local_b8);
    } while (!bVar1);
    *(int *)local_b8 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f0b8;
  }
  local_b4 = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x1b4));
  if (*(int *)local_b4 == 0) {
LAB_0001f0fc:
    QArrayData::deallocate(local_b4,2,4);
  }
  else if (*(int *)local_b4 != -1) {
    do {
      iVar3 = *(int *)local_b4;
      bVar1 = (bool)hasExclusiveAccess(local_b4);
    } while (!bVar1);
    *(int *)local_b4 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f0fc;
  }
  local_b0 = (QArrayData *)QString::fromLatin1_helper("#28282f",7);
  QColor::setNamedColor((QString *)(this + 0x1c4));
  if (*(int *)local_b0 == 0) {
LAB_0001f140:
    QArrayData::deallocate(local_b0,2,4);
  }
  else if (*(int *)local_b0 != -1) {
    do {
      iVar3 = *(int *)local_b0;
      bVar1 = (bool)hasExclusiveAccess(local_b0);
    } while (!bVar1);
    *(int *)local_b0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f140;
  }
  local_ac = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x1d4));
  if (*(int *)local_ac == 0) {
LAB_0001f184:
    QArrayData::deallocate(local_ac,2,4);
  }
  else if (*(int *)local_ac != -1) {
    do {
      iVar3 = *(int *)local_ac;
      bVar1 = (bool)hasExclusiveAccess(local_ac);
    } while (!bVar1);
    *(int *)local_ac = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f184;
  }
  local_a8 = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x1e4));
  if (*(int *)local_a8 == 0) {
LAB_0001f1c8:
    QArrayData::deallocate(local_a8,2,4);
  }
  else if (*(int *)local_a8 != -1) {
    do {
      iVar3 = *(int *)local_a8;
      bVar1 = (bool)hasExclusiveAccess(local_a8);
    } while (!bVar1);
    *(int *)local_a8 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f1c8;
  }
  QColor::QColor((QColor *)(this + 500),"#eeeeff");
  QColor::QColor((QColor *)(this + 0x204),"#000000");
  QColor::QColor((QColor *)(this + 0x214),"#28282f");
  local_a4 = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x224));
  if (*(int *)local_a4 == 0) {
LAB_0001f23c:
    QArrayData::deallocate(local_a4,2,4);
  }
  else if (*(int *)local_a4 != -1) {
    do {
      iVar3 = *(int *)local_a4;
      bVar1 = (bool)hasExclusiveAccess(local_a4);
    } while (!bVar1);
    *(int *)local_a4 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f23c;
  }
  local_a0 = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x234));
  if (*(int *)local_a0 == 0) {
LAB_0001f280:
    QArrayData::deallocate(local_a0,2,4);
  }
  else if (*(int *)local_a0 != -1) {
    do {
      iVar3 = *(int *)local_a0;
      bVar1 = (bool)hasExclusiveAccess(local_a0);
    } while (!bVar1);
    *(int *)local_a0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f280;
  }
  QColor::QColor((QColor *)(this + 0x244),"#7a5d58");
  local_9c = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x254));
  if (*(int *)local_9c == 0) {
LAB_0001f2d4:
    QArrayData::deallocate(local_9c,2,4);
  }
  else if (*(int *)local_9c != -1) {
    do {
      iVar3 = *(int *)local_9c;
      bVar1 = (bool)hasExclusiveAccess(local_9c);
    } while (!bVar1);
    *(int *)local_9c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f2d4;
  }
  QColor::QColor((QColor *)(this + 0x264),"#18171a");
  local_98 = (QArrayData *)QString::fromLatin1_helper("#18171a",7);
  QColor::setNamedColor((QString *)(this + 0x274));
  if (*(int *)local_98 == 0) {
LAB_0001f328:
    QArrayData::deallocate(local_98,2,4);
  }
  else if (*(int *)local_98 != -1) {
    do {
      iVar3 = *(int *)local_98;
      bVar1 = (bool)hasExclusiveAccess(local_98);
    } while (!bVar1);
    *(int *)local_98 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f328;
  }
  QColor::QColor((QColor *)(this + 0x284),"#7a5d58");
  local_94 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x294));
  if (*(int *)local_94 == 0) {
LAB_0001f37c:
    QArrayData::deallocate(local_94,2,4);
  }
  else if (*(int *)local_94 != -1) {
    do {
      iVar3 = *(int *)local_94;
      bVar1 = (bool)hasExclusiveAccess(local_94);
    } while (!bVar1);
    *(int *)local_94 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f37c;
  }
  local_90 = (QArrayData *)QString::fromLatin1_helper("#bf9a8b",7);
  QColor::setNamedColor((QString *)(this + 0x2a4));
  if (*(int *)local_90 == 0) {
LAB_0001f3c0:
    QArrayData::deallocate(local_90,2,4);
  }
  else if (*(int *)local_90 != -1) {
    do {
      iVar3 = *(int *)local_90;
      bVar1 = (bool)hasExclusiveAccess(local_90);
    } while (!bVar1);
    *(int *)local_90 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f3c0;
  }
  local_8c = (QArrayData *)QString::fromLatin1_helper("#302523",7);
  QColor::setNamedColor((QString *)(this + 0x2b4));
  if (*(int *)local_8c == 0) {
LAB_0001f404:
    QArrayData::deallocate(local_8c,2,4);
  }
  else if (*(int *)local_8c != -1) {
    do {
      iVar3 = *(int *)local_8c;
      bVar1 = (bool)hasExclusiveAccess(local_8c);
    } while (!bVar1);
    *(int *)local_8c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f404;
  }
  local_88 = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x2c4));
  if (*(int *)local_88 == 0) {
LAB_0001f448:
    QArrayData::deallocate(local_88,2,4);
  }
  else if (*(int *)local_88 != -1) {
    do {
      iVar3 = *(int *)local_88;
      bVar1 = (bool)hasExclusiveAccess(local_88);
    } while (!bVar1);
    *(int *)local_88 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f448;
  }
  QColor::QColor((QColor *)(this + 0x2d4),"#302523");
  local_84 = (QArrayData *)QString::fromLatin1_helper("#302523",7);
  QColor::setNamedColor((QString *)(this + 0x2e4));
  if (*(int *)local_84 == 0) {
LAB_0001f49c:
    QArrayData::deallocate(local_84,2,4);
  }
  else if (*(int *)local_84 != -1) {
    do {
      iVar3 = *(int *)local_84;
      bVar1 = (bool)hasExclusiveAccess(local_84);
    } while (!bVar1);
    *(int *)local_84 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f49c;
  }
  local_80 = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x2f4));
  if (*(int *)local_80 == 0) {
LAB_0001f4e0:
    QArrayData::deallocate(local_80,2,4);
  }
  else if (*(int *)local_80 != -1) {
    do {
      iVar3 = *(int *)local_80;
      bVar1 = (bool)hasExclusiveAccess(local_80);
    } while (!bVar1);
    *(int *)local_80 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f4e0;
  }
  local_7c = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x304));
  if (*(int *)local_7c == 0) {
LAB_0001f524:
    QArrayData::deallocate(local_7c,2,4);
  }
  else if (*(int *)local_7c != -1) {
    do {
      iVar3 = *(int *)local_7c;
      bVar1 = (bool)hasExclusiveAccess(local_7c);
    } while (!bVar1);
    *(int *)local_7c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f524;
  }
  local_78 = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x314));
  if (*(int *)local_78 == 0) {
LAB_0001f568:
    QArrayData::deallocate(local_78,2,4);
  }
  else if (*(int *)local_78 != -1) {
    do {
      iVar3 = *(int *)local_78;
      bVar1 = (bool)hasExclusiveAccess(local_78);
    } while (!bVar1);
    *(int *)local_78 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f568;
  }
  local_74 = (QArrayData *)QString::fromLatin1_helper("#18171a",7);
  QColor::setNamedColor((QString *)(this + 0x324));
  if (*(int *)local_74 == 0) {
LAB_0001f5ac:
    QArrayData::deallocate(local_74,2,4);
  }
  else if (*(int *)local_74 != -1) {
    do {
      iVar3 = *(int *)local_74;
      bVar1 = (bool)hasExclusiveAccess(local_74);
    } while (!bVar1);
    *(int *)local_74 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f5ac;
  }
  QColor::QColor((QColor *)(this + 0x334),"#83746e");
  QColor::QColor((QColor *)(this + 0x344),"#4884ff");
  QColor::QColor((QColor *)(this + 0x354),"#d4941a");
  QColor::QColor((QColor *)(this + 0x364),"#e727b3");
  local_70 = (QArrayData *)QString::fromLatin1_helper("#1bc47a",7);
  QColor::setNamedColor((QString *)(this + 0x374));
  if (*(int *)local_70 == 0) {
LAB_0001f630:
    QArrayData::deallocate(local_70,2,4);
  }
  else if (*(int *)local_70 != -1) {
    do {
      iVar3 = *(int *)local_70;
      bVar1 = (bool)hasExclusiveAccess(local_70);
    } while (!bVar1);
    *(int *)local_70 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f630;
  }
  QColor::QColor((QColor *)(this + 900),"#f6ff04");
  QColor::QColor((QColor *)(this + 0x394),"#7a5d58");
  QColor::QColor((QColor *)(this + 0x3a4),"#7a5d58");
  local_6c = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x3b4));
  if (*(int *)local_6c == 0) {
LAB_0001f6a4:
    QArrayData::deallocate(local_6c,2,4);
  }
  else if (*(int *)local_6c != -1) {
    do {
      iVar3 = *(int *)local_6c;
      bVar1 = (bool)hasExclusiveAccess(local_6c);
    } while (!bVar1);
    *(int *)local_6c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f6a4;
  }
  QColor::QColor((QColor *)(this + 0x3c4),"#826558");
  local_68 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x3d4));
  if (*(int *)local_68 == 0) {
LAB_0001f6f8:
    QArrayData::deallocate(local_68,2,4);
  }
  else if (*(int *)local_68 != -1) {
    do {
      iVar3 = *(int *)local_68;
      bVar1 = (bool)hasExclusiveAccess(local_68);
    } while (!bVar1);
    *(int *)local_68 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f6f8;
  }
  QColor::QColor((QColor *)(this + 0x3e4),"#ee6900");
  QColor::QColor((QColor *)(this + 0x3f4),"#000000");
  QColor::QColor((QColor *)(this + 0x404),"#000000");
  QColor::QColor((QColor *)(this + 0x414),"#ee6900");
  QColor::QColor((QColor *)(this + 0x424),"#eeeeff");
  local_64 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x434));
  if (*(int *)local_64 == 0) {
LAB_0001f79c:
    QArrayData::deallocate(local_64,2,4);
  }
  else if (*(int *)local_64 != -1) {
    do {
      iVar3 = *(int *)local_64;
      bVar1 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar1);
    *(int *)local_64 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f79c;
  }
  QColor::QColor((QColor *)(this + 0x444),"#00000000");
  local_60 = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x454));
  if (*(int *)local_60 == 0) {
LAB_0001f7f8:
    QArrayData::deallocate(local_60,2,4);
  }
  else if (*(int *)local_60 != -1) {
    do {
      iVar3 = *(int *)local_60;
      bVar1 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar1);
    *(int *)local_60 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f7f8;
  }
  QColor::QColor((QColor *)(this + 0x464),"#7a5d58");
  local_5c = (QArrayData *)QString::fromLatin1_helper("#7a5d58",7);
  QColor::setNamedColor((QString *)(this + 0x474));
  if (*(int *)local_5c == 0) {
LAB_0001f854:
    QArrayData::deallocate(local_5c,2,4);
  }
  else if (*(int *)local_5c != -1) {
    do {
      iVar3 = *(int *)local_5c;
      bVar1 = (bool)hasExclusiveAccess(local_5c);
    } while (!bVar1);
    *(int *)local_5c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f854;
  }
  QColor::QColor((QColor *)(this + 0x484),"#826558");
  local_58 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x494));
  if (*(int *)local_58 == 0) {
LAB_0001f8b0:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar3 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f8b0;
  }
  QColor::QColor((QColor *)(this + 0x4a4),"#03cf49");
  local_54 = (QArrayData *)QString::fromLatin1_helper("#03cf49",7);
  QColor::setNamedColor((QString *)(this + 0x4b4));
  if (*(int *)local_54 == 0) {
LAB_0001f90c:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar3 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f90c;
  }
  local_50 = (QArrayData *)QString::fromLatin1_helper("#d41945",7);
  QColor::setNamedColor((QString *)(this + 0x4c4));
  if (*(int *)local_50 == 0) {
LAB_0001f954:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar3 = *(int *)local_50;
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *(int *)local_50 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f954;
  }
  local_4c = (QArrayData *)QString::fromLatin1_helper("#ee6900",7);
  QColor::setNamedColor((QString *)(this + 0x4d4));
  if (*(int *)local_4c == 0) {
LAB_0001f99c:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f99c;
  }
  local_48 = (QArrayData *)QString::fromLatin1_helper("#d41945",7);
  QColor::setNamedColor((QString *)(this + 0x4e4));
  if (*(int *)local_48 == 0) {
LAB_0001f9e4:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001f9e4;
  }
  local_40 = (QArrayData *)QString::fromLatin1_helper("#4fb5e2",7);
  QColor::setNamedColor((QString *)(this + 0x4f4));
  if (*(int *)local_40 == 0) {
LAB_0001fb9c:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001fb9c;
  }
  QColor::QColor((QColor *)(this + 0x504),"#404141");
  local_30 = "default";
  local_40 = (QArrayData *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_e4;
  QString::fromUtf8_helper((char *)&local_44,0x4a7e8);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_0001fc38;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0001fc38;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_0001fc38:
  if (local_e4[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_e4,' ');
  }
  QDebug::~QDebug((QDebug *)&local_e4);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== settings_2571_Label_SkinName_Pixel_ambiance_3 @ 00020670 size=4788

/* settings_2571_Label_SkinName_Pixel_ambiance_3::settings_2571_Label_SkinName_Pixel_ambiance_3() */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_3::settings_2571_Label_SkinName_Pixel_ambiance_3
          (settings_2571_Label_SkinName_Pixel_ambiance_3 *this)

{
  bool bVar1;
  QTextStream *this_00;
  undefined4 uVar2;
  int iVar3;
  QTextStream *local_ac;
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
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(undefined ***)this = &PTR_metaObject_003e7408;
  uVar2 = QString::fromAscii_helper("ambiance_3/common_util/",0x17);
  *(undefined4 *)(this + 8) = uVar2;
  uVar2 = QString::fromAscii_helper("1.1",3);
  *(undefined4 *)(this + 0xc) = uVar2;
  uVar2 = QString::fromAscii_helper("0.8",3);
  *(undefined4 *)(this + 0x10) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot",7);
  *(undefined4 *)(this + 0x14) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot Light",0xd);
  *(undefined4 *)(this + 0x18) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed",0x11);
  *(undefined4 *)(this + 0x1c) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed Thin",0x16);
  *(undefined4 *)(this + 0x20) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_3/",0xb);
  *(undefined4 *)(this + 0x24) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_3/PICTOS_tactile/",0x1a);
  *(undefined4 *)(this + 0x28) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_3/PICTOS_disable/",0x1a);
  *(undefined4 *)(this + 0x2c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_3/PICTOS_click/",0x18);
  *(undefined4 *)(this + 0x30) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_3/PICTOS_info/",0x17);
  *(undefined4 *)(this + 0x34) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_3/POI_tactile/",0x17);
  *(undefined4 *)(this + 0x38) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_3/POI_click/",0x15);
  *(undefined4 *)(this + 0x3c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_3/POI_disable/",0x17);
  *(undefined4 *)(this + 0x40) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_3/POI_info/",0x14);
  *(undefined4 *)(this + 0x44) = uVar2;
  uVar2 = QString::fromAscii_helper("",0);
  *(undefined4 *)(this + 0x48) = uVar2;
  uVar2 = QString::fromAscii_helper("_click",6);
  *(undefined4 *)(this + 0x4c) = uVar2;
  uVar2 = QString::fromAscii_helper("_disable",8);
  *(undefined4 *)(this + 0x50) = uVar2;
  *(undefined2 *)(this + 0x54) = 0x18;
  *(undefined2 *)(this + 0x80) = 0x18;
  *(undefined2 *)(this + 0x56) = 0x1f;
  *(undefined2 *)(this + 0x86) = 0x1f;
  *(undefined2 *)(this + 0x58) = 8;
  *(undefined2 *)(this + 0x5a) = 2;
  *(undefined2 *)(this + 0x5c) = 0x8c;
  *(undefined2 *)(this + 0x6a) = 0x8c;
  *(undefined2 *)(this + 0x5e) = 0;
  *(undefined2 *)(this + 0x60) = 0;
  *(undefined2 *)(this + 0x66) = 0;
  *(undefined2 *)(this + 0x68) = 0;
  *(undefined2 *)(this + 0x6c) = 0;
  *(undefined2 *)(this + 0x62) = 0xb4;
  *(undefined2 *)(this + 100) = 0x3c;
  *(undefined2 *)(this + 0x6e) = 10;
  *(undefined2 *)(this + 0x70) = 0xc;
  *(undefined2 *)(this + 0x72) = 0xe;
  *(undefined2 *)(this + 0x74) = 0x10;
  *(undefined2 *)(this + 0x76) = 0x12;
  *(undefined2 *)(this + 0x78) = 0x13;
  *(undefined2 *)(this + 0x7a) = 0x14;
  *(undefined2 *)(this + 0x7c) = 0x15;
  *(undefined2 *)(this + 0x7e) = 0x16;
  *(undefined2 *)(this + 0x82) = 0x1a;
  *(undefined2 *)(this + 0x84) = 0x1e;
  *(undefined2 *)(this + 0x88) = 0x21;
  *(undefined2 *)(this + 0x8a) = 0x22;
  *(undefined2 *)(this + 0x8c) = 0x24;
  *(undefined2 *)(this + 0x8e) = 0x26;
  *(undefined2 *)(this + 0x90) = 0x2a;
  *(undefined2 *)(this + 0x92) = 0x30;
  *(undefined2 *)(this + 0x94) = 0x34;
  *(undefined2 *)(this + 0x98) = 0x38;
  *(undefined2 *)(this + 0xb2) = 700;
  *(undefined2 *)(this + 0xd0) = 700;
  *(undefined2 *)(this + 0x96) = 0x36;
  *(undefined2 *)(this + 0x9a) = 0x3a;
  *(undefined2 *)(this + 0x9c) = 1;
  *(undefined2 *)(this + 0x9e) = 1;
  *(undefined2 *)(this + 0xa0) = 1;
  *(undefined2 *)(this + 0xa2) = 1;
  *(undefined2 *)(this + 0xa4) = 0x32;
  *(undefined2 *)(this + 0xc2) = 0x32;
  *(undefined2 *)(this + 0xa6) = 100;
  *(undefined2 *)(this + 0xc4) = 100;
  *(undefined2 *)(this + 0xa8) = 200;
  *(undefined2 *)(this + 0xc6) = 200;
  *(undefined2 *)(this + 0xaa) = 300;
  *(undefined2 *)(this + 200) = 300;
  *(undefined2 *)(this + 0xac) = 400;
  *(undefined2 *)(this + 0xca) = 400;
  *(undefined2 *)(this + 0xae) = 500;
  *(undefined2 *)(this + 0xcc) = 500;
  *(undefined2 *)(this + 0xb0) = 600;
  *(undefined2 *)(this + 0xce) = 600;
  *(undefined2 *)(this + 0xb6) = 900;
  *(undefined2 *)(this + 0xd4) = 900;
  *(undefined2 *)(this + 0xb4) = 800;
  *(undefined2 *)(this + 0xd2) = 800;
  *(undefined2 *)(this + 0xb8) = 1000;
  *(undefined2 *)(this + 0xd6) = 1000;
  *(undefined2 *)(this + 0xba) = 0x44c;
  *(undefined2 *)(this + 0xbc) = 0x4b0;
  *(undefined2 *)(this + 0xbe) = 0x514;
  *(undefined2 *)(this + 0xc0) = 2000;
  *(undefined2 *)(this + 0xd8) = 0x44c;
  *(undefined2 *)(this + 0xda) = 0x4b0;
  *(undefined2 *)(this + 0xdc) = 0x514;
  *(undefined2 *)(this + 0xe2) = 2000;
  *(undefined2 *)(this + 0xde) = 0x578;
  *(undefined2 *)(this + 0xe0) = 0x5dc;
  local_a8 = (QArrayData *)QString::fromLatin1_helper("#d41945",7);
  QColor::setNamedColor((QString *)(this + 0xe4));
  if (*(int *)local_a8 == 0) {
LAB_00020a3c:
    QArrayData::deallocate(local_a8,2,4);
  }
  else if (*(int *)local_a8 != -1) {
    do {
      iVar3 = *(int *)local_a8;
      bVar1 = (bool)hasExclusiveAccess(local_a8);
    } while (!bVar1);
    *(int *)local_a8 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020a3c;
  }
  QColor::QColor((QColor *)(this + 0xf4),"#d41945");
  local_a4 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x104));
  if (*(int *)local_a4 == 0) {
LAB_00020a90:
    QArrayData::deallocate(local_a4,2,4);
  }
  else if (*(int *)local_a4 != -1) {
    do {
      iVar3 = *(int *)local_a4;
      bVar1 = (bool)hasExclusiveAccess(local_a4);
    } while (!bVar1);
    *(int *)local_a4 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020a90;
  }
  QColor::QColor((QColor *)(this + 0x114),"#58585d");
  QColor::QColor((QColor *)(this + 0x124),"#eeeeff");
  QColor::QColor((QColor *)(this + 0x134),"#000000");
  local_a0 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x144));
  if (*(int *)local_a0 == 0) {
LAB_00020b04:
    QArrayData::deallocate(local_a0,2,4);
  }
  else if (*(int *)local_a0 != -1) {
    do {
      iVar3 = *(int *)local_a0;
      bVar1 = (bool)hasExclusiveAccess(local_a0);
    } while (!bVar1);
    *(int *)local_a0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020b04;
  }
  QColor::QColor((QColor *)(this + 0x154),"#00000000");
  local_9c = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x164));
  if (*(int *)local_9c == 0) {
LAB_00020b58:
    QArrayData::deallocate(local_9c,2,4);
  }
  else if (*(int *)local_9c != -1) {
    do {
      iVar3 = *(int *)local_9c;
      bVar1 = (bool)hasExclusiveAccess(local_9c);
    } while (!bVar1);
    *(int *)local_9c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020b58;
  }
  QColor::QColor((QColor *)(this + 0x174),"#000000");
  local_98 = (QArrayData *)QString::fromLatin1_helper("#777788",7);
  QColor::setNamedColor((QString *)(this + 0x184));
  if (*(int *)local_98 == 0) {
LAB_00020bac:
    QArrayData::deallocate(local_98,2,4);
  }
  else if (*(int *)local_98 != -1) {
    do {
      iVar3 = *(int *)local_98;
      bVar1 = (bool)hasExclusiveAccess(local_98);
    } while (!bVar1);
    *(int *)local_98 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020bac;
  }
  QColor::QColor((QColor *)(this + 0x194),"#000000");
  QColor::QColor((QColor *)(this + 0x1a4),"#d41945");
  local_94 = (QArrayData *)QString::fromLatin1_helper("#ffffff",7);
  QColor::setNamedColor((QString *)(this + 0x1b4));
  if (*(int *)local_94 == 0) {
LAB_00020c10:
    QArrayData::deallocate(local_94,2,4);
  }
  else if (*(int *)local_94 != -1) {
    do {
      iVar3 = *(int *)local_94;
      bVar1 = (bool)hasExclusiveAccess(local_94);
    } while (!bVar1);
    *(int *)local_94 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020c10;
  }
  QColor::QColor((QColor *)(this + 0x1c4),"#28282f");
  QColor::QColor((QColor *)(this + 0x1d4),"#d41945");
  local_90 = (QArrayData *)QString::fromLatin1_helper("#d41945",7);
  QColor::setNamedColor((QString *)(this + 0x1e4));
  if (*(int *)local_90 == 0) {
LAB_00020c74:
    QArrayData::deallocate(local_90,2,4);
  }
  else if (*(int *)local_90 != -1) {
    do {
      iVar3 = *(int *)local_90;
      bVar1 = (bool)hasExclusiveAccess(local_90);
    } while (!bVar1);
    *(int *)local_90 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020c74;
  }
  QColor::QColor((QColor *)(this + 500),"#eeeeff");
  local_8c = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x204));
  if (*(int *)local_8c == 0) {
LAB_00020cc8:
    QArrayData::deallocate(local_8c,2,4);
  }
  else if (*(int *)local_8c != -1) {
    do {
      iVar3 = *(int *)local_8c;
      bVar1 = (bool)hasExclusiveAccess(local_8c);
    } while (!bVar1);
    *(int *)local_8c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020cc8;
  }
  QColor::QColor((QColor *)(this + 0x214),"#28282f");
  local_88 = (QArrayData *)QString::fromLatin1_helper("#d41945",7);
  QColor::setNamedColor((QString *)(this + 0x224));
  if (*(int *)local_88 == 0) {
LAB_00020d1c:
    QArrayData::deallocate(local_88,2,4);
  }
  else if (*(int *)local_88 != -1) {
    do {
      iVar3 = *(int *)local_88;
      bVar1 = (bool)hasExclusiveAccess(local_88);
    } while (!bVar1);
    *(int *)local_88 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020d1c;
  }
  QColor::QColor((QColor *)(this + 0x234),"#d41945");
  local_84 = (QArrayData *)QString::fromLatin1_helper("#777788",7);
  QColor::setNamedColor((QString *)(this + 0x244));
  if (*(int *)local_84 == 0) {
LAB_00020d70:
    QArrayData::deallocate(local_84,2,4);
  }
  else if (*(int *)local_84 != -1) {
    do {
      iVar3 = *(int *)local_84;
      bVar1 = (bool)hasExclusiveAccess(local_84);
    } while (!bVar1);
    *(int *)local_84 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020d70;
  }
  QColor::QColor((QColor *)(this + 0x254),"#d41945");
  local_80 = (QArrayData *)QString::fromLatin1_helper("#d41945",7);
  QColor::setNamedColor((QString *)(this + 0x264));
  if (*(int *)local_80 == 0) {
LAB_00020dc4:
    QArrayData::deallocate(local_80,2,4);
  }
  else if (*(int *)local_80 != -1) {
    do {
      iVar3 = *(int *)local_80;
      bVar1 = (bool)hasExclusiveAccess(local_80);
    } while (!bVar1);
    *(int *)local_80 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020dc4;
  }
  QColor::QColor((QColor *)(this + 0x274),"#26050c");
  local_7c = (QArrayData *)QString::fromLatin1_helper("#26050c",7);
  QColor::setNamedColor((QString *)(this + 0x284));
  if (*(int *)local_7c == 0) {
LAB_00020e18:
    QArrayData::deallocate(local_7c,2,4);
  }
  else if (*(int *)local_7c != -1) {
    do {
      iVar3 = *(int *)local_7c;
      bVar1 = (bool)hasExclusiveAccess(local_7c);
    } while (!bVar1);
    *(int *)local_7c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020e18;
  }
  QColor::QColor((QColor *)(this + 0x294),"#58585d");
  local_78 = (QArrayData *)QString::fromLatin1_helper("#777788",7);
  QColor::setNamedColor((QString *)(this + 0x2a4));
  if (*(int *)local_78 == 0) {
LAB_00020e6c:
    QArrayData::deallocate(local_78,2,4);
  }
  else if (*(int *)local_78 != -1) {
    do {
      iVar3 = *(int *)local_78;
      bVar1 = (bool)hasExclusiveAccess(local_78);
    } while (!bVar1);
    *(int *)local_78 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020e6c;
  }
  local_74 = (QArrayData *)QString::fromLatin1_helper("#450816",7);
  QColor::setNamedColor((QString *)(this + 0x2b4));
  if (*(int *)local_74 == 0) {
LAB_00020eb0:
    QArrayData::deallocate(local_74,2,4);
  }
  else if (*(int *)local_74 != -1) {
    do {
      iVar3 = *(int *)local_74;
      bVar1 = (bool)hasExclusiveAccess(local_74);
    } while (!bVar1);
    *(int *)local_74 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020eb0;
  }
  local_70 = (QArrayData *)QString::fromLatin1_helper("#d41945",7);
  QColor::setNamedColor((QString *)(this + 0x2c4));
  if (*(int *)local_70 == 0) {
LAB_00020ef4:
    QArrayData::deallocate(local_70,2,4);
  }
  else if (*(int *)local_70 != -1) {
    do {
      iVar3 = *(int *)local_70;
      bVar1 = (bool)hasExclusiveAccess(local_70);
    } while (!bVar1);
    *(int *)local_70 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020ef4;
  }
  local_6c = (QArrayData *)QString::fromLatin1_helper("#450816",7);
  QColor::setNamedColor((QString *)(this + 0x2d4));
  if (*(int *)local_6c == 0) {
LAB_00020f38:
    QArrayData::deallocate(local_6c,2,4);
  }
  else if (*(int *)local_6c != -1) {
    do {
      iVar3 = *(int *)local_6c;
      bVar1 = (bool)hasExclusiveAccess(local_6c);
    } while (!bVar1);
    *(int *)local_6c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020f38;
  }
  QColor::QColor((QColor *)(this + 0x2e4),"#450816");
  QColor::QColor((QColor *)(this + 0x2f4),"#d41945");
  QColor::QColor((QColor *)(this + 0x304),"#d41945");
  QColor::QColor((QColor *)(this + 0x314),"#d41945");
  QColor::QColor((QColor *)(this + 0x324),"#26050c");
  local_68 = (QArrayData *)QString::fromLatin1_helper("#777788",7);
  QColor::setNamedColor((QString *)(this + 0x334));
  if (*(int *)local_68 == 0) {
LAB_00020fcc:
    QArrayData::deallocate(local_68,2,4);
  }
  else if (*(int *)local_68 != -1) {
    do {
      iVar3 = *(int *)local_68;
      bVar1 = (bool)hasExclusiveAccess(local_68);
    } while (!bVar1);
    *(int *)local_68 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00020fcc;
  }
  QColor::QColor((QColor *)(this + 0x344),"#4884ff");
  QColor::QColor((QColor *)(this + 0x354),"#d4941a");
  QColor::QColor((QColor *)(this + 0x364),"#e727b3");
  QColor::QColor((QColor *)(this + 0x374),"#1bc47a");
  QColor::QColor((QColor *)(this + 900),"#f6ff04");
  QColor::QColor((QColor *)(this + 0x394),"#d41945");
  QColor::QColor((QColor *)(this + 0x3a4),"#d41945");
  local_64 = (QArrayData *)QString::fromLatin1_helper("#d41945",7);
  QColor::setNamedColor((QString *)(this + 0x3b4));
  if (*(int *)local_64 == 0) {
LAB_00021080:
    QArrayData::deallocate(local_64,2,4);
  }
  else if (*(int *)local_64 != -1) {
    do {
      iVar3 = *(int *)local_64;
      bVar1 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar1);
    *(int *)local_64 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00021080;
  }
  local_60 = (QArrayData *)QString::fromLatin1_helper("#58585d",7);
  QColor::setNamedColor((QString *)(this + 0x3c4));
  if (*(int *)local_60 == 0) {
LAB_000210c4:
    QArrayData::deallocate(local_60,2,4);
  }
  else if (*(int *)local_60 != -1) {
    do {
      iVar3 = *(int *)local_60;
      bVar1 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar1);
    *(int *)local_60 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000210c4;
  }
  QColor::QColor((QColor *)(this + 0x3d4),"#58585d");
  QColor::QColor((QColor *)(this + 0x3e4),"#ee6900");
  QColor::QColor((QColor *)(this + 0x3f4),"#000000");
  QColor::QColor((QColor *)(this + 0x404),"#000000");
  QColor::QColor((QColor *)(this + 0x414),"#ee6900");
  local_5c = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x424));
  if (*(int *)local_5c == 0) {
LAB_00021164:
    QArrayData::deallocate(local_5c,2,4);
  }
  else if (*(int *)local_5c != -1) {
    do {
      iVar3 = *(int *)local_5c;
      bVar1 = (bool)hasExclusiveAccess(local_5c);
    } while (!bVar1);
    *(int *)local_5c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00021164;
  }
  QColor::QColor((QColor *)(this + 0x434),"#000000");
  QColor::QColor((QColor *)(this + 0x444),"#00000000");
  QColor::QColor((QColor *)(this + 0x454),"#eeeeff");
  QColor::QColor((QColor *)(this + 0x464),"#d41945");
  QColor::QColor((QColor *)(this + 0x474),"#d41945");
  QColor::QColor((QColor *)(this + 0x484),"#58585d");
  QColor::QColor((QColor *)(this + 0x494),"#58585d");
  QColor::QColor((QColor *)(this + 0x4a4),"#03cf49");
  local_58 = (QArrayData *)QString::fromLatin1_helper("#03cf49",7);
  QColor::setNamedColor((QString *)(this + 0x4b4));
  if (*(int *)local_58 == 0) {
LAB_0002124c:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar3 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002124c;
  }
  local_54 = (QArrayData *)QString::fromLatin1_helper("#d41945",7);
  QColor::setNamedColor((QString *)(this + 0x4c4));
  if (*(int *)local_54 == 0) {
LAB_00021294:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar3 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00021294;
  }
  local_50 = (QArrayData *)QString::fromLatin1_helper("#ee6900",7);
  QColor::setNamedColor((QString *)(this + 0x4d4));
  if (*(int *)local_50 == 0) {
LAB_000212dc:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar3 = *(int *)local_50;
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *(int *)local_50 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000212dc;
  }
  local_4c = (QArrayData *)QString::fromLatin1_helper("#d41945",7);
  QColor::setNamedColor((QString *)(this + 0x4e4));
  if (*(int *)local_4c == 0) {
LAB_00021324:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00021324;
  }
  local_48 = (QArrayData *)QString::fromLatin1_helper("#4fb5e2",7);
  QColor::setNamedColor((QString *)(this + 0x4f4));
  if (*(int *)local_48 == 0) {
LAB_0002136c:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002136c;
  }
  local_40 = (QArrayData *)QString::fromLatin1_helper("#404141",7);
  QColor::setNamedColor((QString *)(this + 0x504));
  if (*(int *)local_40 == 0) {
LAB_000213b4:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000213b4;
  }
  local_30 = "default";
  local_40 = (QArrayData *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_ac;
  QString::fromUtf8_helper((char *)&local_44,0x4a848);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_0002143c;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0002143c;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_0002143c:
  if (local_ac[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_ac,' ');
  }
  QDebug::~QDebug((QDebug *)&local_ac);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== settings_2571_Label_SkinName_Pixel_ambiance_4 @ 00021cd0 size=5172

/* settings_2571_Label_SkinName_Pixel_ambiance_4::settings_2571_Label_SkinName_Pixel_ambiance_4() */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_4::settings_2571_Label_SkinName_Pixel_ambiance_4
          (settings_2571_Label_SkinName_Pixel_ambiance_4 *this)

{
  bool bVar1;
  QTextStream *this_00;
  undefined4 uVar2;
  int iVar3;
  QTextStream *local_bc;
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
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(undefined ***)this = &PTR_metaObject_003e7468;
  uVar2 = QString::fromAscii_helper("ambiance_4/common_util/",0x17);
  *(undefined4 *)(this + 8) = uVar2;
  uVar2 = QString::fromAscii_helper("1.1",3);
  *(undefined4 *)(this + 0xc) = uVar2;
  uVar2 = QString::fromAscii_helper("0.8",3);
  *(undefined4 *)(this + 0x10) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot",7);
  *(undefined4 *)(this + 0x14) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot Light",0xd);
  *(undefined4 *)(this + 0x18) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed",0x11);
  *(undefined4 *)(this + 0x1c) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed Thin",0x16);
  *(undefined4 *)(this + 0x20) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_4/",0xb);
  *(undefined4 *)(this + 0x24) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_4/PICTOS_tactile/",0x1a);
  *(undefined4 *)(this + 0x28) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_4/PICTOS_disable/",0x1a);
  *(undefined4 *)(this + 0x2c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_4/PICTOS_click/",0x18);
  *(undefined4 *)(this + 0x30) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_4/PICTOS_info/",0x17);
  *(undefined4 *)(this + 0x34) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_4/POI_tactile/",0x17);
  *(undefined4 *)(this + 0x38) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_4/POI_click/",0x15);
  *(undefined4 *)(this + 0x3c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_4/POI_disable/",0x17);
  *(undefined4 *)(this + 0x40) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_4/POI_info/",0x14);
  *(undefined4 *)(this + 0x44) = uVar2;
  uVar2 = QString::fromAscii_helper("",0);
  *(undefined4 *)(this + 0x48) = uVar2;
  uVar2 = QString::fromAscii_helper("_click",6);
  *(undefined4 *)(this + 0x4c) = uVar2;
  uVar2 = QString::fromAscii_helper("_disable",8);
  *(undefined4 *)(this + 0x50) = uVar2;
  *(undefined2 *)(this + 0x54) = 0x18;
  *(undefined2 *)(this + 0x80) = 0x18;
  *(undefined2 *)(this + 0x56) = 0x1f;
  *(undefined2 *)(this + 0x86) = 0x1f;
  *(undefined2 *)(this + 0x58) = 8;
  *(undefined2 *)(this + 0x5a) = 2;
  *(undefined2 *)(this + 0x5c) = 0x8c;
  *(undefined2 *)(this + 0x6a) = 0x8c;
  *(undefined2 *)(this + 0x5e) = 0;
  *(undefined2 *)(this + 0x60) = 0;
  *(undefined2 *)(this + 0x66) = 0;
  *(undefined2 *)(this + 0x68) = 0;
  *(undefined2 *)(this + 0x6c) = 0;
  *(undefined2 *)(this + 0x62) = 0xb4;
  *(undefined2 *)(this + 100) = 0x3c;
  *(undefined2 *)(this + 0x6e) = 10;
  *(undefined2 *)(this + 0x70) = 0xc;
  *(undefined2 *)(this + 0x72) = 0xe;
  *(undefined2 *)(this + 0x74) = 0x10;
  *(undefined2 *)(this + 0x76) = 0x12;
  *(undefined2 *)(this + 0x78) = 0x13;
  *(undefined2 *)(this + 0x7a) = 0x14;
  *(undefined2 *)(this + 0x7c) = 0x15;
  *(undefined2 *)(this + 0x7e) = 0x16;
  *(undefined2 *)(this + 0x82) = 0x1a;
  *(undefined2 *)(this + 0x84) = 0x1e;
  *(undefined2 *)(this + 0x88) = 0x21;
  *(undefined2 *)(this + 0x8a) = 0x22;
  *(undefined2 *)(this + 0x8c) = 0x24;
  *(undefined2 *)(this + 0x8e) = 0x26;
  *(undefined2 *)(this + 0x90) = 0x2a;
  *(undefined2 *)(this + 0x92) = 0x30;
  *(undefined2 *)(this + 0x94) = 0x34;
  *(undefined2 *)(this + 0x98) = 0x38;
  *(undefined2 *)(this + 0xb0) = 600;
  *(undefined2 *)(this + 0xce) = 600;
  *(undefined2 *)(this + 0x96) = 0x36;
  *(undefined2 *)(this + 0x9a) = 0x3a;
  *(undefined2 *)(this + 0x9c) = 1;
  *(undefined2 *)(this + 0x9e) = 1;
  *(undefined2 *)(this + 0xa0) = 1;
  *(undefined2 *)(this + 0xa2) = 1;
  *(undefined2 *)(this + 0xa4) = 0x32;
  *(undefined2 *)(this + 0xc2) = 0x32;
  *(undefined2 *)(this + 0xa6) = 100;
  *(undefined2 *)(this + 0xc4) = 100;
  *(undefined2 *)(this + 0xa8) = 200;
  *(undefined2 *)(this + 0xc6) = 200;
  *(undefined2 *)(this + 0xaa) = 300;
  *(undefined2 *)(this + 200) = 300;
  *(undefined2 *)(this + 0xac) = 400;
  *(undefined2 *)(this + 0xca) = 400;
  *(undefined2 *)(this + 0xae) = 500;
  *(undefined2 *)(this + 0xcc) = 500;
  *(undefined2 *)(this + 0xb8) = 1000;
  *(undefined2 *)(this + 0xd6) = 1000;
  *(undefined2 *)(this + 0xb2) = 700;
  *(undefined2 *)(this + 0xd0) = 700;
  *(undefined2 *)(this + 0xb4) = 800;
  *(undefined2 *)(this + 0xd2) = 800;
  *(undefined2 *)(this + 0xb6) = 900;
  *(undefined2 *)(this + 0xd4) = 900;
  *(undefined2 *)(this + 0xba) = 0x44c;
  *(undefined2 *)(this + 0xbc) = 0x4b0;
  *(undefined2 *)(this + 0xbe) = 0x514;
  *(undefined2 *)(this + 0xc0) = 2000;
  *(undefined2 *)(this + 0xd8) = 0x44c;
  *(undefined2 *)(this + 0xda) = 0x4b0;
  *(undefined2 *)(this + 0xdc) = 0x514;
  *(undefined2 *)(this + 0xe2) = 2000;
  *(undefined2 *)(this + 0xde) = 0x578;
  *(undefined2 *)(this + 0xe0) = 0x5dc;
  QColor::QColor((QColor *)(this + 0xe4),"#05a2e6");
  QColor::QColor((QColor *)(this + 0xf4),"#05a2e6");
  QColor::QColor((QColor *)(this + 0x104),"#000000");
  local_b8 = (QArrayData *)QString::fromLatin1_helper("#8b9ba4",7);
  QColor::setNamedColor((QString *)(this + 0x114));
  if (*(int *)local_b8 == 0) {
LAB_000220cc:
    QArrayData::deallocate(local_b8,2,4);
  }
  else if (*(int *)local_b8 != -1) {
    do {
      iVar3 = *(int *)local_b8;
      bVar1 = (bool)hasExclusiveAccess(local_b8);
    } while (!bVar1);
    *(int *)local_b8 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000220cc;
  }
  QColor::QColor((QColor *)(this + 0x124),"#FFFFFF");
  QColor::QColor((QColor *)(this + 0x134),"#000000");
  QColor::QColor((QColor *)(this + 0x144),"#000000");
  QColor::QColor((QColor *)(this + 0x154),"#00000000");
  QColor::QColor((QColor *)(this + 0x164),"#FFFFFF");
  QColor::QColor((QColor *)(this + 0x174),"#000000");
  QColor::QColor((QColor *)(this + 0x184),"#888888");
  QColor::QColor((QColor *)(this + 0x194),"#000000");
  QColor::QColor((QColor *)(this + 0x1a4),"#bf9a8b");
  QColor::QColor((QColor *)(this + 0x1b4),"#ffffff");
  QColor::QColor((QColor *)(this + 0x1c4),"#2f2f2f");
  QColor::QColor((QColor *)(this + 0x1d4),"#826558");
  QColor::QColor((QColor *)(this + 0x1e4),"#826558");
  local_b4 = (QArrayData *)QString::fromLatin1_helper("#FFFFFF",7);
  QColor::setNamedColor((QString *)(this + 500));
  if (*(int *)local_b4 == 0) {
LAB_000221e0:
    QArrayData::deallocate(local_b4,2,4);
  }
  else if (*(int *)local_b4 != -1) {
    do {
      iVar3 = *(int *)local_b4;
      bVar1 = (bool)hasExclusiveAccess(local_b4);
    } while (!bVar1);
    *(int *)local_b4 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000221e0;
  }
  QColor::QColor((QColor *)(this + 0x204),"#000000");
  QColor::QColor((QColor *)(this + 0x214),"#2f2f2f");
  QColor::QColor((QColor *)(this + 0x224),"#826558");
  local_b0 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x234));
  if (*(int *)local_b0 == 0) {
LAB_00022254:
    QArrayData::deallocate(local_b0,2,4);
  }
  else if (*(int *)local_b0 != -1) {
    do {
      iVar3 = *(int *)local_b0;
      bVar1 = (bool)hasExclusiveAccess(local_b0);
    } while (!bVar1);
    *(int *)local_b0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022254;
  }
  QColor::QColor((QColor *)(this + 0x244),"#d0ab8b");
  QColor::QColor((QColor *)(this + 0x254),"#826558");
  QColor::QColor((QColor *)(this + 0x264),"#826558");
  local_ac = (QArrayData *)QString::fromLatin1_helper("#1c1b1a",7);
  QColor::setNamedColor((QString *)(this + 0x274));
  if (*(int *)local_ac == 0) {
LAB_000222c8:
    QArrayData::deallocate(local_ac,2,4);
  }
  else if (*(int *)local_ac != -1) {
    do {
      iVar3 = *(int *)local_ac;
      bVar1 = (bool)hasExclusiveAccess(local_ac);
    } while (!bVar1);
    *(int *)local_ac = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000222c8;
  }
  local_a8 = (QArrayData *)QString::fromLatin1_helper("#1c1b1a",7);
  QColor::setNamedColor((QString *)(this + 0x284));
  if (*(int *)local_a8 == 0) {
LAB_0002230c:
    QArrayData::deallocate(local_a8,2,4);
  }
  else if (*(int *)local_a8 != -1) {
    do {
      iVar3 = *(int *)local_a8;
      bVar1 = (bool)hasExclusiveAccess(local_a8);
    } while (!bVar1);
    *(int *)local_a8 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002230c;
  }
  local_a4 = (QArrayData *)QString::fromLatin1_helper("#767676",7);
  QColor::setNamedColor((QString *)(this + 0x294));
  if (*(int *)local_a4 == 0) {
LAB_00022350:
    QArrayData::deallocate(local_a4,2,4);
  }
  else if (*(int *)local_a4 != -1) {
    do {
      iVar3 = *(int *)local_a4;
      bVar1 = (bool)hasExclusiveAccess(local_a4);
    } while (!bVar1);
    *(int *)local_a4 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022350;
  }
  local_a0 = (QArrayData *)QString::fromLatin1_helper("#d0ab8b",7);
  QColor::setNamedColor((QString *)(this + 0x2a4));
  if (*(int *)local_a0 == 0) {
LAB_00022394:
    QArrayData::deallocate(local_a0,2,4);
  }
  else if (*(int *)local_a0 != -1) {
    do {
      iVar3 = *(int *)local_a0;
      bVar1 = (bool)hasExclusiveAccess(local_a0);
    } while (!bVar1);
    *(int *)local_a0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022394;
  }
  QColor::QColor((QColor *)(this + 0x2b4),"#342823");
  local_9c = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x2c4));
  if (*(int *)local_9c == 0) {
LAB_000223e8:
    QArrayData::deallocate(local_9c,2,4);
  }
  else if (*(int *)local_9c != -1) {
    do {
      iVar3 = *(int *)local_9c;
      bVar1 = (bool)hasExclusiveAccess(local_9c);
    } while (!bVar1);
    *(int *)local_9c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000223e8;
  }
  local_98 = (QArrayData *)QString::fromLatin1_helper("#342823",7);
  QColor::setNamedColor((QString *)(this + 0x2d4));
  if (*(int *)local_98 == 0) {
LAB_0002242c:
    QArrayData::deallocate(local_98,2,4);
  }
  else if (*(int *)local_98 != -1) {
    do {
      iVar3 = *(int *)local_98;
      bVar1 = (bool)hasExclusiveAccess(local_98);
    } while (!bVar1);
    *(int *)local_98 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002242c;
  }
  local_94 = (QArrayData *)QString::fromLatin1_helper("#342823",7);
  QColor::setNamedColor((QString *)(this + 0x2e4));
  if (*(int *)local_94 == 0) {
LAB_00022470:
    QArrayData::deallocate(local_94,2,4);
  }
  else if (*(int *)local_94 != -1) {
    do {
      iVar3 = *(int *)local_94;
      bVar1 = (bool)hasExclusiveAccess(local_94);
    } while (!bVar1);
    *(int *)local_94 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022470;
  }
  local_90 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x2f4));
  if (*(int *)local_90 == 0) {
LAB_000224b4:
    QArrayData::deallocate(local_90,2,4);
  }
  else if (*(int *)local_90 != -1) {
    do {
      iVar3 = *(int *)local_90;
      bVar1 = (bool)hasExclusiveAccess(local_90);
    } while (!bVar1);
    *(int *)local_90 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000224b4;
  }
  QColor::QColor((QColor *)(this + 0x304),"#826558");
  local_8c = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x314));
  if (*(int *)local_8c == 0) {
LAB_00022508:
    QArrayData::deallocate(local_8c,2,4);
  }
  else if (*(int *)local_8c != -1) {
    do {
      iVar3 = *(int *)local_8c;
      bVar1 = (bool)hasExclusiveAccess(local_8c);
    } while (!bVar1);
    *(int *)local_8c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022508;
  }
  QColor::QColor((QColor *)(this + 0x324),"#1c1b1a");
  QColor::QColor((QColor *)(this + 0x334),"#83746e");
  QColor::QColor((QColor *)(this + 0x344),"#4884ff");
  local_88 = (QArrayData *)QString::fromLatin1_helper("#d4941a",7);
  QColor::setNamedColor((QString *)(this + 0x354));
  if (*(int *)local_88 == 0) {
LAB_0002257c:
    QArrayData::deallocate(local_88,2,4);
  }
  else if (*(int *)local_88 != -1) {
    do {
      iVar3 = *(int *)local_88;
      bVar1 = (bool)hasExclusiveAccess(local_88);
    } while (!bVar1);
    *(int *)local_88 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002257c;
  }
  local_84 = (QArrayData *)QString::fromLatin1_helper("#e727b3",7);
  QColor::setNamedColor((QString *)(this + 0x364));
  if (*(int *)local_84 == 0) {
LAB_000225c0:
    QArrayData::deallocate(local_84,2,4);
  }
  else if (*(int *)local_84 != -1) {
    do {
      iVar3 = *(int *)local_84;
      bVar1 = (bool)hasExclusiveAccess(local_84);
    } while (!bVar1);
    *(int *)local_84 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000225c0;
  }
  local_80 = (QArrayData *)QString::fromLatin1_helper("#1bc47a",7);
  QColor::setNamedColor((QString *)(this + 0x374));
  if (*(int *)local_80 == 0) {
LAB_00022604:
    QArrayData::deallocate(local_80,2,4);
  }
  else if (*(int *)local_80 != -1) {
    do {
      iVar3 = *(int *)local_80;
      bVar1 = (bool)hasExclusiveAccess(local_80);
    } while (!bVar1);
    *(int *)local_80 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022604;
  }
  local_7c = (QArrayData *)QString::fromLatin1_helper("#f6ff04",7);
  QColor::setNamedColor((QString *)(this + 900));
  if (*(int *)local_7c == 0) {
LAB_00022648:
    QArrayData::deallocate(local_7c,2,4);
  }
  else if (*(int *)local_7c != -1) {
    do {
      iVar3 = *(int *)local_7c;
      bVar1 = (bool)hasExclusiveAccess(local_7c);
    } while (!bVar1);
    *(int *)local_7c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022648;
  }
  QColor::QColor((QColor *)(this + 0x394),"#826558");
  QColor::QColor((QColor *)(this + 0x3a4),"#826558");
  QColor::QColor((QColor *)(this + 0x3b4),"#826558");
  QColor::QColor((QColor *)(this + 0x3c4),"#342823");
  QColor::QColor((QColor *)(this + 0x3d4),"#826558");
  QColor::QColor((QColor *)(this + 0x3e4),"#ff7800");
  local_78 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x3f4));
  if (*(int *)local_78 == 0) {
LAB_000226ec:
    QArrayData::deallocate(local_78,2,4);
  }
  else if (*(int *)local_78 != -1) {
    do {
      iVar3 = *(int *)local_78;
      bVar1 = (bool)hasExclusiveAccess(local_78);
    } while (!bVar1);
    *(int *)local_78 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000226ec;
  }
  local_74 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x404));
  if (*(int *)local_74 == 0) {
LAB_00022734:
    QArrayData::deallocate(local_74,2,4);
  }
  else if (*(int *)local_74 != -1) {
    do {
      iVar3 = *(int *)local_74;
      bVar1 = (bool)hasExclusiveAccess(local_74);
    } while (!bVar1);
    *(int *)local_74 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022734;
  }
  local_70 = (QArrayData *)QString::fromLatin1_helper("#ff9600",7);
  QColor::setNamedColor((QString *)(this + 0x414));
  if (*(int *)local_70 == 0) {
LAB_0002277c:
    QArrayData::deallocate(local_70,2,4);
  }
  else if (*(int *)local_70 != -1) {
    do {
      iVar3 = *(int *)local_70;
      bVar1 = (bool)hasExclusiveAccess(local_70);
    } while (!bVar1);
    *(int *)local_70 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002277c;
  }
  QColor::QColor((QColor *)(this + 0x424),"#FFFFFF");
  local_6c = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x434));
  if (*(int *)local_6c == 0) {
LAB_000227d8:
    QArrayData::deallocate(local_6c,2,4);
  }
  else if (*(int *)local_6c != -1) {
    do {
      iVar3 = *(int *)local_6c;
      bVar1 = (bool)hasExclusiveAccess(local_6c);
    } while (!bVar1);
    *(int *)local_6c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000227d8;
  }
  local_68 = (QArrayData *)QString::fromLatin1_helper("#00000000",9);
  QColor::setNamedColor((QString *)(this + 0x444));
  if (*(int *)local_68 == 0) {
LAB_00022820:
    QArrayData::deallocate(local_68,2,4);
  }
  else if (*(int *)local_68 != -1) {
    do {
      iVar3 = *(int *)local_68;
      bVar1 = (bool)hasExclusiveAccess(local_68);
    } while (!bVar1);
    *(int *)local_68 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022820;
  }
  QColor::QColor((QColor *)(this + 0x454),"#FFFFFF");
  QColor::QColor((QColor *)(this + 0x464),"#826558");
  local_64 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x474));
  if (*(int *)local_64 == 0) {
LAB_00022890:
    QArrayData::deallocate(local_64,2,4);
  }
  else if (*(int *)local_64 != -1) {
    do {
      iVar3 = *(int *)local_64;
      bVar1 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar1);
    *(int *)local_64 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022890;
  }
  local_60 = (QArrayData *)QString::fromLatin1_helper("#342823",7);
  QColor::setNamedColor((QString *)(this + 0x484));
  if (*(int *)local_60 == 0) {
LAB_000228d8:
    QArrayData::deallocate(local_60,2,4);
  }
  else if (*(int *)local_60 != -1) {
    do {
      iVar3 = *(int *)local_60;
      bVar1 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar1);
    *(int *)local_60 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000228d8;
  }
  local_5c = (QArrayData *)QString::fromLatin1_helper("#83746e",7);
  QColor::setNamedColor((QString *)(this + 0x494));
  if (*(int *)local_5c == 0) {
LAB_00022920:
    QArrayData::deallocate(local_5c,2,4);
  }
  else if (*(int *)local_5c != -1) {
    do {
      iVar3 = *(int *)local_5c;
      bVar1 = (bool)hasExclusiveAccess(local_5c);
    } while (!bVar1);
    *(int *)local_5c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022920;
  }
  local_58 = (QArrayData *)QString::fromLatin1_helper("#03cf49",7);
  QColor::setNamedColor((QString *)(this + 0x4a4));
  if (*(int *)local_58 == 0) {
LAB_00022968:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar3 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022968;
  }
  local_54 = (QArrayData *)QString::fromLatin1_helper("#03cf49",7);
  QColor::setNamedColor((QString *)(this + 0x4b4));
  if (*(int *)local_54 == 0) {
LAB_000229b0:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar3 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000229b0;
  }
  local_50 = (QArrayData *)QString::fromLatin1_helper("#ff0000",7);
  QColor::setNamedColor((QString *)(this + 0x4c4));
  if (*(int *)local_50 == 0) {
LAB_000229f8:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar3 = *(int *)local_50;
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *(int *)local_50 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000229f8;
  }
  local_4c = (QArrayData *)QString::fromLatin1_helper("#ff0000",7);
  QColor::setNamedColor((QString *)(this + 0x4d4));
  if (*(int *)local_4c == 0) {
LAB_00022a40:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022a40;
  }
  local_48 = (QArrayData *)QString::fromLatin1_helper("#ff7800",7);
  QColor::setNamedColor((QString *)(this + 0x4e4));
  if (*(int *)local_48 == 0) {
LAB_00022a88:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022a88;
  }
  local_40 = (QArrayData *)QString::fromLatin1_helper("#4fb5e2",7);
  QColor::setNamedColor((QString *)(this + 0x4f4));
  if (*(int *)local_40 == 0) {
LAB_00022ad0:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022ad0;
  }
  QColor::QColor((QColor *)(this + 0x504),"#404141");
  local_3c = 0;
  local_30 = "default";
  local_38 = 0;
  local_40 = (QArrayData *)0x2;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_bc;
  QString::fromUtf8_helper((char *)&local_44,0x4a8a8);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_00022b6c;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_00022b6c;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_00022b6c:
  if (local_bc[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_bc,' ');
  }
  QDebug::~QDebug((QDebug *)&local_bc);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== settings_2571_Label_SkinName_Pixel_ambiance_5 @ 000234e0 size=4404

/* settings_2571_Label_SkinName_Pixel_ambiance_5::settings_2571_Label_SkinName_Pixel_ambiance_5() */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_5::settings_2571_Label_SkinName_Pixel_ambiance_5
          (settings_2571_Label_SkinName_Pixel_ambiance_5 *this)

{
  bool bVar1;
  QTextStream *this_00;
  undefined4 uVar2;
  int iVar3;
  QTextStream *local_9c;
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
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(undefined ***)this = &PTR_metaObject_003e74c8;
  uVar2 = QString::fromAscii_helper("ambiance_5/common_util/",0x17);
  *(undefined4 *)(this + 8) = uVar2;
  uVar2 = QString::fromAscii_helper("1.1",3);
  *(undefined4 *)(this + 0xc) = uVar2;
  uVar2 = QString::fromAscii_helper("0.8",3);
  *(undefined4 *)(this + 0x10) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot",7);
  *(undefined4 *)(this + 0x14) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot Light",0xd);
  *(undefined4 *)(this + 0x18) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed",0x11);
  *(undefined4 *)(this + 0x1c) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed Thin",0x16);
  *(undefined4 *)(this + 0x20) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_5/",0xb);
  *(undefined4 *)(this + 0x24) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_5/PICTOS_tactile/",0x1a);
  *(undefined4 *)(this + 0x28) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_5/PICTOS_disable/",0x1a);
  *(undefined4 *)(this + 0x2c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_5/PICTOS_click/",0x18);
  *(undefined4 *)(this + 0x30) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_5/PICTOS_info/",0x17);
  *(undefined4 *)(this + 0x34) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_5/POI_tactile/",0x17);
  *(undefined4 *)(this + 0x38) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_5/POI_click/",0x15);
  *(undefined4 *)(this + 0x3c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_5/POI_disable/",0x17);
  *(undefined4 *)(this + 0x40) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_5/POI_info/",0x14);
  *(undefined4 *)(this + 0x44) = uVar2;
  uVar2 = QString::fromAscii_helper("",0);
  *(undefined4 *)(this + 0x48) = uVar2;
  uVar2 = QString::fromAscii_helper("_click",6);
  *(undefined4 *)(this + 0x4c) = uVar2;
  uVar2 = QString::fromAscii_helper("_disable",8);
  *(undefined4 *)(this + 0x50) = uVar2;
  *(undefined2 *)(this + 0x54) = 0x18;
  *(undefined2 *)(this + 0x80) = 0x18;
  *(undefined2 *)(this + 0x56) = 0x1f;
  *(undefined2 *)(this + 0x86) = 0x1f;
  *(undefined2 *)(this + 0x58) = 8;
  *(undefined2 *)(this + 0x5a) = 2;
  *(undefined2 *)(this + 0x5c) = 0x8c;
  *(undefined2 *)(this + 0x6a) = 0x8c;
  *(undefined2 *)(this + 0x5e) = 0;
  *(undefined2 *)(this + 0x60) = 0;
  *(undefined2 *)(this + 0x66) = 0;
  *(undefined2 *)(this + 0x68) = 0;
  *(undefined2 *)(this + 0x6c) = 0;
  *(undefined2 *)(this + 0x62) = 0xb4;
  *(undefined2 *)(this + 100) = 0x3c;
  *(undefined2 *)(this + 0x6e) = 10;
  *(undefined2 *)(this + 0x70) = 0xc;
  *(undefined2 *)(this + 0x72) = 0xe;
  *(undefined2 *)(this + 0x74) = 0x10;
  *(undefined2 *)(this + 0x76) = 0x12;
  *(undefined2 *)(this + 0x78) = 0x13;
  *(undefined2 *)(this + 0x7a) = 0x14;
  *(undefined2 *)(this + 0x7c) = 0x15;
  *(undefined2 *)(this + 0x7e) = 0x16;
  *(undefined2 *)(this + 0x82) = 0x1a;
  *(undefined2 *)(this + 0x84) = 0x1e;
  *(undefined2 *)(this + 0x88) = 0x21;
  *(undefined2 *)(this + 0x8a) = 0x22;
  *(undefined2 *)(this + 0x8c) = 0x24;
  *(undefined2 *)(this + 0x8e) = 0x26;
  *(undefined2 *)(this + 0x90) = 0x2a;
  *(undefined2 *)(this + 0x92) = 0x30;
  *(undefined2 *)(this + 0x94) = 0x34;
  *(undefined2 *)(this + 0x98) = 0x38;
  *(undefined2 *)(this + 0xb2) = 700;
  *(undefined2 *)(this + 0xd0) = 700;
  *(undefined2 *)(this + 0x96) = 0x36;
  *(undefined2 *)(this + 0x9a) = 0x3a;
  *(undefined2 *)(this + 0x9c) = 1;
  *(undefined2 *)(this + 0x9e) = 1;
  *(undefined2 *)(this + 0xa0) = 1;
  *(undefined2 *)(this + 0xa2) = 1;
  *(undefined2 *)(this + 0xa4) = 0x32;
  *(undefined2 *)(this + 0xc2) = 0x32;
  *(undefined2 *)(this + 0xa6) = 100;
  *(undefined2 *)(this + 0xc4) = 100;
  *(undefined2 *)(this + 0xa8) = 200;
  *(undefined2 *)(this + 0xc6) = 200;
  *(undefined2 *)(this + 0xaa) = 300;
  *(undefined2 *)(this + 200) = 300;
  *(undefined2 *)(this + 0xac) = 400;
  *(undefined2 *)(this + 0xca) = 400;
  *(undefined2 *)(this + 0xae) = 500;
  *(undefined2 *)(this + 0xcc) = 500;
  *(undefined2 *)(this + 0xb0) = 600;
  *(undefined2 *)(this + 0xce) = 600;
  *(undefined2 *)(this + 0xb6) = 900;
  *(undefined2 *)(this + 0xd4) = 900;
  *(undefined2 *)(this + 0xb4) = 800;
  *(undefined2 *)(this + 0xd2) = 800;
  *(undefined2 *)(this + 0xb8) = 1000;
  *(undefined2 *)(this + 0xd6) = 1000;
  *(undefined2 *)(this + 0xba) = 0x44c;
  *(undefined2 *)(this + 0xbc) = 0x4b0;
  *(undefined2 *)(this + 0xbe) = 0x514;
  *(undefined2 *)(this + 0xc0) = 2000;
  *(undefined2 *)(this + 0xd8) = 0x44c;
  *(undefined2 *)(this + 0xda) = 0x4b0;
  *(undefined2 *)(this + 0xdc) = 0x514;
  *(undefined2 *)(this + 0xe2) = 2000;
  *(undefined2 *)(this + 0xde) = 0x578;
  *(undefined2 *)(this + 0xe0) = 0x5dc;
  local_98 = (QArrayData *)QString::fromLatin1_helper("#05a2e6",7);
  QColor::setNamedColor((QString *)(this + 0xe4));
  if (*(int *)local_98 == 0) {
LAB_000238ac:
    QArrayData::deallocate(local_98,2,4);
  }
  else if (*(int *)local_98 != -1) {
    do {
      iVar3 = *(int *)local_98;
      bVar1 = (bool)hasExclusiveAccess(local_98);
    } while (!bVar1);
    *(int *)local_98 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000238ac;
  }
  local_94 = (QArrayData *)QString::fromLatin1_helper("#05a2e6",7);
  QColor::setNamedColor((QString *)(this + 0xf4));
  if (*(int *)local_94 == 0) {
LAB_000238f0:
    QArrayData::deallocate(local_94,2,4);
  }
  else if (*(int *)local_94 != -1) {
    do {
      iVar3 = *(int *)local_94;
      bVar1 = (bool)hasExclusiveAccess(local_94);
    } while (!bVar1);
    *(int *)local_94 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000238f0;
  }
  local_90 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x104));
  if (*(int *)local_90 == 0) {
LAB_00023934:
    QArrayData::deallocate(local_90,2,4);
  }
  else if (*(int *)local_90 != -1) {
    do {
      iVar3 = *(int *)local_90;
      bVar1 = (bool)hasExclusiveAccess(local_90);
    } while (!bVar1);
    *(int *)local_90 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023934;
  }
  local_8c = (QArrayData *)QString::fromLatin1_helper("#8b9ba4",7);
  QColor::setNamedColor((QString *)(this + 0x114));
  if (*(int *)local_8c == 0) {
LAB_00023978:
    QArrayData::deallocate(local_8c,2,4);
  }
  else if (*(int *)local_8c != -1) {
    do {
      iVar3 = *(int *)local_8c;
      bVar1 = (bool)hasExclusiveAccess(local_8c);
    } while (!bVar1);
    *(int *)local_8c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023978;
  }
  local_88 = (QArrayData *)QString::fromLatin1_helper("#FFFFFF",7);
  QColor::setNamedColor((QString *)(this + 0x124));
  if (*(int *)local_88 == 0) {
LAB_000239bc:
    QArrayData::deallocate(local_88,2,4);
  }
  else if (*(int *)local_88 != -1) {
    do {
      iVar3 = *(int *)local_88;
      bVar1 = (bool)hasExclusiveAccess(local_88);
    } while (!bVar1);
    *(int *)local_88 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000239bc;
  }
  local_84 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x134));
  if (*(int *)local_84 == 0) {
LAB_00023a00:
    QArrayData::deallocate(local_84,2,4);
  }
  else if (*(int *)local_84 != -1) {
    do {
      iVar3 = *(int *)local_84;
      bVar1 = (bool)hasExclusiveAccess(local_84);
    } while (!bVar1);
    *(int *)local_84 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023a00;
  }
  QColor::QColor((QColor *)(this + 0x144),"#000000");
  local_80 = (QArrayData *)QString::fromLatin1_helper("#00000000",9);
  QColor::setNamedColor((QString *)(this + 0x154));
  if (*(int *)local_80 == 0) {
LAB_00023a54:
    QArrayData::deallocate(local_80,2,4);
  }
  else if (*(int *)local_80 != -1) {
    do {
      iVar3 = *(int *)local_80;
      bVar1 = (bool)hasExclusiveAccess(local_80);
    } while (!bVar1);
    *(int *)local_80 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023a54;
  }
  QColor::QColor((QColor *)(this + 0x164),"#FFFFFF");
  QColor::QColor((QColor *)(this + 0x174),"#000000");
  QColor::QColor((QColor *)(this + 0x184),"#888888");
  local_7c = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x194));
  if (*(int *)local_7c == 0) {
LAB_00023ac8:
    QArrayData::deallocate(local_7c,2,4);
  }
  else if (*(int *)local_7c != -1) {
    do {
      iVar3 = *(int *)local_7c;
      bVar1 = (bool)hasExclusiveAccess(local_7c);
    } while (!bVar1);
    *(int *)local_7c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023ac8;
  }
  local_78 = (QArrayData *)QString::fromLatin1_helper("#bf9a8b",7);
  QColor::setNamedColor((QString *)(this + 0x1a4));
  if (*(int *)local_78 == 0) {
LAB_00023b0c:
    QArrayData::deallocate(local_78,2,4);
  }
  else if (*(int *)local_78 != -1) {
    do {
      iVar3 = *(int *)local_78;
      bVar1 = (bool)hasExclusiveAccess(local_78);
    } while (!bVar1);
    *(int *)local_78 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023b0c;
  }
  QColor::QColor((QColor *)(this + 0x1b4),"#ffffff");
  local_74 = (QArrayData *)QString::fromLatin1_helper("#2f2f2f",7);
  QColor::setNamedColor((QString *)(this + 0x1c4));
  if (*(int *)local_74 == 0) {
LAB_00023b60:
    QArrayData::deallocate(local_74,2,4);
  }
  else if (*(int *)local_74 != -1) {
    do {
      iVar3 = *(int *)local_74;
      bVar1 = (bool)hasExclusiveAccess(local_74);
    } while (!bVar1);
    *(int *)local_74 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023b60;
  }
  QColor::QColor((QColor *)(this + 0x1d4),"#826558");
  QColor::QColor((QColor *)(this + 0x1e4),"#826558");
  QColor::QColor((QColor *)(this + 500),"#FFFFFF");
  local_70 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x204));
  if (*(int *)local_70 == 0) {
LAB_00023bd4:
    QArrayData::deallocate(local_70,2,4);
  }
  else if (*(int *)local_70 != -1) {
    do {
      iVar3 = *(int *)local_70;
      bVar1 = (bool)hasExclusiveAccess(local_70);
    } while (!bVar1);
    *(int *)local_70 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023bd4;
  }
  QColor::QColor((QColor *)(this + 0x214),"#2f2f2f");
  QColor::QColor((QColor *)(this + 0x224),"#826558");
  QColor::QColor((QColor *)(this + 0x234),"#826558");
  local_6c = (QArrayData *)QString::fromLatin1_helper("#d0ab8b",7);
  QColor::setNamedColor((QString *)(this + 0x244));
  if (*(int *)local_6c == 0) {
LAB_00023c48:
    QArrayData::deallocate(local_6c,2,4);
  }
  else if (*(int *)local_6c != -1) {
    do {
      iVar3 = *(int *)local_6c;
      bVar1 = (bool)hasExclusiveAccess(local_6c);
    } while (!bVar1);
    *(int *)local_6c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023c48;
  }
  local_68 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x254));
  if (*(int *)local_68 == 0) {
LAB_00023c8c:
    QArrayData::deallocate(local_68,2,4);
  }
  else if (*(int *)local_68 != -1) {
    do {
      iVar3 = *(int *)local_68;
      bVar1 = (bool)hasExclusiveAccess(local_68);
    } while (!bVar1);
    *(int *)local_68 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023c8c;
  }
  QColor::QColor((QColor *)(this + 0x264),"#826558");
  local_64 = (QArrayData *)QString::fromLatin1_helper("#1c1b1a",7);
  QColor::setNamedColor((QString *)(this + 0x274));
  if (*(int *)local_64 == 0) {
LAB_00023ce0:
    QArrayData::deallocate(local_64,2,4);
  }
  else if (*(int *)local_64 != -1) {
    do {
      iVar3 = *(int *)local_64;
      bVar1 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar1);
    *(int *)local_64 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023ce0;
  }
  QColor::QColor((QColor *)(this + 0x284),"#1c1b1a");
  QColor::QColor((QColor *)(this + 0x294),"#767676");
  QColor::QColor((QColor *)(this + 0x2a4),"#d0ab8b");
  local_60 = (QArrayData *)QString::fromLatin1_helper("#342823",7);
  QColor::setNamedColor((QString *)(this + 0x2b4));
  if (*(int *)local_60 == 0) {
LAB_00023d54:
    QArrayData::deallocate(local_60,2,4);
  }
  else if (*(int *)local_60 != -1) {
    do {
      iVar3 = *(int *)local_60;
      bVar1 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar1);
    *(int *)local_60 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023d54;
  }
  local_5c = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x2c4));
  if (*(int *)local_5c == 0) {
LAB_00023d98:
    QArrayData::deallocate(local_5c,2,4);
  }
  else if (*(int *)local_5c != -1) {
    do {
      iVar3 = *(int *)local_5c;
      bVar1 = (bool)hasExclusiveAccess(local_5c);
    } while (!bVar1);
    *(int *)local_5c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023d98;
  }
  QColor::QColor((QColor *)(this + 0x2d4),"#342823");
  local_58 = (QArrayData *)QString::fromLatin1_helper("#342823",7);
  QColor::setNamedColor((QString *)(this + 0x2e4));
  if (*(int *)local_58 == 0) {
LAB_00023dec:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar3 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023dec;
  }
  QColor::QColor((QColor *)(this + 0x2f4),"#826558");
  local_54 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x304));
  if (*(int *)local_54 == 0) {
LAB_00023e40:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar3 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023e40;
  }
  QColor::QColor((QColor *)(this + 0x314),"#826558");
  QColor::QColor((QColor *)(this + 0x324),"#1c1b1a");
  local_50 = (QArrayData *)QString::fromLatin1_helper("#83746e",7);
  QColor::setNamedColor((QString *)(this + 0x334));
  if (*(int *)local_50 == 0) {
LAB_00023ea4:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar3 = *(int *)local_50;
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *(int *)local_50 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023ea4;
  }
  QColor::QColor((QColor *)(this + 0x344),"#4884ff");
  local_4c = (QArrayData *)QString::fromLatin1_helper("#d4941a",7);
  QColor::setNamedColor((QString *)(this + 0x354));
  if (*(int *)local_4c == 0) {
LAB_00023ef8:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023ef8;
  }
  QColor::QColor((QColor *)(this + 0x364),"#e727b3");
  QColor::QColor((QColor *)(this + 0x374),"#1bc47a");
  QColor::QColor((QColor *)(this + 900),"#f6ff04");
  QColor::QColor((QColor *)(this + 0x394),"#826558");
  QColor::QColor((QColor *)(this + 0x3a4),"#826558");
  local_48 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x3b4));
  if (*(int *)local_48 == 0) {
LAB_00023f8c:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023f8c;
  }
  QColor::QColor((QColor *)(this + 0x3c4),"#342823");
  QColor::QColor((QColor *)(this + 0x3d4),"#826558");
  QColor::QColor((QColor *)(this + 0x3e4),"#ff7800");
  QColor::QColor((QColor *)(this + 0x3f4),"#000000");
  QColor::QColor((QColor *)(this + 0x404),"#000000");
  QColor::QColor((QColor *)(this + 0x414),"#ff9600");
  QColor::QColor((QColor *)(this + 0x424),"#FFFFFF");
  QColor::QColor((QColor *)(this + 0x434),"#000000");
  QColor::QColor((QColor *)(this + 0x444),"#00000000");
  QColor::QColor((QColor *)(this + 0x454),"#FFFFFF");
  QColor::QColor((QColor *)(this + 0x464),"#826558");
  QColor::QColor((QColor *)(this + 0x474),"#826558");
  QColor::QColor((QColor *)(this + 0x484),"#342823");
  QColor::QColor((QColor *)(this + 0x494),"#83746e");
  QColor::QColor((QColor *)(this + 0x4a4),"#03cf49");
  QColor::QColor((QColor *)(this + 0x4b4),"#03cf49");
  QColor::QColor((QColor *)(this + 0x4c4),"#ff0000");
  QColor::QColor((QColor *)(this + 0x4d4),"#ff0000");
  QColor::QColor((QColor *)(this + 0x4e4),"#ff7800");
  QColor::QColor((QColor *)(this + 0x4f4),"#4fb5e2");
  local_40 = (QArrayData *)QString::fromLatin1_helper("#404141",7);
  QColor::setNamedColor((QString *)(this + 0x504));
  if (*(int *)local_40 == 0) {
LAB_00024154:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00024154;
  }
  local_30 = "default";
  local_40 = (QArrayData *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_9c;
  QString::fromUtf8_helper((char *)&local_44,0x4a908);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_000241dc;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_000241dc;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_000241dc:
  if (local_9c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_9c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_9c);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== settings_2571_Label_SkinName_Pixel_ambiance_6 @ 00024990 size=4596

/* settings_2571_Label_SkinName_Pixel_ambiance_6::settings_2571_Label_SkinName_Pixel_ambiance_6() */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_6::settings_2571_Label_SkinName_Pixel_ambiance_6
          (settings_2571_Label_SkinName_Pixel_ambiance_6 *this)

{
  bool bVar1;
  QTextStream *this_00;
  undefined4 uVar2;
  int iVar3;
  QTextStream *local_a4;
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
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(undefined ***)this = &PTR_metaObject_003e7528;
  uVar2 = QString::fromAscii_helper("ambiance_6/common_util/",0x17);
  *(undefined4 *)(this + 8) = uVar2;
  uVar2 = QString::fromAscii_helper("1.1",3);
  *(undefined4 *)(this + 0xc) = uVar2;
  uVar2 = QString::fromAscii_helper("0.8",3);
  *(undefined4 *)(this + 0x10) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot",7);
  *(undefined4 *)(this + 0x14) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot Light",0xd);
  *(undefined4 *)(this + 0x18) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed",0x11);
  *(undefined4 *)(this + 0x1c) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed Thin",0x16);
  *(undefined4 *)(this + 0x20) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_6/",0xb);
  *(undefined4 *)(this + 0x24) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_6/PICTOS_tactile/",0x1a);
  *(undefined4 *)(this + 0x28) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_6/PICTOS_disable/",0x1a);
  *(undefined4 *)(this + 0x2c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_6/PICTOS_click/",0x18);
  *(undefined4 *)(this + 0x30) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_6/PICTOS_info/",0x17);
  *(undefined4 *)(this + 0x34) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_6/POI_tactile/",0x17);
  *(undefined4 *)(this + 0x38) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_6/POI_click/",0x15);
  *(undefined4 *)(this + 0x3c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_6/POI_disable/",0x17);
  *(undefined4 *)(this + 0x40) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_6/POI_info/",0x14);
  *(undefined4 *)(this + 0x44) = uVar2;
  uVar2 = QString::fromAscii_helper("",0);
  *(undefined4 *)(this + 0x48) = uVar2;
  uVar2 = QString::fromAscii_helper("_click",6);
  *(undefined4 *)(this + 0x4c) = uVar2;
  uVar2 = QString::fromAscii_helper("_disable",8);
  *(undefined4 *)(this + 0x50) = uVar2;
  *(undefined2 *)(this + 0x54) = 0x18;
  *(undefined2 *)(this + 0x80) = 0x18;
  *(undefined2 *)(this + 0x56) = 0x1f;
  *(undefined2 *)(this + 0x86) = 0x1f;
  *(undefined2 *)(this + 0x58) = 8;
  *(undefined2 *)(this + 0x5a) = 2;
  *(undefined2 *)(this + 0x5c) = 0x8c;
  *(undefined2 *)(this + 0x6a) = 0x8c;
  *(undefined2 *)(this + 0x5e) = 0;
  *(undefined2 *)(this + 0x60) = 0;
  *(undefined2 *)(this + 0x66) = 0;
  *(undefined2 *)(this + 0x68) = 0;
  *(undefined2 *)(this + 0x6c) = 0;
  *(undefined2 *)(this + 0x62) = 0xb4;
  *(undefined2 *)(this + 100) = 0x3c;
  *(undefined2 *)(this + 0x6e) = 10;
  *(undefined2 *)(this + 0x70) = 0xc;
  *(undefined2 *)(this + 0x72) = 0xe;
  *(undefined2 *)(this + 0x74) = 0x10;
  *(undefined2 *)(this + 0x76) = 0x12;
  *(undefined2 *)(this + 0x78) = 0x13;
  *(undefined2 *)(this + 0x7a) = 0x14;
  *(undefined2 *)(this + 0x7c) = 0x15;
  *(undefined2 *)(this + 0x7e) = 0x16;
  *(undefined2 *)(this + 0x82) = 0x1a;
  *(undefined2 *)(this + 0x84) = 0x1e;
  *(undefined2 *)(this + 0x88) = 0x21;
  *(undefined2 *)(this + 0x8a) = 0x22;
  *(undefined2 *)(this + 0x8c) = 0x24;
  *(undefined2 *)(this + 0x8e) = 0x26;
  *(undefined2 *)(this + 0x90) = 0x2a;
  *(undefined2 *)(this + 0x92) = 0x30;
  *(undefined2 *)(this + 0x94) = 0x34;
  *(undefined2 *)(this + 0x98) = 0x38;
  *(undefined2 *)(this + 0xb0) = 600;
  *(undefined2 *)(this + 0xce) = 600;
  *(undefined2 *)(this + 0x96) = 0x36;
  *(undefined2 *)(this + 0x9a) = 0x3a;
  *(undefined2 *)(this + 0x9c) = 1;
  *(undefined2 *)(this + 0x9e) = 1;
  *(undefined2 *)(this + 0xa0) = 1;
  *(undefined2 *)(this + 0xa2) = 1;
  *(undefined2 *)(this + 0xa4) = 0x32;
  *(undefined2 *)(this + 0xc2) = 0x32;
  *(undefined2 *)(this + 0xa6) = 100;
  *(undefined2 *)(this + 0xc4) = 100;
  *(undefined2 *)(this + 0xa8) = 200;
  *(undefined2 *)(this + 0xc6) = 200;
  *(undefined2 *)(this + 0xaa) = 300;
  *(undefined2 *)(this + 200) = 300;
  *(undefined2 *)(this + 0xac) = 400;
  *(undefined2 *)(this + 0xca) = 400;
  *(undefined2 *)(this + 0xae) = 500;
  *(undefined2 *)(this + 0xcc) = 500;
  *(undefined2 *)(this + 0xb8) = 1000;
  *(undefined2 *)(this + 0xd6) = 1000;
  *(undefined2 *)(this + 0xb2) = 700;
  *(undefined2 *)(this + 0xd0) = 700;
  *(undefined2 *)(this + 0xb4) = 800;
  *(undefined2 *)(this + 0xd2) = 800;
  *(undefined2 *)(this + 0xb6) = 900;
  *(undefined2 *)(this + 0xd4) = 900;
  *(undefined2 *)(this + 0xba) = 0x44c;
  *(undefined2 *)(this + 0xbc) = 0x4b0;
  *(undefined2 *)(this + 0xbe) = 0x514;
  *(undefined2 *)(this + 0xc0) = 2000;
  *(undefined2 *)(this + 0xd8) = 0x44c;
  *(undefined2 *)(this + 0xda) = 0x4b0;
  *(undefined2 *)(this + 0xdc) = 0x514;
  *(undefined2 *)(this + 0xe2) = 2000;
  *(undefined2 *)(this + 0xde) = 0x578;
  *(undefined2 *)(this + 0xe0) = 0x5dc;
  QColor::QColor((QColor *)(this + 0xe4),"#05a2e6");
  local_a0 = (QArrayData *)QString::fromLatin1_helper("#05a2e6",7);
  QColor::setNamedColor((QString *)(this + 0xf4));
  if (*(int *)local_a0 == 0) {
LAB_00024d6c:
    QArrayData::deallocate(local_a0,2,4);
  }
  else if (*(int *)local_a0 != -1) {
    do {
      iVar3 = *(int *)local_a0;
      bVar1 = (bool)hasExclusiveAccess(local_a0);
    } while (!bVar1);
    *(int *)local_a0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00024d6c;
  }
  QColor::QColor((QColor *)(this + 0x104),"#000000");
  QColor::QColor((QColor *)(this + 0x114),"#8b9ba4");
  local_9c = (QArrayData *)QString::fromLatin1_helper("#FFFFFF",7);
  QColor::setNamedColor((QString *)(this + 0x124));
  if (*(int *)local_9c == 0) {
LAB_00024dd0:
    QArrayData::deallocate(local_9c,2,4);
  }
  else if (*(int *)local_9c != -1) {
    do {
      iVar3 = *(int *)local_9c;
      bVar1 = (bool)hasExclusiveAccess(local_9c);
    } while (!bVar1);
    *(int *)local_9c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00024dd0;
  }
  local_98 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x134));
  if (*(int *)local_98 == 0) {
LAB_00024e14:
    QArrayData::deallocate(local_98,2,4);
  }
  else if (*(int *)local_98 != -1) {
    do {
      iVar3 = *(int *)local_98;
      bVar1 = (bool)hasExclusiveAccess(local_98);
    } while (!bVar1);
    *(int *)local_98 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00024e14;
  }
  local_94 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x144));
  if (*(int *)local_94 == 0) {
LAB_00024e58:
    QArrayData::deallocate(local_94,2,4);
  }
  else if (*(int *)local_94 != -1) {
    do {
      iVar3 = *(int *)local_94;
      bVar1 = (bool)hasExclusiveAccess(local_94);
    } while (!bVar1);
    *(int *)local_94 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00024e58;
  }
  local_90 = (QArrayData *)QString::fromLatin1_helper("#00000000",9);
  QColor::setNamedColor((QString *)(this + 0x154));
  if (*(int *)local_90 == 0) {
LAB_00024e9c:
    QArrayData::deallocate(local_90,2,4);
  }
  else if (*(int *)local_90 != -1) {
    do {
      iVar3 = *(int *)local_90;
      bVar1 = (bool)hasExclusiveAccess(local_90);
    } while (!bVar1);
    *(int *)local_90 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00024e9c;
  }
  local_8c = (QArrayData *)QString::fromLatin1_helper("#FFFFFF",7);
  QColor::setNamedColor((QString *)(this + 0x164));
  if (*(int *)local_8c == 0) {
LAB_00024ee0:
    QArrayData::deallocate(local_8c,2,4);
  }
  else if (*(int *)local_8c != -1) {
    do {
      iVar3 = *(int *)local_8c;
      bVar1 = (bool)hasExclusiveAccess(local_8c);
    } while (!bVar1);
    *(int *)local_8c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00024ee0;
  }
  local_88 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x174));
  if (*(int *)local_88 == 0) {
LAB_00024f24:
    QArrayData::deallocate(local_88,2,4);
  }
  else if (*(int *)local_88 != -1) {
    do {
      iVar3 = *(int *)local_88;
      bVar1 = (bool)hasExclusiveAccess(local_88);
    } while (!bVar1);
    *(int *)local_88 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00024f24;
  }
  local_84 = (QArrayData *)QString::fromLatin1_helper("#888888",7);
  QColor::setNamedColor((QString *)(this + 0x184));
  if (*(int *)local_84 == 0) {
LAB_00024f68:
    QArrayData::deallocate(local_84,2,4);
  }
  else if (*(int *)local_84 != -1) {
    do {
      iVar3 = *(int *)local_84;
      bVar1 = (bool)hasExclusiveAccess(local_84);
    } while (!bVar1);
    *(int *)local_84 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00024f68;
  }
  QColor::QColor((QColor *)(this + 0x194),"#000000");
  QColor::QColor((QColor *)(this + 0x1a4),"#bf9a8b");
  QColor::QColor((QColor *)(this + 0x1b4),"#ffffff");
  QColor::QColor((QColor *)(this + 0x1c4),"#2f2f2f");
  local_80 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x1d4));
  if (*(int *)local_80 == 0) {
LAB_00024fec:
    QArrayData::deallocate(local_80,2,4);
  }
  else if (*(int *)local_80 != -1) {
    do {
      iVar3 = *(int *)local_80;
      bVar1 = (bool)hasExclusiveAccess(local_80);
    } while (!bVar1);
    *(int *)local_80 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00024fec;
  }
  QColor::QColor((QColor *)(this + 0x1e4),"#826558");
  QColor::QColor((QColor *)(this + 500),"#FFFFFF");
  QColor::QColor((QColor *)(this + 0x204),"#000000");
  local_7c = (QArrayData *)QString::fromLatin1_helper("#2f2f2f",7);
  QColor::setNamedColor((QString *)(this + 0x214));
  if (*(int *)local_7c == 0) {
LAB_00025060:
    QArrayData::deallocate(local_7c,2,4);
  }
  else if (*(int *)local_7c != -1) {
    do {
      iVar3 = *(int *)local_7c;
      bVar1 = (bool)hasExclusiveAccess(local_7c);
    } while (!bVar1);
    *(int *)local_7c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00025060;
  }
  local_78 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x224));
  if (*(int *)local_78 == 0) {
LAB_000250a4:
    QArrayData::deallocate(local_78,2,4);
  }
  else if (*(int *)local_78 != -1) {
    do {
      iVar3 = *(int *)local_78;
      bVar1 = (bool)hasExclusiveAccess(local_78);
    } while (!bVar1);
    *(int *)local_78 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000250a4;
  }
  local_74 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x234));
  if (*(int *)local_74 == 0) {
LAB_000250e8:
    QArrayData::deallocate(local_74,2,4);
  }
  else if (*(int *)local_74 != -1) {
    do {
      iVar3 = *(int *)local_74;
      bVar1 = (bool)hasExclusiveAccess(local_74);
    } while (!bVar1);
    *(int *)local_74 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000250e8;
  }
  local_70 = (QArrayData *)QString::fromLatin1_helper("#d0ab8b",7);
  QColor::setNamedColor((QString *)(this + 0x244));
  if (*(int *)local_70 == 0) {
LAB_0002512c:
    QArrayData::deallocate(local_70,2,4);
  }
  else if (*(int *)local_70 != -1) {
    do {
      iVar3 = *(int *)local_70;
      bVar1 = (bool)hasExclusiveAccess(local_70);
    } while (!bVar1);
    *(int *)local_70 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002512c;
  }
  QColor::QColor((QColor *)(this + 0x254),"#826558");
  local_6c = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x264));
  if (*(int *)local_6c == 0) {
LAB_00025180:
    QArrayData::deallocate(local_6c,2,4);
  }
  else if (*(int *)local_6c != -1) {
    do {
      iVar3 = *(int *)local_6c;
      bVar1 = (bool)hasExclusiveAccess(local_6c);
    } while (!bVar1);
    *(int *)local_6c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00025180;
  }
  local_68 = (QArrayData *)QString::fromLatin1_helper("#1c1b1a",7);
  QColor::setNamedColor((QString *)(this + 0x274));
  if (*(int *)local_68 == 0) {
LAB_000251c4:
    QArrayData::deallocate(local_68,2,4);
  }
  else if (*(int *)local_68 != -1) {
    do {
      iVar3 = *(int *)local_68;
      bVar1 = (bool)hasExclusiveAccess(local_68);
    } while (!bVar1);
    *(int *)local_68 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000251c4;
  }
  local_64 = (QArrayData *)QString::fromLatin1_helper("#1c1b1a",7);
  QColor::setNamedColor((QString *)(this + 0x284));
  if (*(int *)local_64 == 0) {
LAB_00025208:
    QArrayData::deallocate(local_64,2,4);
  }
  else if (*(int *)local_64 != -1) {
    do {
      iVar3 = *(int *)local_64;
      bVar1 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar1);
    *(int *)local_64 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00025208;
  }
  QColor::QColor((QColor *)(this + 0x294),"#767676");
  local_60 = (QArrayData *)QString::fromLatin1_helper("#d0ab8b",7);
  QColor::setNamedColor((QString *)(this + 0x2a4));
  if (*(int *)local_60 == 0) {
LAB_0002525c:
    QArrayData::deallocate(local_60,2,4);
  }
  else if (*(int *)local_60 != -1) {
    do {
      iVar3 = *(int *)local_60;
      bVar1 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar1);
    *(int *)local_60 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002525c;
  }
  QColor::QColor((QColor *)(this + 0x2b4),"#342823");
  QColor::QColor((QColor *)(this + 0x2c4),"#826558");
  QColor::QColor((QColor *)(this + 0x2d4),"#342823");
  QColor::QColor((QColor *)(this + 0x2e4),"#342823");
  QColor::QColor((QColor *)(this + 0x2f4),"#826558");
  QColor::QColor((QColor *)(this + 0x304),"#826558");
  local_5c = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x314));
  if (*(int *)local_5c == 0) {
LAB_00025300:
    QArrayData::deallocate(local_5c,2,4);
  }
  else if (*(int *)local_5c != -1) {
    do {
      iVar3 = *(int *)local_5c;
      bVar1 = (bool)hasExclusiveAccess(local_5c);
    } while (!bVar1);
    *(int *)local_5c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00025300;
  }
  QColor::QColor((QColor *)(this + 0x324),"#1c1b1a");
  local_58 = (QArrayData *)QString::fromLatin1_helper("#83746e",7);
  QColor::setNamedColor((QString *)(this + 0x334));
  if (*(int *)local_58 == 0) {
LAB_00025354:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar3 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00025354;
  }
  QColor::QColor((QColor *)(this + 0x344),"#4884ff");
  QColor::QColor((QColor *)(this + 0x354),"#d4941a");
  QColor::QColor((QColor *)(this + 0x364),"#e727b3");
  QColor::QColor((QColor *)(this + 0x374),"#1bc47a");
  QColor::QColor((QColor *)(this + 900),"#f6ff04");
  local_54 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x394));
  if (*(int *)local_54 == 0) {
LAB_000253e8:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar3 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000253e8;
  }
  local_50 = (QArrayData *)QString::fromLatin1_helper("#826558",7);
  QColor::setNamedColor((QString *)(this + 0x3a4));
  if (*(int *)local_50 == 0) {
LAB_0002542c:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar3 = *(int *)local_50;
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *(int *)local_50 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002542c;
  }
  QColor::QColor((QColor *)(this + 0x3b4),"#826558");
  QColor::QColor((QColor *)(this + 0x3c4),"#342823");
  QColor::QColor((QColor *)(this + 0x3d4),"#826558");
  QColor::QColor((QColor *)(this + 0x3e4),"#ff7800");
  QColor::QColor((QColor *)(this + 0x3f4),"#000000");
  QColor::QColor((QColor *)(this + 0x404),"#000000");
  local_4c = (QArrayData *)QString::fromLatin1_helper("#ff9600",7);
  QColor::setNamedColor((QString *)(this + 0x414));
  if (*(int *)local_4c == 0) {
LAB_000254d8:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000254d8;
  }
  QColor::QColor((QColor *)(this + 0x424),"#FFFFFF");
  local_48 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x434));
  if (*(int *)local_48 == 0) {
LAB_00025534:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00025534;
  }
  QColor::QColor((QColor *)(this + 0x444),"#00000000");
  QColor::QColor((QColor *)(this + 0x454),"#FFFFFF");
  QColor::QColor((QColor *)(this + 0x464),"#826558");
  QColor::QColor((QColor *)(this + 0x474),"#826558");
  QColor::QColor((QColor *)(this + 0x484),"#342823");
  QColor::QColor((QColor *)(this + 0x494),"#83746e");
  QColor::QColor((QColor *)(this + 0x4a4),"#03cf49");
  local_40 = (QArrayData *)QString::fromLatin1_helper("#03cf49",7);
  QColor::setNamedColor((QString *)(this + 0x4b4));
  if (*(int *)local_40 == 0) {
LAB_00025608:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00025608;
  }
  QColor::QColor((QColor *)(this + 0x4c4),"#ff0000");
  QColor::QColor((QColor *)(this + 0x4d4),"#ff0000");
  QColor::QColor((QColor *)(this + 0x4e4),"#ff7800");
  QColor::QColor((QColor *)(this + 0x4f4),"#4fb5e2");
  QColor::QColor((QColor *)(this + 0x504),"#404141");
  local_30 = "default";
  local_40 = (QArrayData *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_a4;
  QString::fromUtf8_helper((char *)&local_44,0x4a968);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_000256f4;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_000256f4;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_000256f4:
  if (local_a4[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_a4,' ');
  }
  QDebug::~QDebug((QDebug *)&local_a4);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ambiance_BOOST_name @ 00025f18 size=4496

/* ambiance_BOOST_name::ambiance_BOOST_name() */

void __thiscall ambiance_BOOST_name::ambiance_BOOST_name(ambiance_BOOST_name *this)

{
  bool bVar1;
  QTextStream *this_00;
  undefined4 uVar2;
  int iVar3;
  QTextStream *local_a0;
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
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(undefined ***)this = &PTR_metaObject_003e6568;
  uVar2 = QString::fromAscii_helper("ambiance_Tonic/common_util/",0x1b);
  *(undefined4 *)(this + 8) = uVar2;
  uVar2 = QString::fromAscii_helper("1.1",3);
  *(undefined4 *)(this + 0xc) = uVar2;
  uVar2 = QString::fromAscii_helper("0.8",3);
  *(undefined4 *)(this + 0x10) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot",7);
  *(undefined4 *)(this + 0x14) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot Lt",10);
  *(undefined4 *)(this + 0x18) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed",0x11);
  *(undefined4 *)(this + 0x1c) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed Thin",0x16);
  *(undefined4 *)(this + 0x20) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Tonic/",0xf);
  *(undefined4 *)(this + 0x24) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Tonic/PICTOS_tactile/",0x1e);
  *(undefined4 *)(this + 0x28) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Tonic/PICTOS_disable/",0x1e);
  *(undefined4 *)(this + 0x2c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Tonic/PICTOS_click/",0x1c);
  *(undefined4 *)(this + 0x30) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Tonic/PICTOS_info/",0x1b);
  *(undefined4 *)(this + 0x34) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Tonic/POI_tactile/",0x1b);
  *(undefined4 *)(this + 0x38) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Tonic/POI_click/",0x19);
  *(undefined4 *)(this + 0x3c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Tonic/POI_disable/",0x1b);
  *(undefined4 *)(this + 0x40) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Tonic/POI_info/",0x18);
  *(undefined4 *)(this + 0x44) = uVar2;
  uVar2 = QString::fromAscii_helper("",0);
  *(undefined4 *)(this + 0x48) = uVar2;
  uVar2 = QString::fromAscii_helper("_click",6);
  *(undefined4 *)(this + 0x4c) = uVar2;
  uVar2 = QString::fromAscii_helper("_disable",8);
  *(undefined4 *)(this + 0x50) = uVar2;
  *(undefined2 *)(this + 0x54) = 0x18;
  *(undefined2 *)(this + 0x80) = 0x18;
  *(undefined2 *)(this + 0x56) = 0x1f;
  *(undefined2 *)(this + 0x86) = 0x1f;
  *(undefined2 *)(this + 0x58) = 8;
  *(undefined2 *)(this + 0x5a) = 2;
  *(undefined2 *)(this + 0x5c) = 0x8c;
  *(undefined2 *)(this + 0x6a) = 0x8c;
  *(undefined2 *)(this + 0x5e) = 0;
  *(undefined2 *)(this + 0x60) = 0;
  *(undefined2 *)(this + 0x66) = 0;
  *(undefined2 *)(this + 0x68) = 0;
  *(undefined2 *)(this + 0x6c) = 0;
  *(undefined2 *)(this + 0x62) = 0xb4;
  *(undefined2 *)(this + 100) = 0x3c;
  *(undefined2 *)(this + 0x6e) = 10;
  *(undefined2 *)(this + 0x70) = 0xc;
  *(undefined2 *)(this + 0x72) = 0xe;
  *(undefined2 *)(this + 0x74) = 0x10;
  *(undefined2 *)(this + 0x76) = 0x12;
  *(undefined2 *)(this + 0x78) = 0x13;
  *(undefined2 *)(this + 0x7a) = 0x14;
  *(undefined2 *)(this + 0x7c) = 0x15;
  *(undefined2 *)(this + 0x7e) = 0x16;
  *(undefined2 *)(this + 0x82) = 0x1a;
  *(undefined2 *)(this + 0x84) = 0x1e;
  *(undefined2 *)(this + 0x88) = 0x21;
  *(undefined2 *)(this + 0x8a) = 0x22;
  *(undefined2 *)(this + 0x8c) = 0x24;
  *(undefined2 *)(this + 0x8e) = 0x26;
  *(undefined2 *)(this + 0x90) = 0x2a;
  *(undefined2 *)(this + 0x92) = 0x30;
  *(undefined2 *)(this + 0x94) = 0x34;
  *(undefined2 *)(this + 0x98) = 0x38;
  *(undefined2 *)(this + 0xb2) = 700;
  *(undefined2 *)(this + 0xd0) = 700;
  *(undefined2 *)(this + 0x96) = 0x36;
  *(undefined2 *)(this + 0x9a) = 0x3a;
  *(undefined2 *)(this + 0x9c) = 1;
  *(undefined2 *)(this + 0x9e) = 1;
  *(undefined2 *)(this + 0xa0) = 1;
  *(undefined2 *)(this + 0xa2) = 1;
  *(undefined2 *)(this + 0xa4) = 0x32;
  *(undefined2 *)(this + 0xc2) = 0x32;
  *(undefined2 *)(this + 0xa6) = 100;
  *(undefined2 *)(this + 0xc4) = 100;
  *(undefined2 *)(this + 0xa8) = 200;
  *(undefined2 *)(this + 0xc6) = 200;
  *(undefined2 *)(this + 0xaa) = 300;
  *(undefined2 *)(this + 200) = 300;
  *(undefined2 *)(this + 0xac) = 400;
  *(undefined2 *)(this + 0xca) = 400;
  *(undefined2 *)(this + 0xae) = 500;
  *(undefined2 *)(this + 0xcc) = 500;
  *(undefined2 *)(this + 0xb0) = 600;
  *(undefined2 *)(this + 0xce) = 600;
  *(undefined2 *)(this + 0xb6) = 900;
  *(undefined2 *)(this + 0xd4) = 900;
  *(undefined2 *)(this + 0xb4) = 800;
  *(undefined2 *)(this + 0xd2) = 800;
  *(undefined2 *)(this + 0xb8) = 1000;
  *(undefined2 *)(this + 0xd6) = 1000;
  *(undefined2 *)(this + 0xba) = 0x44c;
  *(undefined2 *)(this + 0xbc) = 0x4b0;
  *(undefined2 *)(this + 0xbe) = 0x514;
  *(undefined2 *)(this + 0xc0) = 2000;
  *(undefined2 *)(this + 0xd8) = 0x44c;
  *(undefined2 *)(this + 0xda) = 0x4b0;
  *(undefined2 *)(this + 0xdc) = 0x514;
  *(undefined2 *)(this + 0xe2) = 2000;
  *(undefined2 *)(this + 0xde) = 0x578;
  *(undefined2 *)(this + 0xe0) = 0x5dc;
  local_9c = (QArrayData *)QString::fromLatin1_helper("#D41425",7);
  QColor::setNamedColor((QString *)(this + 0xe4));
  if (*(int *)local_9c == 0) {
LAB_000262e4:
    QArrayData::deallocate(local_9c,2,4);
  }
  else if (*(int *)local_9c != -1) {
    do {
      iVar3 = *(int *)local_9c;
      bVar1 = (bool)hasExclusiveAccess(local_9c);
    } while (!bVar1);
    *(int *)local_9c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000262e4;
  }
  local_98 = (QArrayData *)QString::fromLatin1_helper("#D41425",7);
  QColor::setNamedColor((QString *)(this + 0xf4));
  if (*(int *)local_98 == 0) {
LAB_00026328:
    QArrayData::deallocate(local_98,2,4);
  }
  else if (*(int *)local_98 != -1) {
    do {
      iVar3 = *(int *)local_98;
      bVar1 = (bool)hasExclusiveAccess(local_98);
    } while (!bVar1);
    *(int *)local_98 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026328;
  }
  QColor::QColor((QColor *)(this + 0x104),"#000000");
  QColor::QColor((QColor *)(this + 0x114),"#880419");
  QColor::QColor((QColor *)(this + 0x124),"#eeeeff");
  QColor::QColor((QColor *)(this + 0x134),"#000000");
  QColor::QColor((QColor *)(this + 0x144),"#000000");
  QColor::QColor((QColor *)(this + 0x154),"#00000000");
  local_94 = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x164));
  if (*(int *)local_94 == 0) {
LAB_000263cc:
    QArrayData::deallocate(local_94,2,4);
  }
  else if (*(int *)local_94 != -1) {
    do {
      iVar3 = *(int *)local_94;
      bVar1 = (bool)hasExclusiveAccess(local_94);
    } while (!bVar1);
    *(int *)local_94 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000263cc;
  }
  local_90 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x174));
  if (*(int *)local_90 == 0) {
LAB_00026410:
    QArrayData::deallocate(local_90,2,4);
  }
  else if (*(int *)local_90 != -1) {
    do {
      iVar3 = *(int *)local_90;
      bVar1 = (bool)hasExclusiveAccess(local_90);
    } while (!bVar1);
    *(int *)local_90 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026410;
  }
  QColor::QColor((QColor *)(this + 0x184),"#7886A4");
  QColor::QColor((QColor *)(this + 0x194),"#eeeeff");
  QColor::QColor((QColor *)(this + 0x1a4),"#000000");
  QColor::QColor((QColor *)(this + 0x1b4),"#D41425");
  QColor::QColor((QColor *)(this + 0x1c4),"#27282E");
  QColor::QColor((QColor *)(this + 0x1d4),"#D41425");
  local_8c = (QArrayData *)QString::fromLatin1_helper("#D41425",7);
  QColor::setNamedColor((QString *)(this + 0x1e4));
  if (*(int *)local_8c == 0) {
LAB_000264b4:
    QArrayData::deallocate(local_8c,2,4);
  }
  else if (*(int *)local_8c != -1) {
    do {
      iVar3 = *(int *)local_8c;
      bVar1 = (bool)hasExclusiveAccess(local_8c);
    } while (!bVar1);
    *(int *)local_8c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000264b4;
  }
  local_88 = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 500));
  if (*(int *)local_88 == 0) {
LAB_000264f8:
    QArrayData::deallocate(local_88,2,4);
  }
  else if (*(int *)local_88 != -1) {
    do {
      iVar3 = *(int *)local_88;
      bVar1 = (bool)hasExclusiveAccess(local_88);
    } while (!bVar1);
    *(int *)local_88 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000264f8;
  }
  local_84 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x204));
  if (*(int *)local_84 == 0) {
LAB_0002653c:
    QArrayData::deallocate(local_84,2,4);
  }
  else if (*(int *)local_84 != -1) {
    do {
      iVar3 = *(int *)local_84;
      bVar1 = (bool)hasExclusiveAccess(local_84);
    } while (!bVar1);
    *(int *)local_84 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002653c;
  }
  QColor::QColor((QColor *)(this + 0x214),"#27282E");
  local_80 = (QArrayData *)QString::fromLatin1_helper("#D41425",7);
  QColor::setNamedColor((QString *)(this + 0x224));
  if (*(int *)local_80 == 0) {
LAB_00026590:
    QArrayData::deallocate(local_80,2,4);
  }
  else if (*(int *)local_80 != -1) {
    do {
      iVar3 = *(int *)local_80;
      bVar1 = (bool)hasExclusiveAccess(local_80);
    } while (!bVar1);
    *(int *)local_80 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026590;
  }
  QColor::QColor((QColor *)(this + 0x234),"#D41425");
  local_7c = (QArrayData *)QString::fromLatin1_helper("#D41425",7);
  QColor::setNamedColor((QString *)(this + 0x244));
  if (*(int *)local_7c == 0) {
LAB_000265e4:
    QArrayData::deallocate(local_7c,2,4);
  }
  else if (*(int *)local_7c != -1) {
    do {
      iVar3 = *(int *)local_7c;
      bVar1 = (bool)hasExclusiveAccess(local_7c);
    } while (!bVar1);
    *(int *)local_7c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000265e4;
  }
  QColor::QColor((QColor *)(this + 0x254),"#D41425");
  QColor::QColor((QColor *)(this + 0x264),"#D41425");
  QColor::QColor((QColor *)(this + 0x274),"#26050c");
  QColor::QColor((QColor *)(this + 0x284),"#26050c");
  QColor::QColor((QColor *)(this + 0x294),"#58585d");
  local_78 = (QArrayData *)QString::fromLatin1_helper("#D41425",7);
  QColor::setNamedColor((QString *)(this + 0x2a4));
  if (*(int *)local_78 == 0) {
LAB_00026678:
    QArrayData::deallocate(local_78,2,4);
  }
  else if (*(int *)local_78 != -1) {
    do {
      iVar3 = *(int *)local_78;
      bVar1 = (bool)hasExclusiveAccess(local_78);
    } while (!bVar1);
    *(int *)local_78 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026678;
  }
  QColor::QColor((QColor *)(this + 0x2b4),"#45080C");
  QColor::QColor((QColor *)(this + 0x2c4),"#D41425");
  QColor::QColor((QColor *)(this + 0x2d4),"#45080C");
  QColor::QColor((QColor *)(this + 0x2e4),"#45080C");
  QColor::QColor((QColor *)(this + 0x2f4),"#D41425");
  local_74 = (QArrayData *)QString::fromLatin1_helper("#D41425",7);
  QColor::setNamedColor((QString *)(this + 0x304));
  if (*(int *)local_74 == 0) {
LAB_0002670c:
    QArrayData::deallocate(local_74,2,4);
  }
  else if (*(int *)local_74 != -1) {
    do {
      iVar3 = *(int *)local_74;
      bVar1 = (bool)hasExclusiveAccess(local_74);
    } while (!bVar1);
    *(int *)local_74 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002670c;
  }
  QColor::QColor((QColor *)(this + 0x314),"#D41425");
  local_70 = (QArrayData *)QString::fromLatin1_helper("#26050c",7);
  QColor::setNamedColor((QString *)(this + 0x324));
  if (*(int *)local_70 == 0) {
LAB_00026760:
    QArrayData::deallocate(local_70,2,4);
  }
  else if (*(int *)local_70 != -1) {
    do {
      iVar3 = *(int *)local_70;
      bVar1 = (bool)hasExclusiveAccess(local_70);
    } while (!bVar1);
    *(int *)local_70 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026760;
  }
  QColor::QColor((QColor *)(this + 0x334),"#D41425");
  local_6c = (QArrayData *)QString::fromLatin1_helper("#4884ff",7);
  QColor::setNamedColor((QString *)(this + 0x344));
  if (*(int *)local_6c == 0) {
LAB_000267b4:
    QArrayData::deallocate(local_6c,2,4);
  }
  else if (*(int *)local_6c != -1) {
    do {
      iVar3 = *(int *)local_6c;
      bVar1 = (bool)hasExclusiveAccess(local_6c);
    } while (!bVar1);
    *(int *)local_6c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000267b4;
  }
  QColor::QColor((QColor *)(this + 0x354),"#d4941a");
  QColor::QColor((QColor *)(this + 0x364),"#e727b3");
  QColor::QColor((QColor *)(this + 0x374),"#1bc47a");
  local_68 = (QArrayData *)QString::fromLatin1_helper("#f6ff04",7);
  QColor::setNamedColor((QString *)(this + 900));
  if (*(int *)local_68 == 0) {
LAB_00026828:
    QArrayData::deallocate(local_68,2,4);
  }
  else if (*(int *)local_68 != -1) {
    do {
      iVar3 = *(int *)local_68;
      bVar1 = (bool)hasExclusiveAccess(local_68);
    } while (!bVar1);
    *(int *)local_68 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026828;
  }
  QColor::QColor((QColor *)(this + 0x394),"#D41425");
  QColor::QColor((QColor *)(this + 0x3a4),"#D41425");
  QColor::QColor((QColor *)(this + 0x3b4),"#D41425");
  QColor::QColor((QColor *)(this + 0x3c4),"#880419");
  QColor::QColor((QColor *)(this + 0x3d4),"#880419");
  QColor::QColor((QColor *)(this + 0x3e4),"#ff7800");
  local_64 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x3f4));
  if (*(int *)local_64 == 0) {
LAB_000268cc:
    QArrayData::deallocate(local_64,2,4);
  }
  else if (*(int *)local_64 != -1) {
    do {
      iVar3 = *(int *)local_64;
      bVar1 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar1);
    *(int *)local_64 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000268cc;
  }
  QColor::QColor((QColor *)(this + 0x404),"#000000");
  local_60 = (QArrayData *)QString::fromLatin1_helper("#ee6900",7);
  QColor::setNamedColor((QString *)(this + 0x414));
  if (*(int *)local_60 == 0) {
LAB_00026928:
    QArrayData::deallocate(local_60,2,4);
  }
  else if (*(int *)local_60 != -1) {
    do {
      iVar3 = *(int *)local_60;
      bVar1 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar1);
    *(int *)local_60 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026928;
  }
  local_5c = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x424));
  if (*(int *)local_5c == 0) {
LAB_00026970:
    QArrayData::deallocate(local_5c,2,4);
  }
  else if (*(int *)local_5c != -1) {
    do {
      iVar3 = *(int *)local_5c;
      bVar1 = (bool)hasExclusiveAccess(local_5c);
    } while (!bVar1);
    *(int *)local_5c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026970;
  }
  local_58 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x434));
  if (*(int *)local_58 == 0) {
LAB_000269b8:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar3 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000269b8;
  }
  QColor::QColor((QColor *)(this + 0x444),"#00000000");
  QColor::QColor((QColor *)(this + 0x454),"#eeeeff");
  QColor::QColor((QColor *)(this + 0x464),"#D41425");
  local_54 = (QArrayData *)QString::fromLatin1_helper("#D41425",7);
  QColor::setNamedColor((QString *)(this + 0x474));
  if (*(int *)local_54 == 0) {
LAB_00026a3c:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar3 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026a3c;
  }
  QColor::QColor((QColor *)(this + 0x484),"#880419");
  local_50 = (QArrayData *)QString::fromLatin1_helper("#880419",7);
  QColor::setNamedColor((QString *)(this + 0x494));
  if (*(int *)local_50 == 0) {
LAB_00026a98:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar3 = *(int *)local_50;
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *(int *)local_50 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026a98;
  }
  local_4c = (QArrayData *)QString::fromLatin1_helper("#03cf49",7);
  QColor::setNamedColor((QString *)(this + 0x4a4));
  if (*(int *)local_4c == 0) {
LAB_00026ae0:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026ae0;
  }
  local_48 = (QArrayData *)QString::fromLatin1_helper("#03cf49",7);
  QColor::setNamedColor((QString *)(this + 0x4b4));
  if (*(int *)local_48 == 0) {
LAB_00026b28:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026b28;
  }
  QColor::QColor((QColor *)(this + 0x4c4),"#D41425");
  local_40 = (QArrayData *)QString::fromLatin1_helper("#D41425",7);
  QColor::setNamedColor((QString *)(this + 0x4d4));
  if (*(int *)local_40 == 0) {
LAB_00026b84:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00026b84;
  }
  QColor::QColor((QColor *)(this + 0x4e4),"#ff7800");
  QColor::QColor((QColor *)(this + 0x4f4),"#4fb5e2");
  QColor::QColor((QColor *)(this + 0x504),"#404141");
  local_30 = "default";
  local_40 = (QArrayData *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_a0;
  QString::fromUtf8_helper((char *)&local_44,0x4a9c8);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_00026c44;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_00026c44;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_00026c44:
  if (local_a0[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_a0,' ');
  }
  QDebug::~QDebug((QDebug *)&local_a0);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ambiance_RELAX_name @ 00027430 size=4496

/* ambiance_RELAX_name::ambiance_RELAX_name() */

void __thiscall ambiance_RELAX_name::ambiance_RELAX_name(ambiance_RELAX_name *this)

{
  bool bVar1;
  QTextStream *this_00;
  undefined4 uVar2;
  int iVar3;
  QTextStream *local_a0;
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
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(undefined ***)this = &PTR_metaObject_003e65c8;
  uVar2 = QString::fromAscii_helper("ambiance_Zen/common_util/",0x19);
  *(undefined4 *)(this + 8) = uVar2;
  uVar2 = QString::fromAscii_helper("1.1",3);
  *(undefined4 *)(this + 0xc) = uVar2;
  uVar2 = QString::fromAscii_helper("0.8",3);
  *(undefined4 *)(this + 0x10) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot",7);
  *(undefined4 *)(this + 0x14) = uVar2;
  uVar2 = QString::fromAscii_helper("Peugeot Lt",10);
  *(undefined4 *)(this + 0x18) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed",0x11);
  *(undefined4 *)(this + 0x1c) = uVar2;
  uVar2 = QString::fromAscii_helper("PAULETTEcondensed Thin",0x16);
  *(undefined4 *)(this + 0x20) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Zen/",0xd);
  *(undefined4 *)(this + 0x24) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Zen/PICTOS_tactile/",0x1c);
  *(undefined4 *)(this + 0x28) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Zen/PICTOS_disable/",0x1c);
  *(undefined4 *)(this + 0x2c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Zen/PICTOS_click/",0x1a);
  *(undefined4 *)(this + 0x30) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Zen/PICTOS_info/",0x19);
  *(undefined4 *)(this + 0x34) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Zen/POI_tactile/",0x19);
  *(undefined4 *)(this + 0x38) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Zen/POI_click/",0x17);
  *(undefined4 *)(this + 0x3c) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Zen/POI_disable/",0x19);
  *(undefined4 *)(this + 0x40) = uVar2;
  uVar2 = QString::fromAscii_helper("ambiance_Zen/POI_info/",0x16);
  *(undefined4 *)(this + 0x44) = uVar2;
  uVar2 = QString::fromAscii_helper("",0);
  *(undefined4 *)(this + 0x48) = uVar2;
  uVar2 = QString::fromAscii_helper("_click",6);
  *(undefined4 *)(this + 0x4c) = uVar2;
  uVar2 = QString::fromAscii_helper("_disable",8);
  *(undefined4 *)(this + 0x50) = uVar2;
  *(undefined2 *)(this + 0x54) = 0x18;
  *(undefined2 *)(this + 0x80) = 0x18;
  *(undefined2 *)(this + 0x56) = 0x1f;
  *(undefined2 *)(this + 0x86) = 0x1f;
  *(undefined2 *)(this + 0x58) = 8;
  *(undefined2 *)(this + 0x5a) = 2;
  *(undefined2 *)(this + 0x5c) = 0x8c;
  *(undefined2 *)(this + 0x6a) = 0x8c;
  *(undefined2 *)(this + 0x5e) = 0;
  *(undefined2 *)(this + 0x60) = 0;
  *(undefined2 *)(this + 0x66) = 0;
  *(undefined2 *)(this + 0x68) = 0;
  *(undefined2 *)(this + 0x6c) = 0;
  *(undefined2 *)(this + 0x62) = 0xb4;
  *(undefined2 *)(this + 100) = 0x3c;
  *(undefined2 *)(this + 0x6e) = 10;
  *(undefined2 *)(this + 0x70) = 0xc;
  *(undefined2 *)(this + 0x72) = 0xe;
  *(undefined2 *)(this + 0x74) = 0x10;
  *(undefined2 *)(this + 0x76) = 0x12;
  *(undefined2 *)(this + 0x78) = 0x13;
  *(undefined2 *)(this + 0x7a) = 0x14;
  *(undefined2 *)(this + 0x7c) = 0x15;
  *(undefined2 *)(this + 0x7e) = 0x16;
  *(undefined2 *)(this + 0x82) = 0x1a;
  *(undefined2 *)(this + 0x84) = 0x1e;
  *(undefined2 *)(this + 0x88) = 0x21;
  *(undefined2 *)(this + 0x8a) = 0x22;
  *(undefined2 *)(this + 0x8c) = 0x24;
  *(undefined2 *)(this + 0x8e) = 0x26;
  *(undefined2 *)(this + 0x90) = 0x2a;
  *(undefined2 *)(this + 0x92) = 0x30;
  *(undefined2 *)(this + 0x94) = 0x34;
  *(undefined2 *)(this + 0x98) = 0x38;
  *(undefined2 *)(this + 0xb2) = 700;
  *(undefined2 *)(this + 0xd0) = 700;
  *(undefined2 *)(this + 0x96) = 0x36;
  *(undefined2 *)(this + 0x9a) = 0x3a;
  *(undefined2 *)(this + 0x9c) = 1;
  *(undefined2 *)(this + 0x9e) = 1;
  *(undefined2 *)(this + 0xa0) = 1;
  *(undefined2 *)(this + 0xa2) = 1;
  *(undefined2 *)(this + 0xa4) = 0x32;
  *(undefined2 *)(this + 0xc2) = 0x32;
  *(undefined2 *)(this + 0xa6) = 100;
  *(undefined2 *)(this + 0xc4) = 100;
  *(undefined2 *)(this + 0xa8) = 200;
  *(undefined2 *)(this + 0xc6) = 200;
  *(undefined2 *)(this + 0xaa) = 300;
  *(undefined2 *)(this + 200) = 300;
  *(undefined2 *)(this + 0xac) = 400;
  *(undefined2 *)(this + 0xca) = 400;
  *(undefined2 *)(this + 0xae) = 500;
  *(undefined2 *)(this + 0xcc) = 500;
  *(undefined2 *)(this + 0xb0) = 600;
  *(undefined2 *)(this + 0xce) = 600;
  *(undefined2 *)(this + 0xb6) = 900;
  *(undefined2 *)(this + 0xd4) = 900;
  *(undefined2 *)(this + 0xb4) = 800;
  *(undefined2 *)(this + 0xd2) = 800;
  *(undefined2 *)(this + 0xb8) = 1000;
  *(undefined2 *)(this + 0xd6) = 1000;
  *(undefined2 *)(this + 0xba) = 0x44c;
  *(undefined2 *)(this + 0xbc) = 0x4b0;
  *(undefined2 *)(this + 0xbe) = 0x514;
  *(undefined2 *)(this + 0xc0) = 2000;
  *(undefined2 *)(this + 0xd8) = 0x44c;
  *(undefined2 *)(this + 0xda) = 0x4b0;
  *(undefined2 *)(this + 0xdc) = 0x514;
  *(undefined2 *)(this + 0xe2) = 2000;
  *(undefined2 *)(this + 0xde) = 0x578;
  *(undefined2 *)(this + 0xe0) = 0x5dc;
  local_9c = (QArrayData *)QString::fromLatin1_helper("#998784",7);
  QColor::setNamedColor((QString *)(this + 0xe4));
  if (*(int *)local_9c == 0) {
LAB_000277fc:
    QArrayData::deallocate(local_9c,2,4);
  }
  else if (*(int *)local_9c != -1) {
    do {
      iVar3 = *(int *)local_9c;
      bVar1 = (bool)hasExclusiveAccess(local_9c);
    } while (!bVar1);
    *(int *)local_9c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000277fc;
  }
  QColor::QColor((QColor *)(this + 0xf4),"#998784");
  QColor::QColor((QColor *)(this + 0x104),"#000000");
  local_98 = (QArrayData *)QString::fromLatin1_helper("#84726f",7);
  QColor::setNamedColor((QString *)(this + 0x114));
  if (*(int *)local_98 == 0) {
LAB_00027860:
    QArrayData::deallocate(local_98,2,4);
  }
  else if (*(int *)local_98 != -1) {
    do {
      iVar3 = *(int *)local_98;
      bVar1 = (bool)hasExclusiveAccess(local_98);
    } while (!bVar1);
    *(int *)local_98 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027860;
  }
  QColor::QColor((QColor *)(this + 0x124),"#eeeeff");
  local_94 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x134));
  if (*(int *)local_94 == 0) {
LAB_000278b4:
    QArrayData::deallocate(local_94,2,4);
  }
  else if (*(int *)local_94 != -1) {
    do {
      iVar3 = *(int *)local_94;
      bVar1 = (bool)hasExclusiveAccess(local_94);
    } while (!bVar1);
    *(int *)local_94 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000278b4;
  }
  local_90 = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x144));
  if (*(int *)local_90 == 0) {
LAB_000278f8:
    QArrayData::deallocate(local_90,2,4);
  }
  else if (*(int *)local_90 != -1) {
    do {
      iVar3 = *(int *)local_90;
      bVar1 = (bool)hasExclusiveAccess(local_90);
    } while (!bVar1);
    *(int *)local_90 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000278f8;
  }
  local_8c = (QArrayData *)QString::fromLatin1_helper("#00000000",9);
  QColor::setNamedColor((QString *)(this + 0x154));
  if (*(int *)local_8c == 0) {
LAB_0002793c:
    QArrayData::deallocate(local_8c,2,4);
  }
  else if (*(int *)local_8c != -1) {
    do {
      iVar3 = *(int *)local_8c;
      bVar1 = (bool)hasExclusiveAccess(local_8c);
    } while (!bVar1);
    *(int *)local_8c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002793c;
  }
  local_88 = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 0x164));
  if (*(int *)local_88 == 0) {
LAB_00027980:
    QArrayData::deallocate(local_88,2,4);
  }
  else if (*(int *)local_88 != -1) {
    do {
      iVar3 = *(int *)local_88;
      bVar1 = (bool)hasExclusiveAccess(local_88);
    } while (!bVar1);
    *(int *)local_88 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027980;
  }
  QColor::QColor((QColor *)(this + 0x174),"#000000");
  local_84 = (QArrayData *)QString::fromLatin1_helper("#777788",7);
  QColor::setNamedColor((QString *)(this + 0x184));
  if (*(int *)local_84 == 0) {
LAB_000279d4:
    QArrayData::deallocate(local_84,2,4);
  }
  else if (*(int *)local_84 != -1) {
    do {
      iVar3 = *(int *)local_84;
      bVar1 = (bool)hasExclusiveAccess(local_84);
    } while (!bVar1);
    *(int *)local_84 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000279d4;
  }
  QColor::QColor((QColor *)(this + 0x194),"#eeeeff");
  QColor::QColor((QColor *)(this + 0x1a4),"#000000");
  local_80 = (QArrayData *)QString::fromLatin1_helper("#bf9a8b",7);
  QColor::setNamedColor((QString *)(this + 0x1b4));
  if (*(int *)local_80 == 0) {
LAB_00027a38:
    QArrayData::deallocate(local_80,2,4);
  }
  else if (*(int *)local_80 != -1) {
    do {
      iVar3 = *(int *)local_80;
      bVar1 = (bool)hasExclusiveAccess(local_80);
    } while (!bVar1);
    *(int *)local_80 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027a38;
  }
  local_7c = (QArrayData *)QString::fromLatin1_helper("#28282f",7);
  QColor::setNamedColor((QString *)(this + 0x1c4));
  if (*(int *)local_7c == 0) {
LAB_00027a7c:
    QArrayData::deallocate(local_7c,2,4);
  }
  else if (*(int *)local_7c != -1) {
    do {
      iVar3 = *(int *)local_7c;
      bVar1 = (bool)hasExclusiveAccess(local_7c);
    } while (!bVar1);
    *(int *)local_7c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027a7c;
  }
  local_78 = (QArrayData *)QString::fromLatin1_helper("#998784",7);
  QColor::setNamedColor((QString *)(this + 0x1d4));
  if (*(int *)local_78 == 0) {
LAB_00027ac0:
    QArrayData::deallocate(local_78,2,4);
  }
  else if (*(int *)local_78 != -1) {
    do {
      iVar3 = *(int *)local_78;
      bVar1 = (bool)hasExclusiveAccess(local_78);
    } while (!bVar1);
    *(int *)local_78 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027ac0;
  }
  local_74 = (QArrayData *)QString::fromLatin1_helper("#998784",7);
  QColor::setNamedColor((QString *)(this + 0x1e4));
  if (*(int *)local_74 == 0) {
LAB_00027b04:
    QArrayData::deallocate(local_74,2,4);
  }
  else if (*(int *)local_74 != -1) {
    do {
      iVar3 = *(int *)local_74;
      bVar1 = (bool)hasExclusiveAccess(local_74);
    } while (!bVar1);
    *(int *)local_74 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027b04;
  }
  local_70 = (QArrayData *)QString::fromLatin1_helper("#eeeeff",7);
  QColor::setNamedColor((QString *)(this + 500));
  if (*(int *)local_70 == 0) {
LAB_00027b48:
    QArrayData::deallocate(local_70,2,4);
  }
  else if (*(int *)local_70 != -1) {
    do {
      iVar3 = *(int *)local_70;
      bVar1 = (bool)hasExclusiveAccess(local_70);
    } while (!bVar1);
    *(int *)local_70 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027b48;
  }
  local_6c = (QArrayData *)QString::fromLatin1_helper("#000000",7);
  QColor::setNamedColor((QString *)(this + 0x204));
  if (*(int *)local_6c == 0) {
LAB_00027b8c:
    QArrayData::deallocate(local_6c,2,4);
  }
  else if (*(int *)local_6c != -1) {
    do {
      iVar3 = *(int *)local_6c;
      bVar1 = (bool)hasExclusiveAccess(local_6c);
    } while (!bVar1);
    *(int *)local_6c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027b8c;
  }
  local_68 = (QArrayData *)QString::fromLatin1_helper("#28282f",7);
  QColor::setNamedColor((QString *)(this + 0x214));
  if (*(int *)local_68 == 0) {
LAB_00027bd0:
    QArrayData::deallocate(local_68,2,4);
  }
  else if (*(int *)local_68 != -1) {
    do {
      iVar3 = *(int *)local_68;
      bVar1 = (bool)hasExclusiveAccess(local_68);
    } while (!bVar1);
    *(int *)local_68 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027bd0;
  }
  local_64 = (QArrayData *)QString::fromLatin1_helper("#998784",7);
  QColor::setNamedColor((QString *)(this + 0x224));
  if (*(int *)local_64 == 0) {
LAB_00027c14:
    QArrayData::deallocate(local_64,2,4);
  }
  else if (*(int *)local_64 != -1) {
    do {
      iVar3 = *(int *)local_64;
      bVar1 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar1);
    *(int *)local_64 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027c14;
  }
  QColor::QColor((QColor *)(this + 0x234),"#998784");
  QColor::QColor((QColor *)(this + 0x244),"#998784");
  QColor::QColor((QColor *)(this + 0x254),"#998784");
  QColor::QColor((QColor *)(this + 0x264),"#998784");
  local_60 = (QArrayData *)QString::fromLatin1_helper("#211d1d",7);
  QColor::setNamedColor((QString *)(this + 0x274));
  if (*(int *)local_60 == 0) {
LAB_00027c98:
    QArrayData::deallocate(local_60,2,4);
  }
  else if (*(int *)local_60 != -1) {
    do {
      iVar3 = *(int *)local_60;
      bVar1 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar1);
    *(int *)local_60 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027c98;
  }
  QColor::QColor((QColor *)(this + 0x284),"#211d1d");
  QColor::QColor((QColor *)(this + 0x294),"#777788");
  QColor::QColor((QColor *)(this + 0x2a4),"#bf9a8b");
  QColor::QColor((QColor *)(this + 0x2b4),"#292930");
  local_5c = (QArrayData *)QString::fromLatin1_helper("#998784",7);
  QColor::setNamedColor((QString *)(this + 0x2c4));
  if (*(int *)local_5c == 0) {
LAB_00027d1c:
    QArrayData::deallocate(local_5c,2,4);
  }
  else if (*(int *)local_5c != -1) {
    do {
      iVar3 = *(int *)local_5c;
      bVar1 = (bool)hasExclusiveAccess(local_5c);
    } while (!bVar1);
    *(int *)local_5c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027d1c;
  }
  QColor::QColor((QColor *)(this + 0x2d4),"#292930");
  QColor::QColor((QColor *)(this + 0x2e4),"#292930");
  QColor::QColor((QColor *)(this + 0x2f4),"#998784");
  local_58 = (QArrayData *)QString::fromLatin1_helper("#998784",7);
  QColor::setNamedColor((QString *)(this + 0x304));
  if (*(int *)local_58 == 0) {
LAB_00027d90:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar3 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027d90;
  }
  local_54 = (QArrayData *)QString::fromLatin1_helper("#998784",7);
  QColor::setNamedColor((QString *)(this + 0x314));
  if (*(int *)local_54 == 0) {
LAB_00027dd4:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar3 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027dd4;
  }
  local_50 = (QArrayData *)QString::fromLatin1_helper("#211d1d",7);
  QColor::setNamedColor((QString *)(this + 0x324));
  if (*(int *)local_50 == 0) {
LAB_00027e18:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar3 = *(int *)local_50;
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *(int *)local_50 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027e18;
  }
  local_4c = (QArrayData *)QString::fromLatin1_helper("#777788",7);
  QColor::setNamedColor((QString *)(this + 0x334));
  if (*(int *)local_4c == 0) {
LAB_00027e5c:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027e5c;
  }
  local_48 = (QArrayData *)QString::fromLatin1_helper("#4884ff",7);
  QColor::setNamedColor((QString *)(this + 0x344));
  if (*(int *)local_48 == 0) {
LAB_00027ea0:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00027ea0;
  }
  QColor::QColor((QColor *)(this + 0x354),"#d4941a");
  QColor::QColor((QColor *)(this + 0x364),"#e727b3");
  QColor::QColor((QColor *)(this + 0x374),"#1bc47a");
  QColor::QColor((QColor *)(this + 900),"#f6ff04");
  QColor::QColor((QColor *)(this + 0x394),"#998784");
  QColor::QColor((QColor *)(this + 0x3a4),"#998784");
  QColor::QColor((QColor *)(this + 0x3b4),"#998784");
  QColor::QColor((QColor *)(this + 0x3c4),"#84726f");
  QColor::QColor((QColor *)(this + 0x3d4),"#84726f");
  QColor::QColor((QColor *)(this + 0x3e4),"#ee6900");
  QColor::QColor((QColor *)(this + 0x3f4),"#000000");
  QColor::QColor((QColor *)(this + 0x404),"#000000");
  QColor::QColor((QColor *)(this + 0x414),"#ee6900");
  QColor::QColor((QColor *)(this + 0x424),"#eeeeff");
  QColor::QColor((QColor *)(this + 0x434),"#000000");
  QColor::QColor((QColor *)(this + 0x444),"#00000000");
  QColor::QColor((QColor *)(this + 0x454),"#eeeeff");
  QColor::QColor((QColor *)(this + 0x464),"#998784");
  QColor::QColor((QColor *)(this + 0x474),"#998784");
  QColor::QColor((QColor *)(this + 0x484),"#84726f");
  QColor::QColor((QColor *)(this + 0x494),"#84726f");
  QColor::QColor((QColor *)(this + 0x4a4),"#03cf49");
  local_40 = (QArrayData *)QString::fromLatin1_helper("#03cf49",7);
  QColor::setNamedColor((QString *)(this + 0x4b4));
  if (*(int *)local_40 == 0) {
LAB_00028074:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00028074;
  }
  QColor::QColor((QColor *)(this + 0x4c4),"#d41945");
  QColor::QColor((QColor *)(this + 0x4d4),"#d41945");
  QColor::QColor((QColor *)(this + 0x4e4),"#ee6900");
  QColor::QColor((QColor *)(this + 0x4f4),"#4fb5e2");
  QColor::QColor((QColor *)(this + 0x504),"#404141");
  local_3c = 0;
  local_30 = "default";
  local_38 = 0;
  local_40 = (QArrayData *)0x2;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_a0;
  QString::fromUtf8_helper((char *)&local_44,0x4a9f4);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_0002815c;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0002815c;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_0002815c:
  if (local_a0[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_a0,' ');
  }
  QDebug::~QDebug((QDebug *)&local_a0);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== getCarline @ 00028948 size=16208

void getCarline(uint param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  QArrayData *pQVar3;
  undefined4 uVar4;
  QDebug *this;
  undefined4 *puVar5;
  QObject *this_00;
  int iVar6;
  QTextStream *local_4c;
  QDebug local_48 [4];
  QDebug aQStack_44 [4];
  QArrayData *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  switch(param_1) {
  case 0:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6748;
    uVar4 = QString::fromAscii_helper("carline_1/",10);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x21e;
    *(undefined2 *)(this_00 + 0xe) = 0x145;
    *(undefined2 *)(this_00 + 0x10) = 0xff65;
    *(undefined2 *)(this_00 + 0x12) = 0xffde;
    *(undefined2 *)(this_00 + 0x14) = 0x2a2;
    *(undefined2 *)(this_00 + 0x16) = 0x99;
    *(undefined2 *)(this_00 + 0x18) = 0xff86;
    *(undefined2 *)(this_00 + 0x1c) = 0x54;
    *(undefined2 *)(this_00 + 0x1e) = 0xa8;
    *(undefined2 *)(this_00 + 0x20) = 0x87;
    *(undefined2 *)(this_00 + 0x22) = 0x3d;
    *(undefined2 *)(this_00 + 0x24) = 0xd6;
    *(undefined2 *)(this_00 + 0x26) = 0xc;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2e) = 0x24;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x168;
    *(undefined2 *)(this_00 + 0x34) = 0xb4;
    *(undefined2 *)(this_00 + 0x36) = 0xa0;
    *(undefined2 *)(this_00 + 0x38) = 0x14;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c2;
    *(undefined2 *)(this_00 + 0x3e) = 0x104;
    *(undefined2 *)(this_00 + 0x44) = 200;
    *(undefined2 *)(this_00 + 0x46) = 0x15e;
    *(undefined2 *)(this_00 + 0x48) = 0x82;
    *(undefined2 *)(this_00 + 0x4a) = 0x128;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdb4;
    *(undefined2 *)(this_00 + 0x1a) = 0xffec;
    *(undefined2 *)(this_00 + 0x2a) = 0x58;
    *(undefined2 *)(this_00 + 0x3c) = 0xa5;
    *(undefined2 *)(this_00 + 0x40) = 0xe6;
    *(undefined2 *)(this_00 + 0x42) = 0xe6;
    *(undefined2 *)(this_00 + 0x4c) = 0xa0;
    *(undefined2 *)(this_00 + 0x58) = 0xe6;
    *(undefined2 *)(this_00 + 0x5e) = 200;
    *(undefined2 *)(this_00 + 0x60) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0x5a;
    *(undefined2 *)(this_00 + 0x50) = 0xc2;
    *(undefined2 *)(this_00 + 0x52) = 0x1a8;
    *(undefined2 *)(this_00 + 0x5a) = 0x1a8;
    *(undefined2 *)(this_00 + 0x62) = 0x1a8;
    *(undefined2 *)(this_00 + 0x54) = 0xb8;
    *(undefined2 *)(this_00 + 0x5c) = 0xb8;
    *(undefined2 *)(this_00 + 100) = 0xb8;
    *(undefined2 *)(this_00 + 0x56) = 0x118;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"K0_VP_L1::K0_VP_L1()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 1:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e67a8;
    uVar4 = QString::fromAscii_helper("carline_2/",10);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x21e;
    *(undefined2 *)(this_00 + 0xe) = 0x145;
    *(undefined2 *)(this_00 + 0x10) = 0xff65;
    *(undefined2 *)(this_00 + 0x12) = 0xffde;
    *(undefined2 *)(this_00 + 0x14) = 0x2a2;
    *(undefined2 *)(this_00 + 0x16) = 0x99;
    *(undefined2 *)(this_00 + 0x18) = 0xff86;
    *(undefined2 *)(this_00 + 0x1c) = 0x54;
    *(undefined2 *)(this_00 + 0x1e) = 0xa8;
    *(undefined2 *)(this_00 + 0x20) = 0x87;
    *(undefined2 *)(this_00 + 0x22) = 0x3d;
    *(undefined2 *)(this_00 + 0x24) = 0xd6;
    *(undefined2 *)(this_00 + 0x26) = 0xc;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2e) = 0x28;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x168;
    *(undefined2 *)(this_00 + 0x34) = 0xb4;
    *(undefined2 *)(this_00 + 0x36) = 0xa0;
    *(undefined2 *)(this_00 + 0x38) = 0x14;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c2;
    *(undefined2 *)(this_00 + 0x3e) = 0x104;
    *(undefined2 *)(this_00 + 0x44) = 200;
    *(undefined2 *)(this_00 + 0x46) = 0x15e;
    *(undefined2 *)(this_00 + 0x48) = 0x82;
    *(undefined2 *)(this_00 + 0x4a) = 0x128;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdb4;
    *(undefined2 *)(this_00 + 0x1a) = 0xffec;
    *(undefined2 *)(this_00 + 0x2a) = 0x58;
    *(undefined2 *)(this_00 + 0x3c) = 0xa5;
    *(undefined2 *)(this_00 + 0x40) = 0xe6;
    *(undefined2 *)(this_00 + 0x42) = 0xe6;
    *(undefined2 *)(this_00 + 0x4c) = 0xa0;
    *(undefined2 *)(this_00 + 0x58) = 0xe6;
    *(undefined2 *)(this_00 + 0x5e) = 200;
    *(undefined2 *)(this_00 + 0x60) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0x5a;
    *(undefined2 *)(this_00 + 0x50) = 0xc2;
    *(undefined2 *)(this_00 + 0x52) = 0x1a8;
    *(undefined2 *)(this_00 + 0x5a) = 0x1a8;
    *(undefined2 *)(this_00 + 0x62) = 0x1a8;
    *(undefined2 *)(this_00 + 0x54) = 0xb8;
    *(undefined2 *)(this_00 + 0x5c) = 0xb8;
    *(undefined2 *)(this_00 + 100) = 0xb8;
    *(undefined2 *)(this_00 + 0x56) = 0x118;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"K0_VP_L2::K0_VP_L2()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 2:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6808;
    uVar4 = QString::fromAscii_helper("carline_3/",10);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x21e;
    *(undefined2 *)(this_00 + 0xe) = 0x145;
    *(undefined2 *)(this_00 + 0x10) = 0xff65;
    *(undefined2 *)(this_00 + 0x12) = 0xffde;
    *(undefined2 *)(this_00 + 0x14) = 0x2a2;
    *(undefined2 *)(this_00 + 0x16) = 0x99;
    *(undefined2 *)(this_00 + 0x18) = 0xff86;
    *(undefined2 *)(this_00 + 0x1c) = 0x54;
    *(undefined2 *)(this_00 + 0x1e) = 0xa8;
    *(undefined2 *)(this_00 + 0x20) = 0x87;
    *(undefined2 *)(this_00 + 0x22) = 0x3d;
    *(undefined2 *)(this_00 + 0x24) = 0xd6;
    *(undefined2 *)(this_00 + 0x26) = 0xc;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2e) = 0x37;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x168;
    *(undefined2 *)(this_00 + 0x34) = 0xb4;
    *(undefined2 *)(this_00 + 0x36) = 0xa0;
    *(undefined2 *)(this_00 + 0x38) = 0x14;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c2;
    *(undefined2 *)(this_00 + 0x3e) = 0x104;
    *(undefined2 *)(this_00 + 0x44) = 200;
    *(undefined2 *)(this_00 + 0x46) = 0x15e;
    *(undefined2 *)(this_00 + 0x48) = 0x82;
    *(undefined2 *)(this_00 + 0x4a) = 0x128;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdb4;
    *(undefined2 *)(this_00 + 0x1a) = 0xffec;
    *(undefined2 *)(this_00 + 0x2a) = 0x58;
    *(undefined2 *)(this_00 + 0x3c) = 0xa5;
    *(undefined2 *)(this_00 + 0x40) = 0xe6;
    *(undefined2 *)(this_00 + 0x42) = 0xe6;
    *(undefined2 *)(this_00 + 0x4c) = 0xa0;
    *(undefined2 *)(this_00 + 0x58) = 0xe6;
    *(undefined2 *)(this_00 + 0x5e) = 200;
    *(undefined2 *)(this_00 + 0x60) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0x5a;
    *(undefined2 *)(this_00 + 0x50) = 0xc2;
    *(undefined2 *)(this_00 + 0x52) = 0x1a8;
    *(undefined2 *)(this_00 + 0x5a) = 0x1a8;
    *(undefined2 *)(this_00 + 0x62) = 0x1a8;
    *(undefined2 *)(this_00 + 0x54) = 0xb8;
    *(undefined2 *)(this_00 + 0x5c) = 0xb8;
    *(undefined2 *)(this_00 + 100) = 0xb8;
    *(undefined2 *)(this_00 + 0x56) = 0x118;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"K0_VP_L3::K0_VP_L3()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 3:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6868;
    uVar4 = QString::fromAscii_helper("carline_4/",10);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x21e;
    *(undefined2 *)(this_00 + 0xe) = 0x145;
    *(undefined2 *)(this_00 + 0x10) = 0xff65;
    *(undefined2 *)(this_00 + 0x12) = 0xffde;
    *(undefined2 *)(this_00 + 0x14) = 0x2a2;
    *(undefined2 *)(this_00 + 0x16) = 0x99;
    *(undefined2 *)(this_00 + 0x18) = 0xff86;
    *(undefined2 *)(this_00 + 0x1c) = 0x54;
    *(undefined2 *)(this_00 + 0x1e) = 0xa8;
    *(undefined2 *)(this_00 + 0x20) = 0x87;
    *(undefined2 *)(this_00 + 0x22) = 0x3d;
    *(undefined2 *)(this_00 + 0x24) = 0xd6;
    *(undefined2 *)(this_00 + 0x26) = 0xc;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2e) = 0x24;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x168;
    *(undefined2 *)(this_00 + 0x36) = 0xa0;
    *(undefined2 *)(this_00 + 0x34) = 0xb4;
    *(undefined2 *)(this_00 + 0x38) = 0x14;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c2;
    *(undefined2 *)(this_00 + 0x3e) = 0x104;
    *(undefined2 *)(this_00 + 0x40) = 0xe6;
    *(undefined2 *)(this_00 + 0x42) = 0xe6;
    *(undefined2 *)(this_00 + 0x44) = 200;
    *(undefined2 *)(this_00 + 0x46) = 0x15e;
    *(undefined2 *)(this_00 + 0x48) = 0x82;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdb4;
    *(undefined2 *)(this_00 + 0x1a) = 0xffec;
    *(undefined2 *)(this_00 + 0x2a) = 0x58;
    *(undefined2 *)(this_00 + 0x3c) = 0xa5;
    *(undefined2 *)(this_00 + 0x4a) = 0x128;
    *(undefined2 *)(this_00 + 0x4c) = 0xa0;
    *(undefined2 *)(this_00 + 0x58) = 0xe6;
    *(undefined2 *)(this_00 + 0x5e) = 200;
    *(undefined2 *)(this_00 + 0x60) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0x5a;
    *(undefined2 *)(this_00 + 0x50) = 0xc2;
    *(undefined2 *)(this_00 + 0x52) = 0x1a8;
    *(undefined2 *)(this_00 + 0x5a) = 0x1a8;
    *(undefined2 *)(this_00 + 0x62) = 0x1a8;
    *(undefined2 *)(this_00 + 0x54) = 0xb8;
    *(undefined2 *)(this_00 + 0x5c) = 0xb8;
    *(undefined2 *)(this_00 + 100) = 0xb8;
    *(undefined2 *)(this_00 + 0x56) = 0x118;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"K0_VU_L1::K0_VU_L1()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 4:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e68c8;
    uVar4 = QString::fromAscii_helper("carline_5/",10);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x21e;
    *(undefined2 *)(this_00 + 0xe) = 0x145;
    *(undefined2 *)(this_00 + 0x10) = 0xff65;
    *(undefined2 *)(this_00 + 0x12) = 0xffde;
    *(undefined2 *)(this_00 + 0x14) = 0x2a2;
    *(undefined2 *)(this_00 + 0x16) = 0x99;
    *(undefined2 *)(this_00 + 0x18) = 0xff86;
    *(undefined2 *)(this_00 + 0x1c) = 0x54;
    *(undefined2 *)(this_00 + 0x1e) = 0xa8;
    *(undefined2 *)(this_00 + 0x20) = 0x87;
    *(undefined2 *)(this_00 + 0x22) = 0x3d;
    *(undefined2 *)(this_00 + 0x24) = 0xd6;
    *(undefined2 *)(this_00 + 0x26) = 0xc;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2e) = 0x28;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x168;
    *(undefined2 *)(this_00 + 0x36) = 0xa0;
    *(undefined2 *)(this_00 + 0x34) = 0xb4;
    *(undefined2 *)(this_00 + 0x38) = 0x14;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c2;
    *(undefined2 *)(this_00 + 0x40) = 0xe6;
    *(undefined2 *)(this_00 + 0x3e) = 0x104;
    *(undefined2 *)(this_00 + 0x42) = 0xe6;
    *(undefined2 *)(this_00 + 0x44) = 200;
    *(undefined2 *)(this_00 + 0x46) = 0x15e;
    *(undefined2 *)(this_00 + 0x48) = 0x82;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdb4;
    *(undefined2 *)(this_00 + 0x4a) = 0x128;
    *(undefined2 *)(this_00 + 0x1a) = 0xffec;
    *(undefined2 *)(this_00 + 0x2a) = 0x58;
    *(undefined2 *)(this_00 + 0x3c) = 0xa5;
    *(undefined2 *)(this_00 + 0x4c) = 0xa0;
    *(undefined2 *)(this_00 + 0x58) = 0xe6;
    *(undefined2 *)(this_00 + 0x5e) = 200;
    *(undefined2 *)(this_00 + 0x60) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0x5a;
    *(undefined2 *)(this_00 + 0x50) = 0xc2;
    *(undefined2 *)(this_00 + 0x52) = 0x1a8;
    *(undefined2 *)(this_00 + 0x5a) = 0x1a8;
    *(undefined2 *)(this_00 + 0x62) = 0x1a8;
    *(undefined2 *)(this_00 + 0x54) = 0xb8;
    *(undefined2 *)(this_00 + 0x5c) = 0xb8;
    *(undefined2 *)(this_00 + 100) = 0xb8;
    *(undefined2 *)(this_00 + 0x56) = 0x118;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar3 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4b6ec);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_0002ae84:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar6 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0002ae84;
    }
    if (*(QTextStream *)(local_40 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  case 5:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6928;
    uVar4 = QString::fromAscii_helper("carline_6/",10);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x21e;
    *(undefined2 *)(this_00 + 0xe) = 0x145;
    *(undefined2 *)(this_00 + 0x10) = 0xff65;
    *(undefined2 *)(this_00 + 0x12) = 0xffde;
    *(undefined2 *)(this_00 + 0x14) = 0x2a2;
    *(undefined2 *)(this_00 + 0x16) = 0x99;
    *(undefined2 *)(this_00 + 0x18) = 0xff86;
    *(undefined2 *)(this_00 + 0x1c) = 0x54;
    *(undefined2 *)(this_00 + 0x1e) = 0xa8;
    *(undefined2 *)(this_00 + 0x20) = 0x87;
    *(undefined2 *)(this_00 + 0x22) = 0x3d;
    *(undefined2 *)(this_00 + 0x24) = 0xd6;
    *(undefined2 *)(this_00 + 0x26) = 0xc;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2e) = 0x37;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x168;
    *(undefined2 *)(this_00 + 0x34) = 0xb4;
    *(undefined2 *)(this_00 + 0x36) = 0xa0;
    *(undefined2 *)(this_00 + 0x38) = 0x14;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c2;
    *(undefined2 *)(this_00 + 0x3e) = 0x104;
    *(undefined2 *)(this_00 + 0x40) = 0xe6;
    *(undefined2 *)(this_00 + 0x42) = 0xe6;
    *(undefined2 *)(this_00 + 0x44) = 200;
    *(undefined2 *)(this_00 + 0x46) = 0x15e;
    *(undefined2 *)(this_00 + 0x48) = 0x82;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdb4;
    *(undefined2 *)(this_00 + 0x4a) = 0x128;
    *(undefined2 *)(this_00 + 0x1a) = 0xffec;
    *(undefined2 *)(this_00 + 0x2a) = 0x58;
    *(undefined2 *)(this_00 + 0x3c) = 0xa5;
    *(undefined2 *)(this_00 + 0x4c) = 0xa0;
    *(undefined2 *)(this_00 + 0x58) = 0xe6;
    *(undefined2 *)(this_00 + 0x5e) = 200;
    *(undefined2 *)(this_00 + 0x60) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0x5a;
    *(undefined2 *)(this_00 + 0x50) = 0xc2;
    *(undefined2 *)(this_00 + 0x52) = 0x1a8;
    *(undefined2 *)(this_00 + 0x5a) = 0x1a8;
    *(undefined2 *)(this_00 + 0x62) = 0x1a8;
    *(undefined2 *)(this_00 + 0x54) = 0xb8;
    *(undefined2 *)(this_00 + 0x5c) = 0xb8;
    *(undefined2 *)(this_00 + 100) = 0xb8;
    *(undefined2 *)(this_00 + 0x56) = 0x118;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar3 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4b704);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_0002ac68:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar6 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0002ac68;
    }
    if (*(QTextStream *)(local_40 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  case 6:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6ce8;
    uVar4 = QString::fromAscii_helper("carline_7/",10);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x22d;
    *(undefined2 *)(this_00 + 0xe) = 0x136;
    *(undefined2 *)(this_00 + 0x10) = 0xff5b;
    *(undefined2 *)(this_00 + 0x12) = 0xffd2;
    *(undefined2 *)(this_00 + 0x14) = 0x2aa;
    *(undefined2 *)(this_00 + 0x16) = 0xac;
    *(undefined2 *)(this_00 + 0x18) = 0xff7b;
    *(undefined2 *)(this_00 + 0x1a) = 0xffd7;
    *(undefined2 *)(this_00 + 0x1e) = 0x9e;
    *(undefined2 *)(this_00 + 0x20) = 0x82;
    *(undefined2 *)(this_00 + 0x22) = 0x37;
    *(undefined2 *)(this_00 + 0x24) = 0xc4;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdfd;
    *(undefined2 *)(this_00 + 0x26) = 0x14;
    *(undefined2 *)(this_00 + 0x2a) = 0x4f;
    *(undefined2 *)(this_00 + 0x1c) = 0x4e;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x2e) = 0x1e;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"P84::P84()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 7:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6e68;
    uVar4 = QString::fromAscii_helper("carline_8/",10);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x22d;
    *(undefined2 *)(this_00 + 0xe) = 0x136;
    *(undefined2 *)(this_00 + 0x10) = 0xff5b;
    *(undefined2 *)(this_00 + 0x12) = 0xffd2;
    *(undefined2 *)(this_00 + 0x14) = 0x2aa;
    *(undefined2 *)(this_00 + 0x16) = 0xac;
    *(undefined2 *)(this_00 + 0x18) = 0xff7b;
    *(undefined2 *)(this_00 + 0x1a) = 0xffd7;
    *(undefined2 *)(this_00 + 0x1c) = 0x4e;
    *(undefined2 *)(this_00 + 0x1e) = 0x9e;
    *(undefined2 *)(this_00 + 0x20) = 0x82;
    *(undefined2 *)(this_00 + 0x22) = 0x37;
    *(undefined2 *)(this_00 + 0x24) = 0xc4;
    *(undefined2 *)(this_00 + 0x2a) = 0x4f;
    *(undefined2 *)(this_00 + 0x26) = 0x14;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdc7;
    *(undefined2 *)(this_00 + 0x2e) = 0x29;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    local_28 = "default";
    local_34 = 0;
    local_38 = 2;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"P87::P87()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 8:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6b08;
    uVar4 = QString::fromAscii_helper("carline_9/",10);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 500;
    *(undefined2 *)(this_00 + 0xe) = 0x13e;
    *(undefined2 *)(this_00 + 0x10) = 0xff55;
    *(undefined2 *)(this_00 + 0x12) = 0xffd8;
    *(undefined2 *)(this_00 + 0x14) = 700;
    *(undefined2 *)(this_00 + 0x16) = 0xa3;
    *(undefined2 *)(this_00 + 0x18) = 0xff87;
    *(undefined2 *)(this_00 + 0x1c) = 0x3c;
    *(undefined2 *)(this_00 + 0x1e) = 0x7d;
    *(undefined2 *)(this_00 + 0x20) = 0x7c;
    *(undefined2 *)(this_00 + 0x22) = 0x37;
    *(undefined2 *)(this_00 + 0x24) = 0xe1;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdda;
    *(undefined2 *)(this_00 + 0x26) = 1;
    *(undefined2 *)(this_00 + 0x2e) = 0x29;
    *(undefined2 *)(this_00 + 0x1a) = 0xffcd;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x2a) = 0x3f;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"M3::M3()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 9:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6508;
    uVar4 = QString::fromAscii_helper("carline_10/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x1fe;
    *(undefined2 *)(this_00 + 0xe) = 0x131;
    *(undefined2 *)(this_00 + 0x10) = 0xff4c;
    *(undefined2 *)(this_00 + 0x12) = 0xffe9;
    *(undefined2 *)(this_00 + 0x14) = 0x2ad;
    *(undefined2 *)(this_00 + 0x16) = 0x9b;
    *(undefined2 *)(this_00 + 0x18) = 0xff84;
    *(undefined2 *)(this_00 + 0x1c) = 0x44;
    *(undefined2 *)(this_00 + 0x1e) = 0x86;
    *(undefined2 *)(this_00 + 0x20) = 0x8d;
    *(undefined2 *)(this_00 + 0x22) = 0x35;
    *(undefined2 *)(this_00 + 0x28) = 0xbf;
    *(undefined2 *)(this_00 + 0x24) = 0xf5;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdf0;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x2e) = 0x24;
    *(undefined2 *)(this_00 + 0x1a) = 0xffe8;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x2a) = 0x4b;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"A94::A94()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 10:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e64a8;
    uVar4 = QString::fromAscii_helper("carline_11/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x1fe;
    *(undefined2 *)(this_00 + 0xe) = 0x136;
    *(undefined2 *)(this_00 + 0x10) = 0xff4d;
    *(undefined2 *)(this_00 + 0x12) = 0xffe1;
    *(undefined2 *)(this_00 + 0x14) = 0x2b2;
    *(undefined2 *)(this_00 + 0x16) = 0xaf;
    *(undefined2 *)(this_00 + 0x18) = 0xff7f;
    *(undefined2 *)(this_00 + 0x1a) = 0xffd7;
    *(undefined2 *)(this_00 + 0x1c) = 0x5a;
    *(undefined2 *)(this_00 + 0x1e) = 0x7d;
    *(undefined2 *)(this_00 + 0x20) = 0x78;
    *(undefined2 *)(this_00 + 0x22) = 0x41;
    *(undefined2 *)(this_00 + 0x2a) = 0x54;
    *(undefined2 *)(this_00 + 0x2c) = 0xfe6b;
    *(undefined2 *)(this_00 + 0x24) = 0xfa;
    *(undefined2 *)(this_00 + 0x26) = 0xfffb;
    *(undefined2 *)(this_00 + 0x28) = 0xbe;
    *(undefined2 *)(this_00 + 0x2e) = 0x2e;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    local_28 = "default";
    local_34 = 0;
    local_38 = 2;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"A91::A91()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0xb:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6628;
    uVar4 = QString::fromAscii_helper("carline_15/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x1fc;
    *(undefined2 *)(this_00 + 0xe) = 0x13e;
    *(undefined2 *)(this_00 + 0x10) = 0xff4c;
    *(undefined2 *)(this_00 + 0x12) = 0xffda;
    *(undefined2 *)(this_00 + 0x14) = 0x2b2;
    *(undefined2 *)(this_00 + 0x16) = 0xac;
    *(undefined2 *)(this_00 + 0x18) = 0xff79;
    *(undefined2 *)(this_00 + 0x1c) = 0x37;
    *(undefined2 *)(this_00 + 0x1e) = 0x7d;
    *(undefined2 *)(this_00 + 0x20) = 0x78;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x2e) = 0x1b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x2c) = 0xfe1c;
    *(undefined2 *)(this_00 + 0x22) = 0x3e;
    *(undefined2 *)(this_00 + 0x1a) = 0xffdb;
    *(undefined2 *)(this_00 + 0x24) = 0xcd;
    *(undefined2 *)(this_00 + 0x2a) = 0x48;
    *(undefined2 *)(this_00 + 0x28) = 0xd2;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"dummy12::dummy12()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0xc:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6688;
    uVar4 = QString::fromAscii_helper("carline_15/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x1fc;
    *(undefined2 *)(this_00 + 0xe) = 0x13e;
    *(undefined2 *)(this_00 + 0x10) = 0xff4c;
    *(undefined2 *)(this_00 + 0x12) = 0xffda;
    *(undefined2 *)(this_00 + 0x14) = 0x2b2;
    *(undefined2 *)(this_00 + 0x16) = 0xac;
    *(undefined2 *)(this_00 + 0x18) = 0xff79;
    *(undefined2 *)(this_00 + 0x1c) = 0x37;
    *(undefined2 *)(this_00 + 0x1e) = 0x7d;
    *(undefined2 *)(this_00 + 0x20) = 0x78;
    *(undefined2 *)(this_00 + 0x22) = 0x3e;
    *(undefined2 *)(this_00 + 0x24) = 0xcd;
    *(undefined2 *)(this_00 + 0x2e) = 0x1b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x2c) = 0xfe1c;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x1a) = 0xffdb;
    *(undefined2 *)(this_00 + 0x28) = 0xd2;
    *(undefined2 *)(this_00 + 0x2a) = 0x48;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar3 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4b76c);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_00029ea8:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar6 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00029ea8;
    }
    if (*(QTextStream *)(local_40 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  case 0xd:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e66e8;
    uVar4 = QString::fromAscii_helper("carline_15/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x1fc;
    *(undefined2 *)(this_00 + 0xe) = 0x13e;
    *(undefined2 *)(this_00 + 0x10) = 0xff4c;
    *(undefined2 *)(this_00 + 0x12) = 0xffda;
    *(undefined2 *)(this_00 + 0x14) = 0x2b2;
    *(undefined2 *)(this_00 + 0x16) = 0xac;
    *(undefined2 *)(this_00 + 0x18) = 0xff79;
    *(undefined2 *)(this_00 + 0x1c) = 0x37;
    *(undefined2 *)(this_00 + 0x1e) = 0x7d;
    *(undefined2 *)(this_00 + 0x20) = 0x78;
    *(undefined2 *)(this_00 + 0x22) = 0x3e;
    *(undefined2 *)(this_00 + 0x24) = 0xcd;
    *(undefined2 *)(this_00 + 0x2e) = 0x1b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x2c) = 0xfe1c;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x1a) = 0xffdb;
    *(undefined2 *)(this_00 + 0x28) = 0xd2;
    *(undefined2 *)(this_00 + 0x2a) = 0x48;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"dummy14::dummy14()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0xe:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e7588;
    uVar4 = QString::fromAscii_helper("carline_15/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x1fc;
    *(undefined2 *)(this_00 + 0xe) = 0x13e;
    *(undefined2 *)(this_00 + 0x10) = 0xff4c;
    *(undefined2 *)(this_00 + 0x12) = 0xffda;
    *(undefined2 *)(this_00 + 0x14) = 0x2b2;
    *(undefined2 *)(this_00 + 0x16) = 0xac;
    *(undefined2 *)(this_00 + 0x18) = 0xff79;
    *(undefined2 *)(this_00 + 0x1c) = 0x37;
    *(undefined2 *)(this_00 + 0x1e) = 0x7d;
    *(undefined2 *)(this_00 + 0x20) = 0x78;
    *(undefined2 *)(this_00 + 0x22) = 0x3e;
    *(undefined2 *)(this_00 + 0x24) = 0xcd;
    *(undefined2 *)(this_00 + 0x2e) = 0x1b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x2c) = 0xfe1c;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x1a) = 0xffdb;
    *(undefined2 *)(this_00 + 0x28) = 0xd2;
    *(undefined2 *)(this_00 + 0x2a) = 0x48;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"T91_MV_Prolongation::T91_MV_Prolongation()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0xf:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e75e8;
    uVar4 = QString::fromAscii_helper("carline_16/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x1fc;
    *(undefined2 *)(this_00 + 0xe) = 0x140;
    *(undefined2 *)(this_00 + 0x10) = 0xff4f;
    *(undefined2 *)(this_00 + 0x12) = 0xffda;
    *(undefined2 *)(this_00 + 0x14) = 0x2b2;
    *(undefined2 *)(this_00 + 0x16) = 0xac;
    *(undefined2 *)(this_00 + 0x18) = 0xff80;
    *(undefined2 *)(this_00 + 0x1c) = 0x37;
    *(undefined2 *)(this_00 + 0x1e) = 0x7d;
    *(undefined2 *)(this_00 + 0x20) = 0x75;
    *(undefined2 *)(this_00 + 0x22) = 0x3e;
    *(undefined2 *)(this_00 + 0x24) = 0xcd;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x2c) = 0xfde1;
    *(undefined2 *)(this_00 + 0x28) = 0xd1;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x1a) = 0xffd3;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x2a) = 0x41;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"T92_MV_Prolongation::T92_MV_Prolongation()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x10:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6988;
    uVar4 = QString::fromAscii_helper("carline_17/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x203;
    *(undefined2 *)(this_00 + 0xe) = 0x14f;
    *(undefined2 *)(this_00 + 0x10) = 0xff53;
    *(undefined2 *)(this_00 + 0x12) = 0xffda;
    *(undefined2 *)(this_00 + 0x14) = 700;
    *(undefined2 *)(this_00 + 0x16) = 0xb4;
    *(undefined2 *)(this_00 + 0x34) = 0xb4;
    *(undefined2 *)(this_00 + 0x18) = 0xff79;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x94;
    *(undefined2 *)(this_00 + 0x20) = 0x92;
    *(undefined2 *)(this_00 + 0x22) = 0x45;
    *(undefined2 *)(this_00 + 0x24) = 0xbe;
    *(undefined2 *)(this_00 + 0x26) = 8;
    *(undefined2 *)(this_00 + 0x28) = 0xf0;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x168;
    *(undefined2 *)(this_00 + 0x38) = 0x14;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c2;
    *(undefined2 *)(this_00 + 0x3c) = 0xa5;
    *(undefined2 *)(this_00 + 0x3e) = 0x104;
    *(undefined2 *)(this_00 + 0x40) = 0xe6;
    *(undefined2 *)(this_00 + 0x42) = 0xe6;
    *(undefined2 *)(this_00 + 0x44) = 200;
    *(undefined2 *)(this_00 + 0x46) = 0x15e;
    *(undefined2 *)(this_00 + 0x2c) = 0xfded;
    *(undefined2 *)(this_00 + 0x48) = 0x82;
    *(undefined2 *)(this_00 + 0x1a) = 0xffe4;
    *(undefined2 *)(this_00 + 0x4a) = 0x128;
    *(undefined2 *)(this_00 + 0x2a) = 0x59;
    *(undefined2 *)(this_00 + 0x36) = 0xa0;
    *(undefined2 *)(this_00 + 0x4c) = 0xa0;
    *(undefined2 *)(this_00 + 0x58) = 0xe6;
    *(undefined2 *)(this_00 + 0x5e) = 200;
    *(undefined2 *)(this_00 + 0x60) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0x5a;
    *(undefined2 *)(this_00 + 0x50) = 0xc2;
    *(undefined2 *)(this_00 + 0x52) = 0x1a8;
    *(undefined2 *)(this_00 + 0x5a) = 0x1a8;
    *(undefined2 *)(this_00 + 0x62) = 0x1a8;
    *(undefined2 *)(this_00 + 0x54) = 0xb8;
    *(undefined2 *)(this_00 + 0x5c) = 0xb8;
    *(undefined2 *)(this_00 + 100) = 0xb8;
    *(undefined2 *)(this_00 + 0x56) = 0x118;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"K9_AP_VP_L1::K9_AP_VP_L1()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x11:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e69e8;
    uVar4 = QString::fromAscii_helper("carline_18/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x203;
    *(undefined2 *)(this_00 + 0xe) = 0x14f;
    *(undefined2 *)(this_00 + 0x10) = 0xff53;
    *(undefined2 *)(this_00 + 0x12) = 0xffda;
    *(undefined2 *)(this_00 + 0x14) = 700;
    *(undefined2 *)(this_00 + 0x16) = 0xb4;
    *(undefined2 *)(this_00 + 0x34) = 0xb4;
    *(undefined2 *)(this_00 + 0x18) = 0xff79;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x94;
    *(undefined2 *)(this_00 + 0x20) = 0x92;
    *(undefined2 *)(this_00 + 0x22) = 0x45;
    *(undefined2 *)(this_00 + 0x24) = 0xbe;
    *(undefined2 *)(this_00 + 0x26) = 8;
    *(undefined2 *)(this_00 + 0x28) = 0xf0;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x168;
    *(undefined2 *)(this_00 + 0x36) = 0xa0;
    *(undefined2 *)(this_00 + 0x38) = 0x14;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c2;
    *(undefined2 *)(this_00 + 0x3c) = 0xa5;
    *(undefined2 *)(this_00 + 0x3e) = 0x104;
    *(undefined2 *)(this_00 + 0x40) = 0xe6;
    *(undefined2 *)(this_00 + 0x42) = 0xe6;
    *(undefined2 *)(this_00 + 0x44) = 200;
    *(undefined2 *)(this_00 + 0x48) = 0x82;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdb0;
    *(undefined2 *)(this_00 + 0x4a) = 0x128;
    *(undefined2 *)(this_00 + 0x1a) = 0xffe4;
    *(undefined2 *)(this_00 + 0x2a) = 0x59;
    *(undefined2 *)(this_00 + 0x46) = 0x15e;
    *(undefined2 *)(this_00 + 0x4c) = 0xa0;
    *(undefined2 *)(this_00 + 0x58) = 0xe6;
    *(undefined2 *)(this_00 + 0x5e) = 200;
    *(undefined2 *)(this_00 + 0x60) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0x5a;
    *(undefined2 *)(this_00 + 0x50) = 0xc2;
    *(undefined2 *)(this_00 + 0x52) = 0x1a8;
    *(undefined2 *)(this_00 + 0x5a) = 0x1a8;
    *(undefined2 *)(this_00 + 0x62) = 0x1a8;
    *(undefined2 *)(this_00 + 0x54) = 0xb8;
    *(undefined2 *)(this_00 + 0x5c) = 0xb8;
    *(undefined2 *)(this_00 + 100) = 0xb8;
    *(undefined2 *)(this_00 + 0x56) = 0x118;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"K9_AP_VP_L2::K9_AP_VP_L2()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x12:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6a48;
    uVar4 = QString::fromAscii_helper("carline_19/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x203;
    *(undefined2 *)(this_00 + 0xe) = 0x152;
    *(undefined2 *)(this_00 + 0x10) = 0xff5c;
    *(undefined2 *)(this_00 + 0x12) = 0xffe3;
    *(undefined2 *)(this_00 + 0x14) = 700;
    *(undefined2 *)(this_00 + 0x16) = 0xb7;
    *(undefined2 *)(this_00 + 0x18) = 0xff7a;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x97;
    *(undefined2 *)(this_00 + 0x20) = 0x93;
    *(undefined2 *)(this_00 + 0x22) = 0x46;
    *(undefined2 *)(this_00 + 0x24) = 0xbe;
    *(undefined2 *)(this_00 + 0x26) = 0xb;
    *(undefined2 *)(this_00 + 0x28) = 0xf0;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x168;
    *(undefined2 *)(this_00 + 0x36) = 0xa0;
    *(undefined2 *)(this_00 + 0x34) = 0xb4;
    *(undefined2 *)(this_00 + 0x38) = 0x14;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c2;
    *(undefined2 *)(this_00 + 0x3e) = 0x104;
    *(undefined2 *)(this_00 + 0x40) = 0xe6;
    *(undefined2 *)(this_00 + 0x42) = 0xe6;
    *(undefined2 *)(this_00 + 0x44) = 200;
    *(undefined2 *)(this_00 + 0x46) = 0x15e;
    *(undefined2 *)(this_00 + 0x48) = 0x82;
    *(undefined2 *)(this_00 + 0x2c) = 0xfded;
    *(undefined2 *)(this_00 + 0x1a) = 0xffe1;
    *(undefined2 *)(this_00 + 0x2a) = 0x59;
    *(undefined2 *)(this_00 + 0x3c) = 0xa5;
    *(undefined2 *)(this_00 + 0x4a) = 0x128;
    *(undefined2 *)(this_00 + 0x4c) = 0xa0;
    *(undefined2 *)(this_00 + 0x58) = 0xe6;
    *(undefined2 *)(this_00 + 0x5e) = 200;
    *(undefined2 *)(this_00 + 0x60) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0x5a;
    *(undefined2 *)(this_00 + 0x50) = 0xc2;
    *(undefined2 *)(this_00 + 0x52) = 0x1a8;
    *(undefined2 *)(this_00 + 0x5a) = 0x1a8;
    *(undefined2 *)(this_00 + 0x62) = 0x1a8;
    *(undefined2 *)(this_00 + 0x54) = 0xb8;
    *(undefined2 *)(this_00 + 0x5c) = 0xb8;
    *(undefined2 *)(this_00 + 100) = 0xb8;
    *(undefined2 *)(this_00 + 0x56) = 0x118;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"K9_AP_VU_L1::K9_AP_VU_L1()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x13:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6aa8;
    uVar4 = QString::fromAscii_helper("carline_20/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x203;
    *(undefined2 *)(this_00 + 0xe) = 0x152;
    *(undefined2 *)(this_00 + 0x10) = 0xff5c;
    *(undefined2 *)(this_00 + 0x12) = 0xffe3;
    *(undefined2 *)(this_00 + 0x14) = 700;
    *(undefined2 *)(this_00 + 0x16) = 0xb7;
    *(undefined2 *)(this_00 + 0x18) = 0xff7a;
    *(undefined2 *)(this_00 + 0x1a) = 0xffe1;
    *(undefined2 *)(this_00 + 0x1e) = 0x97;
    *(undefined2 *)(this_00 + 0x20) = 0x93;
    *(undefined2 *)(this_00 + 0x22) = 0x46;
    *(undefined2 *)(this_00 + 0x24) = 0xbe;
    *(undefined2 *)(this_00 + 0x26) = 0xb;
    *(undefined2 *)(this_00 + 0x28) = 0xf0;
    *(undefined2 *)(this_00 + 0x2a) = 0x59;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x168;
    *(undefined2 *)(this_00 + 0x34) = 0xb4;
    *(undefined2 *)(this_00 + 0x36) = 0xa0;
    *(undefined2 *)(this_00 + 0x38) = 0x14;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c2;
    *(undefined2 *)(this_00 + 0x3c) = 0xa5;
    *(undefined2 *)(this_00 + 0x40) = 0xe6;
    *(undefined2 *)(this_00 + 0x42) = 0xe6;
    *(undefined2 *)(this_00 + 0x46) = 0x15e;
    *(undefined2 *)(this_00 + 0x48) = 0x82;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdb0;
    *(undefined2 *)(this_00 + 0x4a) = 0x128;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x3e) = 0x104;
    *(undefined2 *)(this_00 + 0x44) = 200;
    *(undefined2 *)(this_00 + 0x4c) = 0xa0;
    *(undefined2 *)(this_00 + 0x58) = 0xe6;
    *(undefined2 *)(this_00 + 0x5e) = 200;
    *(undefined2 *)(this_00 + 0x60) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0x5a;
    *(undefined2 *)(this_00 + 0x50) = 0xc2;
    *(undefined2 *)(this_00 + 0x52) = 0x1a8;
    *(undefined2 *)(this_00 + 0x5a) = 0x1a8;
    *(undefined2 *)(this_00 + 0x62) = 0x1a8;
    *(undefined2 *)(this_00 + 0x54) = 0xb8;
    *(undefined2 *)(this_00 + 0x5c) = 0xb8;
    *(undefined2 *)(this_00 + 100) = 0xb8;
    *(undefined2 *)(this_00 + 0x56) = 0x118;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar3 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4b840);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_0002b7d8:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar6 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0002b7d8;
    }
    if (*(QTextStream *)(local_40 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  case 0x14:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e7228;
    uVar4 = QString::fromAscii_helper("carline_21/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x203;
    *(undefined2 *)(this_00 + 0xe) = 0x152;
    *(undefined2 *)(this_00 + 0x10) = 0xff48;
    *(undefined2 *)(this_00 + 0x12) = 0xffca;
    *(undefined2 *)(this_00 + 0x14) = 700;
    *(undefined2 *)(this_00 + 0x16) = 0xb7;
    *(undefined2 *)(this_00 + 0x18) = 0xff76;
    *(undefined2 *)(this_00 + 0x1a) = 0xffcf;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x98;
    *(undefined2 *)(this_00 + 0x20) = 0x74;
    *(undefined2 *)(this_00 + 0x22) = 0x27;
    *(undefined2 *)(this_00 + 0x26) = 10;
    *(undefined2 *)(this_00 + 0x2a) = 0x38;
    *(undefined2 *)(this_00 + 0x24) = 0xbe;
    *(undefined2 *)(this_00 + 0x28) = 0xd5;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdbb;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    local_28 = "default";
    local_34 = 0;
    local_38 = 2;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"R83::R83()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x15:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e7108;
    uVar4 = QString::fromAscii_helper("carline_22/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x203;
    *(undefined2 *)(this_00 + 0xe) = 0x152;
    *(undefined2 *)(this_00 + 0x10) = 0xff48;
    *(undefined2 *)(this_00 + 0x12) = 0xffca;
    *(undefined2 *)(this_00 + 0x14) = 700;
    *(undefined2 *)(this_00 + 0x16) = 0xb7;
    *(undefined2 *)(this_00 + 0x18) = 0xff76;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x98;
    *(undefined2 *)(this_00 + 0x20) = 0x74;
    *(undefined2 *)(this_00 + 0x22) = 0x27;
    *(undefined2 *)(this_00 + 0x28) = 0xd5;
    *(undefined2 *)(this_00 + 0x24) = 0xbe;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdba;
    *(undefined2 *)(this_00 + 0x26) = 10;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x1a) = 0xffcf;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x2a) = 0x38;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"R82::R82()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x16:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6b68;
    uVar4 = QString::fromAscii_helper("carline_23/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0x10) = 0xff4a;
    *(undefined2 *)(this_00 + 0x14) = 0x2b2;
    *(undefined2 *)(this_00 + 0xc) = 0x1fc;
    *(undefined2 *)(this_00 + 0xe) = 0x14f;
    *(undefined2 *)(this_00 + 0x12) = 0xffd6;
    *(undefined2 *)(this_00 + 0x16) = 0xbe;
    *(undefined2 *)(this_00 + 0x18) = 0xff81;
    *(undefined2 *)(this_00 + 0x1c) = 0x37;
    *(undefined2 *)(this_00 + 0x1e) = 0x8c;
    *(undefined2 *)(this_00 + 0x20) = 0x75;
    *(undefined2 *)(this_00 + 0x26) = 0x14;
    *(undefined2 *)(this_00 + 0x2e) = 0x14;
    *(undefined2 *)(this_00 + 0x2a) = 0x4f;
    *(undefined2 *)(this_00 + 0x2c) = 0xfe44;
    *(undefined2 *)(this_00 + 0x22) = 0x44;
    *(undefined2 *)(this_00 + 0x1a) = 0xffdd;
    *(undefined2 *)(this_00 + 0x24) = 0xcd;
    *(undefined2 *)(this_00 + 0x28) = 0xd5;
    *(undefined2 *)(this_00 + 0x30) = 0x13;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"P21::P21()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x17:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6c28;
    uVar4 = QString::fromAscii_helper("carline_24/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x206;
    *(undefined2 *)(this_00 + 0xe) = 0x14d;
    *(undefined2 *)(this_00 + 0x10) = 0xff45;
    *(undefined2 *)(this_00 + 0x12) = 0xffd7;
    *(undefined2 *)(this_00 + 0x14) = 0x2b8;
    *(undefined2 *)(this_00 + 0x16) = 0xb0;
    *(undefined2 *)(this_00 + 0x18) = 0xff76;
    *(undefined2 *)(this_00 + 0x1c) = 0x2f;
    *(undefined2 *)(this_00 + 0x1e) = 0x92;
    *(undefined2 *)(this_00 + 0x20) = 0x83;
    *(undefined2 *)(this_00 + 0x22) = 0x3f;
    *(undefined2 *)(this_00 + 0x2e) = 0x22;
    *(undefined2 *)(this_00 + 0x24) = 0xc0;
    *(undefined2 *)(this_00 + 0x2c) = 0xfde0;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x28) = 0xe8;
    *(undefined2 *)(this_00 + 0x1a) = 0xfff1;
    *(undefined2 *)(this_00 + 0x30) = 0x1c;
    *(undefined2 *)(this_00 + 0x2a) = 0x6a;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"P24::P24()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x18:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6c88;
    uVar4 = QString::fromAscii_helper("carline_25/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x206;
    *(undefined2 *)(this_00 + 0xe) = 0x14d;
    *(undefined2 *)(this_00 + 0x10) = 0xff45;
    *(undefined2 *)(this_00 + 0x12) = 0xffd7;
    *(undefined2 *)(this_00 + 0x14) = 0x2b8;
    *(undefined2 *)(this_00 + 0x16) = 0xb0;
    *(undefined2 *)(this_00 + 0x18) = 0xff76;
    *(undefined2 *)(this_00 + 0x1c) = 0x2f;
    *(undefined2 *)(this_00 + 0x1e) = 0x92;
    *(undefined2 *)(this_00 + 0x20) = 0x83;
    *(undefined2 *)(this_00 + 0x22) = 0x3f;
    *(undefined2 *)(this_00 + 0x24) = 0xc0;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x28) = 0xe8;
    *(undefined2 *)(this_00 + 0x2e) = 0x22;
    *(undefined2 *)(this_00 + 0x30) = 0x1c;
    *(undefined2 *)(this_00 + 0x32) = 0x17a;
    *(undefined2 *)(this_00 + 0x34) = 0x99;
    *(undefined2 *)(this_00 + 0x36) = 0xc2;
    *(undefined2 *)(this_00 + 0x38) = 0x24;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c8;
    *(undefined2 *)(this_00 + 0x3e) = 0x113;
    *(undefined2 *)(this_00 + 0x40) = 199;
    *(undefined2 *)(this_00 + 0x42) = 0x10e;
    *(undefined2 *)(this_00 + 0x44) = 0xa8;
    *(undefined2 *)(this_00 + 0x46) = 0x193;
    *(undefined2 *)(this_00 + 0x48) = 0x6e;
    *(undefined2 *)(this_00 + 0x4a) = 0x109;
    *(undefined2 *)(this_00 + 0x2c) = 0xfde0;
    *(undefined2 *)(this_00 + 0x1a) = 0xfff1;
    *(undefined2 *)(this_00 + 0x2a) = 0x6a;
    *(undefined2 *)(this_00 + 0x3c) = 0x8f;
    *(undefined2 *)(this_00 + 0x4c) = 200;
    *(undefined2 *)(this_00 + 0x58) = 199;
    *(undefined2 *)(this_00 + 0x54) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0xa3;
    *(undefined2 *)(this_00 + 0x50) = 0xa9;
    *(undefined2 *)(this_00 + 0x52) = 0x13b;
    *(undefined2 *)(this_00 + 0x56) = 0x121;
    *(undefined2 *)(this_00 + 0x5a) = 0x8c;
    *(undefined2 *)(this_00 + 0x5c) = 0x50;
    *(undefined2 *)(this_00 + 0x5e) = 0xdf;
    *(undefined2 *)(this_00 + 0x60) = 0xa4;
    *(undefined2 *)(this_00 + 0x62) = 0xff;
    *(undefined2 *)(this_00 + 100) = 0xcd;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar3 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4b88c);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_0002b494:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar6 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0002b494;
    }
    if (*(QTextStream *)(local_40 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  case 0x19:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6bc8;
    uVar4 = QString::fromAscii_helper("carline_26/",0xb);
    *(undefined2 *)(this_00 + 0x16) = 0xbe;
    *(undefined2 *)(this_00 + 0x28) = 0xd5;
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x1fc;
    *(undefined2 *)(this_00 + 0xe) = 0x14f;
    *(undefined2 *)(this_00 + 0x10) = 0xff4a;
    *(undefined2 *)(this_00 + 0x12) = 0xffd6;
    *(undefined2 *)(this_00 + 0x14) = 0x2b2;
    *(undefined2 *)(this_00 + 0x18) = 0xff81;
    *(undefined2 *)(this_00 + 0x1c) = 0x37;
    *(undefined2 *)(this_00 + 0x20) = 0x75;
    *(undefined2 *)(this_00 + 0x1e) = 0x8c;
    *(undefined2 *)(this_00 + 0x22) = 0x44;
    *(undefined2 *)(this_00 + 0x24) = 0xcd;
    *(undefined2 *)(this_00 + 0x26) = 0x14;
    *(undefined2 *)(this_00 + 0x2e) = 0x14;
    *(undefined2 *)(this_00 + 0x30) = 0x13;
    *(undefined2 *)(this_00 + 0x2c) = 0xfe44;
    *(undefined2 *)(this_00 + 0x32) = 0x17a;
    *(undefined2 *)(this_00 + 0x1a) = 0xffdd;
    *(undefined2 *)(this_00 + 0x34) = 0x99;
    *(undefined2 *)(this_00 + 0x2a) = 0x4f;
    *(undefined2 *)(this_00 + 0x36) = 0xc2;
    *(undefined2 *)(this_00 + 0x38) = 0x24;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c8;
    *(undefined2 *)(this_00 + 0x3c) = 0x8f;
    *(undefined2 *)(this_00 + 0x3e) = 0x113;
    *(undefined2 *)(this_00 + 0x40) = 199;
    *(undefined2 *)(this_00 + 0x42) = 0x10e;
    *(undefined2 *)(this_00 + 0x44) = 0xa8;
    *(undefined2 *)(this_00 + 0x46) = 0x193;
    *(undefined2 *)(this_00 + 0x48) = 0x6e;
    *(undefined2 *)(this_00 + 0x4a) = 0x109;
    *(undefined2 *)(this_00 + 0x4c) = 200;
    *(undefined2 *)(this_00 + 0x5a) = 0x8c;
    *(undefined2 *)(this_00 + 0x54) = 200;
    *(undefined2 *)(this_00 + 0x58) = 199;
    *(undefined2 *)(this_00 + 100) = 0xcd;
    *(undefined2 *)(this_00 + 0x4e) = 0xa3;
    *(undefined2 *)(this_00 + 0x50) = 0xa9;
    *(undefined2 *)(this_00 + 0x52) = 0x13b;
    *(undefined2 *)(this_00 + 0x56) = 0x121;
    *(undefined2 *)(this_00 + 0x5c) = 0x50;
    *(undefined2 *)(this_00 + 0x5e) = 0xdf;
    *(undefined2 *)(this_00 + 0x60) = 0xa4;
    *(undefined2 *)(this_00 + 0x62) = 0xff;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"P21_Elec::P21_Elec()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x1a:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6da8;
    uVar4 = QString::fromAscii_helper("carline_27/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x22d;
    *(undefined2 *)(this_00 + 0xe) = 0x136;
    *(undefined2 *)(this_00 + 0x10) = 0xff5b;
    *(undefined2 *)(this_00 + 0x12) = 0xffd2;
    *(undefined2 *)(this_00 + 0x14) = 0x2aa;
    *(undefined2 *)(this_00 + 0x16) = 0xac;
    *(undefined2 *)(this_00 + 0x18) = 0xff7b;
    *(undefined2 *)(this_00 + 0x1a) = 0xffd7;
    *(undefined2 *)(this_00 + 0x1e) = 0x9e;
    *(undefined2 *)(this_00 + 0x20) = 0x82;
    *(undefined2 *)(this_00 + 0x22) = 0x37;
    *(undefined2 *)(this_00 + 0x24) = 0xc4;
    *(undefined2 *)(this_00 + 0x26) = 0x14;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2a) = 0x4f;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x34) = 0x99;
    *(undefined2 *)(this_00 + 0x36) = 0xc2;
    *(undefined2 *)(this_00 + 0x38) = 0x24;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c8;
    *(undefined2 *)(this_00 + 0x3c) = 0x8f;
    *(undefined2 *)(this_00 + 0x40) = 199;
    *(undefined2 *)(this_00 + 0x44) = 0xa8;
    *(undefined2 *)(this_00 + 0x48) = 0x6e;
    *(undefined2 *)(this_00 + 0x4a) = 0x109;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdfd;
    *(undefined2 *)(this_00 + 0x1c) = 0x4e;
    *(undefined2 *)(this_00 + 0x2e) = 0x1e;
    *(undefined2 *)(this_00 + 0x32) = 0x17a;
    *(undefined2 *)(this_00 + 0x3e) = 0x113;
    *(undefined2 *)(this_00 + 0x42) = 0x10e;
    *(undefined2 *)(this_00 + 0x46) = 0x193;
    *(undefined2 *)(this_00 + 0x4c) = 200;
    *(undefined2 *)(this_00 + 0x58) = 199;
    *(undefined2 *)(this_00 + 0x54) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0xa3;
    *(undefined2 *)(this_00 + 0x50) = 0xa9;
    *(undefined2 *)(this_00 + 0x52) = 0x13b;
    *(undefined2 *)(this_00 + 0x56) = 0x121;
    *(undefined2 *)(this_00 + 0x5a) = 0x8c;
    *(undefined2 *)(this_00 + 0x62) = 0xff;
    *(undefined2 *)(this_00 + 0x5c) = 0x50;
    *(undefined2 *)(this_00 + 0x5e) = 0xdf;
    *(undefined2 *)(this_00 + 0x60) = 0xa4;
    *(undefined2 *)(this_00 + 100) = 0xcd;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar3 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4b8bc);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_0002c7fc:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar6 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0002c7fc;
    }
    if (*(QTextStream *)(local_40 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  case 0x1b:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6f28;
    uVar4 = QString::fromAscii_helper("carline_28/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x22d;
    *(undefined2 *)(this_00 + 0xe) = 0x136;
    *(undefined2 *)(this_00 + 0x10) = 0xff5b;
    *(undefined2 *)(this_00 + 0x12) = 0xffd2;
    *(undefined2 *)(this_00 + 0x14) = 0x2aa;
    *(undefined2 *)(this_00 + 0x16) = 0xac;
    *(undefined2 *)(this_00 + 0x18) = 0xff7b;
    *(undefined2 *)(this_00 + 0x1a) = 0xffd7;
    *(undefined2 *)(this_00 + 0x1c) = 0x4e;
    *(undefined2 *)(this_00 + 0x1e) = 0x9e;
    *(undefined2 *)(this_00 + 0x20) = 0x82;
    *(undefined2 *)(this_00 + 0x22) = 0x37;
    *(undefined2 *)(this_00 + 0x24) = 0xc4;
    *(undefined2 *)(this_00 + 0x26) = 0x14;
    *(undefined2 *)(this_00 + 0x28) = 0xc6;
    *(undefined2 *)(this_00 + 0x2a) = 0x4f;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdc7;
    *(undefined2 *)(this_00 + 0x2e) = 0x29;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x17a;
    *(undefined2 *)(this_00 + 0x34) = 0x99;
    *(undefined2 *)(this_00 + 0x36) = 0xc2;
    *(undefined2 *)(this_00 + 0x38) = 0x24;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c8;
    *(undefined2 *)(this_00 + 0x3c) = 0x8f;
    *(undefined2 *)(this_00 + 0x3e) = 0x113;
    *(undefined2 *)(this_00 + 0x40) = 199;
    *(undefined2 *)(this_00 + 0x42) = 0x10e;
    *(undefined2 *)(this_00 + 0x44) = 0xa8;
    *(undefined2 *)(this_00 + 0x46) = 0x193;
    *(undefined2 *)(this_00 + 0x48) = 0x6e;
    *(undefined2 *)(this_00 + 0x4a) = 0x109;
    *(undefined2 *)(this_00 + 0x4c) = 200;
    *(undefined2 *)(this_00 + 0x58) = 199;
    *(undefined2 *)(this_00 + 0x54) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0xa3;
    *(undefined2 *)(this_00 + 0x50) = 0xa9;
    *(undefined2 *)(this_00 + 0x52) = 0x13b;
    *(undefined2 *)(this_00 + 0x56) = 0x121;
    *(undefined2 *)(this_00 + 0x5a) = 0x8c;
    *(undefined2 *)(this_00 + 0x5c) = 0x50;
    *(undefined2 *)(this_00 + 0x5e) = 0xdf;
    *(undefined2 *)(this_00 + 0x60) = 0xa4;
    *(undefined2 *)(this_00 + 0x62) = 0xff;
    *(undefined2 *)(this_00 + 100) = 0xcd;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"P87_PHEV::P87_PHEV()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x1c:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e7168;
    uVar4 = QString::fromAscii_helper("carline_29/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x203;
    *(undefined2 *)(this_00 + 0xe) = 0x152;
    *(undefined2 *)(this_00 + 0x10) = 0xff48;
    *(undefined2 *)(this_00 + 0x12) = 0xffca;
    *(undefined2 *)(this_00 + 0x14) = 700;
    *(undefined2 *)(this_00 + 0x16) = 0xb7;
    *(undefined2 *)(this_00 + 0x18) = 0xff76;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x98;
    *(undefined2 *)(this_00 + 0x20) = 0x74;
    *(undefined2 *)(this_00 + 0x22) = 0x27;
    *(undefined2 *)(this_00 + 0x24) = 0xbe;
    *(undefined2 *)(this_00 + 0x26) = 10;
    *(undefined2 *)(this_00 + 0x28) = 0xd5;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x17a;
    *(undefined2 *)(this_00 + 0x34) = 0x99;
    *(undefined2 *)(this_00 + 0x36) = 0xc2;
    *(undefined2 *)(this_00 + 0x38) = 0x24;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c8;
    *(undefined2 *)(this_00 + 0x3e) = 0x113;
    *(undefined2 *)(this_00 + 0x40) = 199;
    *(undefined2 *)(this_00 + 0x42) = 0x10e;
    *(undefined2 *)(this_00 + 0x44) = 0xa8;
    *(undefined2 *)(this_00 + 0x46) = 0x193;
    *(undefined2 *)(this_00 + 0x48) = 0x6e;
    *(undefined2 *)(this_00 + 0x4a) = 0x109;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdba;
    *(undefined2 *)(this_00 + 0x1a) = 0xffcf;
    *(undefined2 *)(this_00 + 0x2a) = 0x38;
    *(undefined2 *)(this_00 + 0x3c) = 0x8f;
    *(undefined2 *)(this_00 + 0x4c) = 200;
    *(undefined2 *)(this_00 + 0x58) = 199;
    *(undefined2 *)(this_00 + 0x54) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0xa3;
    *(undefined2 *)(this_00 + 0x50) = 0xa9;
    *(undefined2 *)(this_00 + 0x52) = 0x13b;
    *(undefined2 *)(this_00 + 0x56) = 0x121;
    *(undefined2 *)(this_00 + 0x5a) = 0x8c;
    *(undefined2 *)(this_00 + 0x60) = 0xa4;
    *(undefined2 *)(this_00 + 0x5c) = 0x50;
    *(undefined2 *)(this_00 + 0x5e) = 0xdf;
    *(undefined2 *)(this_00 + 0x62) = 0xff;
    *(undefined2 *)(this_00 + 100) = 0xcd;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar3 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4b8ec);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_00029ae8:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar6 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00029ae8;
    }
    if (*(QTextStream *)(local_40 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  case 0x1d:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e7288;
    uVar4 = QString::fromAscii_helper("carline_30/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x203;
    *(undefined2 *)(this_00 + 0xe) = 0x152;
    *(undefined2 *)(this_00 + 0x10) = 0xff48;
    *(undefined2 *)(this_00 + 0x12) = 0xffca;
    *(undefined2 *)(this_00 + 0x14) = 700;
    *(undefined2 *)(this_00 + 0x16) = 0xb7;
    *(undefined2 *)(this_00 + 0x18) = 0xff76;
    *(undefined2 *)(this_00 + 0x1a) = 0xffcf;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x98;
    *(undefined2 *)(this_00 + 0x20) = 0x74;
    *(undefined2 *)(this_00 + 0x22) = 0x27;
    *(undefined2 *)(this_00 + 0x24) = 0xbe;
    *(undefined2 *)(this_00 + 0x26) = 10;
    *(undefined2 *)(this_00 + 0x28) = 0xd5;
    *(undefined2 *)(this_00 + 0x2a) = 0x38;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdbb;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x17a;
    *(undefined2 *)(this_00 + 0x34) = 0x99;
    *(undefined2 *)(this_00 + 0x36) = 0xc2;
    *(undefined2 *)(this_00 + 0x38) = 0x24;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c8;
    *(undefined2 *)(this_00 + 0x3c) = 0x8f;
    *(undefined2 *)(this_00 + 0x3e) = 0x113;
    *(undefined2 *)(this_00 + 0x40) = 199;
    *(undefined2 *)(this_00 + 0x42) = 0x10e;
    *(undefined2 *)(this_00 + 0x44) = 0xa8;
    *(undefined2 *)(this_00 + 0x46) = 0x193;
    *(undefined2 *)(this_00 + 0x48) = 0x6e;
    *(undefined2 *)(this_00 + 0x4a) = 0x109;
    *(undefined2 *)(this_00 + 0x4c) = 200;
    *(undefined2 *)(this_00 + 0x58) = 199;
    *(undefined2 *)(this_00 + 0x54) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0xa3;
    *(undefined2 *)(this_00 + 0x50) = 0xa9;
    *(undefined2 *)(this_00 + 0x52) = 0x13b;
    *(undefined2 *)(this_00 + 0x56) = 0x121;
    *(undefined2 *)(this_00 + 0x5a) = 0x8c;
    *(undefined2 *)(this_00 + 0x60) = 0xa4;
    *(undefined2 *)(this_00 + 0x5c) = 0x50;
    *(undefined2 *)(this_00 + 0x5e) = 0xdf;
    *(undefined2 *)(this_00 + 0x62) = 0xff;
    *(undefined2 *)(this_00 + 100) = 0xcd;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"R83_PHEV::R83_PHEV()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x1e:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6d48;
    uVar4 = QString::fromAscii_helper("carline_31/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x207;
    *(undefined2 *)(this_00 + 0xe) = 0x14c;
    *(undefined2 *)(this_00 + 0x10) = 0xff4c;
    *(undefined2 *)(this_00 + 0x12) = 0xffd9;
    *(undefined2 *)(this_00 + 0x14) = 0x2b7;
    *(undefined2 *)(this_00 + 0x16) = 0xb0;
    *(undefined2 *)(this_00 + 0x18) = 0xff78;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x92;
    *(undefined2 *)(this_00 + 0x20) = 0x94;
    *(undefined2 *)(this_00 + 0x22) = 0x3b;
    *(undefined2 *)(this_00 + 0x2e) = 0x1e;
    *(undefined2 *)(this_00 + 0x24) = 0xbf;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdfd;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x28) = 0xe9;
    *(undefined2 *)(this_00 + 0x1a) = 0xffef;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x2a) = 0x6a;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"P84_MV::P84_MV()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x1f:
    this_00 = operator_new(0x34);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6ec8;
    uVar4 = QString::fromAscii_helper("carline_32/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x207;
    *(undefined2 *)(this_00 + 0xe) = 0x14c;
    *(undefined2 *)(this_00 + 0x10) = 0xff4c;
    *(undefined2 *)(this_00 + 0x12) = 0xffd9;
    *(undefined2 *)(this_00 + 0x14) = 0x2b7;
    *(undefined2 *)(this_00 + 0x16) = 0xb0;
    *(undefined2 *)(this_00 + 0x18) = 0xff83;
    *(undefined2 *)(this_00 + 0x1a) = 0xffe7;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x92;
    *(undefined2 *)(this_00 + 0x20) = 0x97;
    *(undefined2 *)(this_00 + 0x22) = 0x3e;
    *(undefined2 *)(this_00 + 0x24) = 0xbf;
    *(undefined2 *)(this_00 + 0x2a) = 100;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x28) = 0xf2;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdc7;
    *(undefined2 *)(this_00 + 0x2e) = 0x29;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    local_28 = "default";
    local_34 = 0;
    local_38 = 2;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    pQVar3 = local_40;
    QString::fromUtf8_helper((char *)&local_3c,0x4b930);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_3c);
    if (*(int *)local_3c == 0) {
LAB_00029444:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar6 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00029444;
    }
    if (*(QTextStream *)(local_40 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_40,' ');
    }
    QDebug::~QDebug((QDebug *)&local_40);
    break;
  case 0x20:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6e08;
    uVar4 = QString::fromAscii_helper("carline_33/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x207;
    *(undefined2 *)(this_00 + 0xe) = 0x14c;
    *(undefined2 *)(this_00 + 0x10) = 0xff4c;
    *(undefined2 *)(this_00 + 0x12) = 0xffd9;
    *(undefined2 *)(this_00 + 0x14) = 0x2b7;
    *(undefined2 *)(this_00 + 0x16) = 0xb0;
    *(undefined2 *)(this_00 + 0x18) = 0xff78;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x92;
    *(undefined2 *)(this_00 + 0x20) = 0x94;
    *(undefined2 *)(this_00 + 0x22) = 0x3b;
    *(undefined2 *)(this_00 + 0x24) = 0xbf;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x28) = 0xe9;
    *(undefined2 *)(this_00 + 0x2e) = 0x1e;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x17a;
    *(undefined2 *)(this_00 + 0x34) = 0x99;
    *(undefined2 *)(this_00 + 0x36) = 0xc2;
    *(undefined2 *)(this_00 + 0x38) = 0x24;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c8;
    *(undefined2 *)(this_00 + 0x3e) = 0x113;
    *(undefined2 *)(this_00 + 0x40) = 199;
    *(undefined2 *)(this_00 + 0x42) = 0x10e;
    *(undefined2 *)(this_00 + 0x44) = 0xa8;
    *(undefined2 *)(this_00 + 0x46) = 0x193;
    *(undefined2 *)(this_00 + 0x48) = 0x6e;
    *(undefined2 *)(this_00 + 0x4a) = 0x109;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdfd;
    *(undefined2 *)(this_00 + 0x1a) = 0xffef;
    *(undefined2 *)(this_00 + 0x2a) = 0x6a;
    *(undefined2 *)(this_00 + 0x3c) = 0x8f;
    *(undefined2 *)(this_00 + 0x4c) = 200;
    *(undefined2 *)(this_00 + 0x58) = 199;
    *(undefined2 *)(this_00 + 0x54) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0xa3;
    *(undefined2 *)(this_00 + 0x50) = 0xa9;
    *(undefined2 *)(this_00 + 0x52) = 0x13b;
    *(undefined2 *)(this_00 + 0x56) = 0x121;
    *(undefined2 *)(this_00 + 0x5a) = 0x8c;
    *(undefined2 *)(this_00 + 0x60) = 0xa4;
    *(undefined2 *)(this_00 + 0x5c) = 0x50;
    *(undefined2 *)(this_00 + 0x5e) = 0xdf;
    *(undefined2 *)(this_00 + 0x62) = 0xff;
    *(undefined2 *)(this_00 + 100) = 0xcd;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"P84_PHEV_MV::P84_PHEV_MV()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x21:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e6f88;
    uVar4 = QString::fromAscii_helper("carline_34/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x207;
    *(undefined2 *)(this_00 + 0xe) = 0x14c;
    *(undefined2 *)(this_00 + 0x10) = 0xff4c;
    *(undefined2 *)(this_00 + 0x12) = 0xffd9;
    *(undefined2 *)(this_00 + 0x14) = 0x2b7;
    *(undefined2 *)(this_00 + 0x16) = 0xb0;
    *(undefined2 *)(this_00 + 0x18) = 0xff83;
    *(undefined2 *)(this_00 + 0x1a) = 0xffe7;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x92;
    *(undefined2 *)(this_00 + 0x20) = 0x97;
    *(undefined2 *)(this_00 + 0x22) = 0x3e;
    *(undefined2 *)(this_00 + 0x24) = 0xbf;
    *(undefined2 *)(this_00 + 0x26) = 5;
    *(undefined2 *)(this_00 + 0x28) = 0xf2;
    *(undefined2 *)(this_00 + 0x2a) = 100;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdc7;
    *(undefined2 *)(this_00 + 0x2e) = 0x29;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x17a;
    *(undefined2 *)(this_00 + 0x34) = 0x99;
    *(undefined2 *)(this_00 + 0x36) = 0xc2;
    *(undefined2 *)(this_00 + 0x38) = 0x24;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c8;
    *(undefined2 *)(this_00 + 0x3c) = 0x8f;
    *(undefined2 *)(this_00 + 0x3e) = 0x113;
    *(undefined2 *)(this_00 + 0x40) = 199;
    *(undefined2 *)(this_00 + 0x42) = 0x10e;
    *(undefined2 *)(this_00 + 0x44) = 0xa8;
    *(undefined2 *)(this_00 + 0x46) = 0x193;
    *(undefined2 *)(this_00 + 0x48) = 0x6e;
    *(undefined2 *)(this_00 + 0x4a) = 0x109;
    *(undefined2 *)(this_00 + 0x4c) = 200;
    *(undefined2 *)(this_00 + 0x58) = 199;
    *(undefined2 *)(this_00 + 0x54) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0xa3;
    *(undefined2 *)(this_00 + 0x50) = 0xa9;
    *(undefined2 *)(this_00 + 0x52) = 0x13b;
    *(undefined2 *)(this_00 + 0x56) = 0x121;
    *(undefined2 *)(this_00 + 0x5a) = 0x8c;
    *(undefined2 *)(this_00 + 0x60) = 0xa4;
    *(undefined2 *)(this_00 + 0x5c) = 0x50;
    *(undefined2 *)(this_00 + 0x5e) = 0xdf;
    *(undefined2 *)(this_00 + 0x62) = 0xff;
    *(undefined2 *)(this_00 + 100) = 0xcd;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"P87_PHEV_MV::P87_PHEV_MV()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x22:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e72e8;
    uVar4 = QString::fromAscii_helper("carline_35/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x206;
    *(undefined2 *)(this_00 + 0xe) = 0x150;
    *(undefined2 *)(this_00 + 0x10) = 0xff45;
    *(undefined2 *)(this_00 + 0x12) = 0xffcf;
    *(undefined2 *)(this_00 + 0x14) = 0x2bf;
    *(undefined2 *)(this_00 + 0x16) = 0xb4;
    *(undefined2 *)(this_00 + 0x18) = 0xff85;
    *(undefined2 *)(this_00 + 0x1a) = 0xffd7;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x96;
    *(undefined2 *)(this_00 + 0x20) = 0x7b;
    *(undefined2 *)(this_00 + 0x22) = 0x27;
    *(undefined2 *)(this_00 + 0x24) = 0xbe;
    *(undefined2 *)(this_00 + 0x26) = 8;
    *(undefined2 *)(this_00 + 0x28) = 0xec;
    *(undefined2 *)(this_00 + 0x2a) = 0x47;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdbb;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x17a;
    *(undefined2 *)(this_00 + 0x34) = 0x99;
    *(undefined2 *)(this_00 + 0x36) = 0xc2;
    *(undefined2 *)(this_00 + 0x38) = 0x24;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c8;
    *(undefined2 *)(this_00 + 0x3c) = 0x8f;
    *(undefined2 *)(this_00 + 0x3e) = 0x113;
    *(undefined2 *)(this_00 + 0x40) = 199;
    *(undefined2 *)(this_00 + 0x42) = 0x10e;
    *(undefined2 *)(this_00 + 0x44) = 0xa8;
    *(undefined2 *)(this_00 + 0x46) = 0x193;
    *(undefined2 *)(this_00 + 0x48) = 0x6e;
    *(undefined2 *)(this_00 + 0x4a) = 0x109;
    *(undefined2 *)(this_00 + 0x4c) = 200;
    *(undefined2 *)(this_00 + 0x58) = 199;
    *(undefined2 *)(this_00 + 0x54) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0xa3;
    *(undefined2 *)(this_00 + 0x50) = 0xa9;
    *(undefined2 *)(this_00 + 0x52) = 0x13b;
    *(undefined2 *)(this_00 + 0x56) = 0x121;
    *(undefined2 *)(this_00 + 0x5e) = 0xdf;
    *(undefined2 *)(this_00 + 0x60) = 0xa4;
    *(undefined2 *)(this_00 + 0x5a) = 0x8c;
    *(undefined2 *)(this_00 + 0x5c) = 0x50;
    *(undefined2 *)(this_00 + 0x62) = 0xff;
    *(undefined2 *)(this_00 + 100) = 0xcd;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"R83_PHEV_Perfo::R83_PHEV_Perfo()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  case 0x23:
    this_00 = operator_new(0x68);
    QObject::QObject(this_00,(QObject *)0x0);
    *(undefined ***)this_00 = &PTR_metaObject_003e71c8;
    uVar4 = QString::fromAscii_helper("carline_36/",0xb);
    *(undefined4 *)(this_00 + 8) = uVar4;
    *(undefined2 *)(this_00 + 0xc) = 0x206;
    *(undefined2 *)(this_00 + 0xe) = 0x150;
    *(undefined2 *)(this_00 + 0x10) = 0xff45;
    *(undefined2 *)(this_00 + 0x12) = 0xffcf;
    *(undefined2 *)(this_00 + 0x14) = 0x2bf;
    *(undefined2 *)(this_00 + 0x16) = 0xb4;
    *(undefined2 *)(this_00 + 0x18) = 0xff85;
    *(undefined2 *)(this_00 + 0x1a) = 0xffd7;
    *(undefined2 *)(this_00 + 0x1c) = 0x2d;
    *(undefined2 *)(this_00 + 0x1e) = 0x96;
    *(undefined2 *)(this_00 + 0x20) = 0x7b;
    *(undefined2 *)(this_00 + 0x22) = 0x27;
    *(undefined2 *)(this_00 + 0x24) = 0xbe;
    *(undefined2 *)(this_00 + 0x26) = 8;
    *(undefined2 *)(this_00 + 0x28) = 0xec;
    *(undefined2 *)(this_00 + 0x2a) = 0x47;
    *(undefined2 *)(this_00 + 0x2c) = 0xfdbb;
    *(undefined2 *)(this_00 + 0x2e) = 0x2b;
    *(undefined2 *)(this_00 + 0x30) = 0x1b;
    *(undefined2 *)(this_00 + 0x32) = 0x17a;
    *(undefined2 *)(this_00 + 0x34) = 0x99;
    *(undefined2 *)(this_00 + 0x36) = 0xc2;
    *(undefined2 *)(this_00 + 0x38) = 0x24;
    *(undefined2 *)(this_00 + 0x3a) = 0x1c8;
    *(undefined2 *)(this_00 + 0x3c) = 0x8f;
    *(undefined2 *)(this_00 + 0x3e) = 0x113;
    *(undefined2 *)(this_00 + 0x40) = 199;
    *(undefined2 *)(this_00 + 0x42) = 0x10e;
    *(undefined2 *)(this_00 + 0x44) = 0xa8;
    *(undefined2 *)(this_00 + 0x46) = 0x193;
    *(undefined2 *)(this_00 + 0x48) = 0x6e;
    *(undefined2 *)(this_00 + 0x4a) = 0x109;
    *(undefined2 *)(this_00 + 0x4c) = 200;
    *(undefined2 *)(this_00 + 0x58) = 199;
    *(undefined2 *)(this_00 + 0x54) = 200;
    *(undefined2 *)(this_00 + 0x4e) = 0xa3;
    *(undefined2 *)(this_00 + 0x50) = 0xa9;
    *(undefined2 *)(this_00 + 0x52) = 0x13b;
    *(undefined2 *)(this_00 + 0x56) = 0x121;
    *(undefined2 *)(this_00 + 0x5a) = 0x8c;
    *(undefined2 *)(this_00 + 0x60) = 0xa4;
    *(undefined2 *)(this_00 + 0x5c) = 0x50;
    *(undefined2 *)(this_00 + 0x5e) = 0xdf;
    *(undefined2 *)(this_00 + 0x62) = 0xff;
    *(undefined2 *)(this_00 + 100) = 0xcd;
    local_28 = "default";
    local_38 = 2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::debug();
    QDebug::operator<<((QDebug *)&local_3c,"R82_PHEV_Perfo::R82_PHEV_Perfo()");
    QDebug::~QDebug((QDebug *)&local_3c);
    break;
  default:
    local_38 = 2;
    local_28 = "default";
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::warning();
    this = (QDebug *)QDebug::operator<<((QDebug *)&local_3c,"QObject* getCarline(quint32)");
    puVar5 = (undefined4 *)
             QDebug::operator<<(this,
                                "Index out of bounds, entering default case, index recieved was:");
    QTextStream::operator<<((QTextStream *)*puVar5,param_1);
    if (((QTextStream *)*puVar5)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)*puVar5,' ');
    }
    this_00 = (QObject *)0x0;
    QDebug::~QDebug((QDebug *)&local_3c);
  }
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_40,0x4b9c4);
  QTextStream::operator<<(pQVar2,(QString *)&local_40);
  if (*(int *)local_40 == 0) {
LAB_00028c64:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00028c64;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_3c,0x4b4fc);
  QTextStream::operator<<(pQVar2,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_00028cbc;
    do {
      iVar6 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar6 + -1;
    if (iVar6 + -1 != 0) goto LAB_00028cbc;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_00028cbc:
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  *(int *)(local_4c + 0xc) = *(int *)(local_4c + 0xc) + 1;
  operator<<(aQStack_44,local_48,this_00);
  QDebug::~QDebug(aQStack_44);
  QDebug::~QDebug(local_48);
  QDebug::~QDebug((QDebug *)&local_4c);
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this_00);
  }
  return;
}



//==== getCarlineName @ 0002d13c size=5056

void getCarlineName(QString *param_1,uint param_2)

{
  bool bVar1;
  QTextStream *pQVar2;
  int iVar3;
  QTextStream *local_dc;
  QTextStream *local_d8;
  QArrayData *local_d4;
  QArrayData *local_d0;
  QArrayData *local_cc;
  QArrayData *local_c8;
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
  QArrayData *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  *(undefined4 **)param_1 = &QArrayData::shared_null;
  switch(param_2) {
  case 0:
    QString::fromUtf8_helper((char *)&local_d4,0x4bb90);
    QString::operator=(param_1,(QString *)&local_d4);
    if (*(int *)local_d4 == 0) {
LAB_0002dcac:
      QArrayData::deallocate(local_d4,2,4);
    }
    else if (*(int *)local_d4 != -1) {
      do {
        iVar3 = *(int *)local_d4;
        bVar1 = (bool)hasExclusiveAccess(local_d4);
      } while (!bVar1);
      *(int *)local_d4 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002dcac;
    }
    break;
  case 1:
    QString::fromUtf8_helper((char *)&local_d0,0x4bb9c);
    QString::operator=(param_1,(QString *)&local_d0);
    if (*(int *)local_d0 == 0) {
LAB_0002dc68:
      QArrayData::deallocate(local_d0,2,4);
    }
    else if (*(int *)local_d0 != -1) {
      do {
        iVar3 = *(int *)local_d0;
        bVar1 = (bool)hasExclusiveAccess(local_d0);
      } while (!bVar1);
      *(int *)local_d0 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002dc68;
    }
    break;
  case 2:
    QString::fromUtf8_helper((char *)&local_cc,0x4bba8);
    QString::operator=(param_1,(QString *)&local_cc);
    if (*(int *)local_cc == 0) {
LAB_0002d86c:
      QArrayData::deallocate(local_cc,2,4);
    }
    else if (*(int *)local_cc != -1) {
      do {
        iVar3 = *(int *)local_cc;
        bVar1 = (bool)hasExclusiveAccess(local_cc);
      } while (!bVar1);
      *(int *)local_cc = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d86c;
    }
    break;
  case 3:
    QString::fromUtf8_helper((char *)&local_c8,0x4bbb4);
    QString::operator=(param_1,(QString *)&local_c8);
    if (*(int *)local_c8 == 0) {
LAB_0002d828:
      QArrayData::deallocate(local_c8,2,4);
    }
    else if (*(int *)local_c8 != -1) {
      do {
        iVar3 = *(int *)local_c8;
        bVar1 = (bool)hasExclusiveAccess(local_c8);
      } while (!bVar1);
      *(int *)local_c8 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d828;
    }
    break;
  case 4:
    QString::fromUtf8_helper((char *)&local_c4,0x4bbc0);
    QString::operator=(param_1,(QString *)&local_c4);
    if (*(int *)local_c4 == 0) {
LAB_0002da8c:
      QArrayData::deallocate(local_c4,2,4);
    }
    else if (*(int *)local_c4 != -1) {
      do {
        iVar3 = *(int *)local_c4;
        bVar1 = (bool)hasExclusiveAccess(local_c4);
      } while (!bVar1);
      *(int *)local_c4 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002da8c;
    }
    break;
  case 5:
    QString::fromUtf8_helper((char *)&local_c0,0x4bbcc);
    QString::operator=(param_1,(QString *)&local_c0);
    if (*(int *)local_c0 == 0) {
LAB_0002da48:
      QArrayData::deallocate(local_c0,2,4);
    }
    else if (*(int *)local_c0 != -1) {
      do {
        iVar3 = *(int *)local_c0;
        bVar1 = (bool)hasExclusiveAccess(local_c0);
      } while (!bVar1);
      *(int *)local_c0 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002da48;
    }
    break;
  case 6:
    QString::fromUtf8_helper((char *)&local_bc,0x4bbd8);
    QString::operator=(param_1,(QString *)&local_bc);
    if (*(int *)local_bc == 0) {
LAB_0002d64c:
      QArrayData::deallocate(local_bc,2,4);
    }
    else if (*(int *)local_bc != -1) {
      do {
        iVar3 = *(int *)local_bc;
        bVar1 = (bool)hasExclusiveAccess(local_bc);
      } while (!bVar1);
      *(int *)local_bc = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d64c;
    }
    break;
  case 7:
    QString::fromUtf8_helper((char *)&local_b8,0x4bbdc);
    QString::operator=(param_1,(QString *)&local_b8);
    if (*(int *)local_b8 == 0) {
LAB_0002d608:
      QArrayData::deallocate(local_b8,2,4);
    }
    else if (*(int *)local_b8 != -1) {
      do {
        iVar3 = *(int *)local_b8;
        bVar1 = (bool)hasExclusiveAccess(local_b8);
      } while (!bVar1);
      *(int *)local_b8 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d608;
    }
    break;
  case 8:
    QString::fromUtf8_helper((char *)&local_b4,0x4bbe0);
    QString::operator=(param_1,(QString *)&local_b4);
    if (*(int *)local_b4 == 0) {
LAB_0002db9c:
      QArrayData::deallocate(local_b4,2,4);
    }
    else if (*(int *)local_b4 != -1) {
      do {
        iVar3 = *(int *)local_b4;
        bVar1 = (bool)hasExclusiveAccess(local_b4);
      } while (!bVar1);
      *(int *)local_b4 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002db9c;
    }
    break;
  case 9:
    QString::fromUtf8_helper((char *)&local_b0,0x4bbe4);
    QString::operator=(param_1,(QString *)&local_b0);
    if (*(int *)local_b0 == 0) {
LAB_0002db58:
      QArrayData::deallocate(local_b0,2,4);
    }
    else if (*(int *)local_b0 != -1) {
      do {
        iVar3 = *(int *)local_b0;
        bVar1 = (bool)hasExclusiveAccess(local_b0);
      } while (!bVar1);
      *(int *)local_b0 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002db58;
    }
    break;
  case 10:
    QString::fromUtf8_helper((char *)&local_ac,0x4bbe8);
    QString::operator=(param_1,(QString *)&local_ac);
    if (*(int *)local_ac == 0) {
LAB_0002d75c:
      QArrayData::deallocate(local_ac,2,4);
    }
    else if (*(int *)local_ac != -1) {
      do {
        iVar3 = *(int *)local_ac;
        bVar1 = (bool)hasExclusiveAccess(local_ac);
      } while (!bVar1);
      *(int *)local_ac = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d75c;
    }
    break;
  case 0xb:
    QString::fromUtf8_helper((char *)&local_a8,0x4bbec);
    QString::operator=(param_1,(QString *)&local_a8);
    if (*(int *)local_a8 == 0) {
LAB_0002d718:
      QArrayData::deallocate(local_a8,2,4);
    }
    else if (*(int *)local_a8 != -1) {
      do {
        iVar3 = *(int *)local_a8;
        bVar1 = (bool)hasExclusiveAccess(local_a8);
      } while (!bVar1);
      *(int *)local_a8 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d718;
    }
    break;
  case 0xc:
    QString::fromUtf8_helper((char *)&local_a4,0x4bbf4);
    QString::operator=(param_1,(QString *)&local_a4);
    if (*(int *)local_a4 == 0) {
LAB_0002d97c:
      QArrayData::deallocate(local_a4,2,4);
    }
    else if (*(int *)local_a4 != -1) {
      do {
        iVar3 = *(int *)local_a4;
        bVar1 = (bool)hasExclusiveAccess(local_a4);
      } while (!bVar1);
      *(int *)local_a4 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d97c;
    }
    break;
  case 0xd:
    QString::fromUtf8_helper((char *)&local_a0,0x4bbfc);
    QString::operator=(param_1,(QString *)&local_a0);
    if (*(int *)local_a0 == 0) {
LAB_0002d938:
      QArrayData::deallocate(local_a0,2,4);
    }
    else if (*(int *)local_a0 != -1) {
      do {
        iVar3 = *(int *)local_a0;
        bVar1 = (bool)hasExclusiveAccess(local_a0);
      } while (!bVar1);
      *(int *)local_a0 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d938;
    }
    break;
  case 0xe:
    QString::fromUtf8_helper((char *)&local_9c,0x4bc04);
    QString::operator=(param_1,(QString *)&local_9c);
    if (*(int *)local_9c == 0) {
LAB_0002d53c:
      QArrayData::deallocate(local_9c,2,4);
    }
    else if (*(int *)local_9c != -1) {
      do {
        iVar3 = *(int *)local_9c;
        bVar1 = (bool)hasExclusiveAccess(local_9c);
      } while (!bVar1);
      *(int *)local_9c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d53c;
    }
    break;
  case 0xf:
    QString::fromUtf8_helper((char *)&local_98,0x4bc18);
    QString::operator=(param_1,(QString *)&local_98);
    if (*(int *)local_98 == 0) {
LAB_0002d4f8:
      QArrayData::deallocate(local_98,2,4);
    }
    else if (*(int *)local_98 != -1) {
      do {
        iVar3 = *(int *)local_98;
        bVar1 = (bool)hasExclusiveAccess(local_98);
      } while (!bVar1);
      *(int *)local_98 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d4f8;
    }
    break;
  case 0x10:
    QString::fromUtf8_helper((char *)&local_94,0x4bc2c);
    QString::operator=(param_1,(QString *)&local_94);
    if (*(int *)local_94 == 0) {
LAB_0002dc24:
      QArrayData::deallocate(local_94,2,4);
    }
    else if (*(int *)local_94 != -1) {
      do {
        iVar3 = *(int *)local_94;
        bVar1 = (bool)hasExclusiveAccess(local_94);
      } while (!bVar1);
      *(int *)local_94 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002dc24;
    }
    break;
  case 0x11:
    QString::fromUtf8_helper((char *)&local_90,0x4bc38);
    QString::operator=(param_1,(QString *)&local_90);
    if (*(int *)local_90 == 0) {
LAB_0002dbe0:
      QArrayData::deallocate(local_90,2,4);
    }
    else if (*(int *)local_90 != -1) {
      do {
        iVar3 = *(int *)local_90;
        bVar1 = (bool)hasExclusiveAccess(local_90);
      } while (!bVar1);
      *(int *)local_90 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002dbe0;
    }
    break;
  case 0x12:
    QString::fromUtf8_helper((char *)&local_8c,0x4bc44);
    QString::operator=(param_1,(QString *)&local_8c);
    if (*(int *)local_8c == 0) {
LAB_0002d7e4:
      QArrayData::deallocate(local_8c,2,4);
    }
    else if (*(int *)local_8c != -1) {
      do {
        iVar3 = *(int *)local_8c;
        bVar1 = (bool)hasExclusiveAccess(local_8c);
      } while (!bVar1);
      *(int *)local_8c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d7e4;
    }
    break;
  case 0x13:
    QString::fromUtf8_helper((char *)&local_88,0x4bc50);
    QString::operator=(param_1,(QString *)&local_88);
    if (*(int *)local_88 == 0) {
LAB_0002d7a0:
      QArrayData::deallocate(local_88,2,4);
    }
    else if (*(int *)local_88 != -1) {
      do {
        iVar3 = *(int *)local_88;
        bVar1 = (bool)hasExclusiveAccess(local_88);
      } while (!bVar1);
      *(int *)local_88 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d7a0;
    }
    break;
  case 0x14:
    QString::fromUtf8_helper((char *)&local_84,0x4bc5c);
    QString::operator=(param_1,(QString *)&local_84);
    if (*(int *)local_84 == 0) {
LAB_0002da04:
      QArrayData::deallocate(local_84,2,4);
    }
    else if (*(int *)local_84 != -1) {
      do {
        iVar3 = *(int *)local_84;
        bVar1 = (bool)hasExclusiveAccess(local_84);
      } while (!bVar1);
      *(int *)local_84 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002da04;
    }
    break;
  case 0x15:
    QString::fromUtf8_helper((char *)&local_80,0x4bc60);
    QString::operator=(param_1,(QString *)&local_80);
    if (*(int *)local_80 == 0) {
LAB_0002d9c0:
      QArrayData::deallocate(local_80,2,4);
    }
    else if (*(int *)local_80 != -1) {
      do {
        iVar3 = *(int *)local_80;
        bVar1 = (bool)hasExclusiveAccess(local_80);
      } while (!bVar1);
      *(int *)local_80 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d9c0;
    }
    break;
  case 0x16:
    QString::fromUtf8_helper((char *)&local_7c,0x4bc64);
    QString::operator=(param_1,(QString *)&local_7c);
    if (*(int *)local_7c == 0) {
LAB_0002d5c4:
      QArrayData::deallocate(local_7c,2,4);
    }
    else if (*(int *)local_7c != -1) {
      do {
        iVar3 = *(int *)local_7c;
        bVar1 = (bool)hasExclusiveAccess(local_7c);
      } while (!bVar1);
      *(int *)local_7c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d5c4;
    }
    break;
  case 0x17:
    QString::fromUtf8_helper((char *)&local_78,0x4bc68);
    QString::operator=(param_1,(QString *)&local_78);
    if (*(int *)local_78 == 0) {
LAB_0002d580:
      QArrayData::deallocate(local_78,2,4);
    }
    else if (*(int *)local_78 != -1) {
      do {
        iVar3 = *(int *)local_78;
        bVar1 = (bool)hasExclusiveAccess(local_78);
      } while (!bVar1);
      *(int *)local_78 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d580;
    }
    break;
  case 0x18:
    QString::fromUtf8_helper((char *)&local_74,0x4bc6c);
    QString::operator=(param_1,(QString *)&local_74);
    if (*(int *)local_74 == 0) {
LAB_0002db14:
      QArrayData::deallocate(local_74,2,4);
    }
    else if (*(int *)local_74 != -1) {
      do {
        iVar3 = *(int *)local_74;
        bVar1 = (bool)hasExclusiveAccess(local_74);
      } while (!bVar1);
      *(int *)local_74 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002db14;
    }
    break;
  case 0x19:
    QString::fromUtf8_helper((char *)&local_70,0x4bc78);
    QString::operator=(param_1,(QString *)&local_70);
    if (*(int *)local_70 == 0) {
LAB_0002dad0:
      QArrayData::deallocate(local_70,2,4);
    }
    else if (*(int *)local_70 != -1) {
      do {
        iVar3 = *(int *)local_70;
        bVar1 = (bool)hasExclusiveAccess(local_70);
      } while (!bVar1);
      *(int *)local_70 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002dad0;
    }
    break;
  case 0x1a:
    QString::fromUtf8_helper((char *)&local_6c,0x4bc84);
    QString::operator=(param_1,(QString *)&local_6c);
    if (*(int *)local_6c == 0) {
LAB_0002d6d4:
      QArrayData::deallocate(local_6c,2,4);
    }
    else if (*(int *)local_6c != -1) {
      do {
        iVar3 = *(int *)local_6c;
        bVar1 = (bool)hasExclusiveAccess(local_6c);
      } while (!bVar1);
      *(int *)local_6c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d6d4;
    }
    break;
  case 0x1b:
    QString::fromUtf8_helper((char *)&local_68,0x4bc90);
    QString::operator=(param_1,(QString *)&local_68);
    if (*(int *)local_68 == 0) {
LAB_0002d690:
      QArrayData::deallocate(local_68,2,4);
    }
    else if (*(int *)local_68 != -1) {
      do {
        iVar3 = *(int *)local_68;
        bVar1 = (bool)hasExclusiveAccess(local_68);
      } while (!bVar1);
      *(int *)local_68 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d690;
    }
    break;
  case 0x1c:
    QString::fromUtf8_helper((char *)&local_64,0x4bc9c);
    QString::operator=(param_1,(QString *)&local_64);
    if (*(int *)local_64 == 0) {
LAB_0002d8f4:
      QArrayData::deallocate(local_64,2,4);
    }
    else if (*(int *)local_64 != -1) {
      do {
        iVar3 = *(int *)local_64;
        bVar1 = (bool)hasExclusiveAccess(local_64);
      } while (!bVar1);
      *(int *)local_64 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d8f4;
    }
    break;
  case 0x1d:
    QString::fromUtf8_helper((char *)&local_60,0x4bca8);
    QString::operator=(param_1,(QString *)&local_60);
    if (*(int *)local_60 == 0) {
LAB_0002d8b0:
      QArrayData::deallocate(local_60,2,4);
    }
    else if (*(int *)local_60 != -1) {
      do {
        iVar3 = *(int *)local_60;
        bVar1 = (bool)hasExclusiveAccess(local_60);
      } while (!bVar1);
      *(int *)local_60 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d8b0;
    }
    break;
  case 0x1e:
    QString::fromUtf8_helper((char *)&local_5c,0x4bcb4);
    QString::operator=(param_1,(QString *)&local_5c);
    if (*(int *)local_5c == 0) {
LAB_0002d4b4:
      QArrayData::deallocate(local_5c,2,4);
    }
    else if (*(int *)local_5c != -1) {
      do {
        iVar3 = *(int *)local_5c;
        bVar1 = (bool)hasExclusiveAccess(local_5c);
      } while (!bVar1);
      *(int *)local_5c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d4b4;
    }
    break;
  case 0x1f:
    QString::fromUtf8_helper((char *)&local_58,0x4bcbc);
    QString::operator=(param_1,(QString *)&local_58);
    if (*(int *)local_58 == 0) {
LAB_0002d470:
      QArrayData::deallocate(local_58,2,4);
    }
    else if (*(int *)local_58 != -1) {
      do {
        iVar3 = *(int *)local_58;
        bVar1 = (bool)hasExclusiveAccess(local_58);
      } while (!bVar1);
      *(int *)local_58 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d470;
    }
    break;
  case 0x20:
    QString::fromUtf8_helper((char *)&local_54,0x4bcc4);
    QString::operator=(param_1,(QString *)&local_54);
    if (*(int *)local_54 == 0) {
LAB_0002d42c:
      QArrayData::deallocate(local_54,2,4);
    }
    else if (*(int *)local_54 != -1) {
      do {
        iVar3 = *(int *)local_54;
        bVar1 = (bool)hasExclusiveAccess(local_54);
      } while (!bVar1);
      *(int *)local_54 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d42c;
    }
    break;
  case 0x21:
    QString::fromUtf8_helper((char *)&local_50,0x4bcd0);
    QString::operator=(param_1,(QString *)&local_50);
    if (*(int *)local_50 == 0) {
LAB_0002d3e8:
      QArrayData::deallocate(local_50,2,4);
    }
    else if (*(int *)local_50 != -1) {
      do {
        iVar3 = *(int *)local_50;
        bVar1 = (bool)hasExclusiveAccess(local_50);
      } while (!bVar1);
      *(int *)local_50 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d3e8;
    }
    break;
  case 0x22:
    QString::fromUtf8_helper((char *)&local_4c,0x4bcdc);
    QString::operator=(param_1,(QString *)&local_4c);
    if (*(int *)local_4c == 0) {
LAB_0002d3a4:
      QArrayData::deallocate(local_4c,2,4);
    }
    else if (*(int *)local_4c != -1) {
      do {
        iVar3 = *(int *)local_4c;
        bVar1 = (bool)hasExclusiveAccess(local_4c);
      } while (!bVar1);
      *(int *)local_4c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d3a4;
    }
    break;
  case 0x23:
    QString::fromUtf8_helper((char *)&local_38,0x4bcec);
    QString::operator=(param_1,(QString *)&local_38);
    if (*(int *)local_38 == 0) {
LAB_0002d23c:
      QArrayData::deallocate(local_38,2,4);
    }
    else if (*(int *)local_38 != -1) {
      do {
        iVar3 = *(int *)local_38;
        bVar1 = (bool)hasExclusiveAccess(local_38);
      } while (!bVar1);
      *(int *)local_38 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d23c;
    }
    break;
  default:
    local_28 = "default";
    local_38 = (QArrayData *)0x2;
    local_34 = 0;
    local_30 = 0;
    local_2c = 0;
    QMessageLogger::warning();
    pQVar2 = local_dc;
    QString::fromUtf8_helper((char *)&local_48,0x4b9e4);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0002ddb0:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar3 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002ddb0;
    }
    if (local_dc[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_dc,' ');
    }
    pQVar2 = local_dc;
    QString::fromUtf8_helper((char *)&local_44,0x4b4bc);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0002de00:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar3 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002de00;
    }
    if (local_dc[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_dc,' ');
    }
    QTextStream::operator<<(local_dc,param_2);
    if (local_dc[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_dc,' ');
    }
    QDebug::~QDebug((QDebug *)&local_dc);
  }
  local_28 = "default";
  local_38 = (QArrayData *)0x2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  pQVar2 = local_d8;
  QString::fromUtf8_helper((char *)&local_40,0x4b9e4);
  QTextStream::operator<<(pQVar2,(QString *)&local_40);
  if (*(int *)local_40 == 0) {
LAB_0002d2b8:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002d2b8;
  }
  if (local_d8[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_d8,' ');
  }
  pQVar2 = local_d8;
  QString::fromUtf8_helper((char *)&local_3c,0x4b4fc);
  QTextStream::operator<<(pQVar2,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_0002d314;
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0002d314;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_0002d314:
  if (local_d8[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_d8,' ');
  }
  QDebug::putString((QChar *)&local_d8,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (local_d8[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_d8,' ');
  }
  QDebug::~QDebug((QDebug *)&local_d8);
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== operator<< @ 0002e7b4 size=216

/* QDebug::TEMPNAMEPLACEHOLDERVALUE(char const*) */

void __thiscall QDebug::operator<<(QDebug *this,char *param_1)

{
  bool bVar1;
  int iVar2;
  QTextStream *this_00;
  QArrayData *local_20;
  int local_1c;
  
  this_00 = *(QTextStream **)this;
  local_1c = __stack_chk_guard;
  if (param_1 != (char *)0x0) {
    strlen(param_1);
  }
  QString::fromUtf8_helper((char *)&local_20,(int)param_1);
  QTextStream::operator<<(this_00,(QString *)&local_20);
  if (*(int *)local_20 != 0) {
    if (*(int *)local_20 == -1) goto LAB_0002e828;
    do {
      iVar2 = *(int *)local_20;
      bVar1 = (bool)hasExclusiveAccess(local_20);
    } while (!bVar1);
    *(int *)local_20 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_0002e828;
  }
  QArrayData::deallocate(local_20,2,4);
LAB_0002e828:
  if ((*(QTextStream **)this)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(*(QTextStream **)this,' ');
  }
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== qInitResources_QmlFiles @ 0002e8a0 size=108

/* WARNING: Unknown calling convention -- yet parameter storage is locked */
/* qInitResources_QmlFiles() */

void qInitResources_QmlFiles(void)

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



//==== qCleanupResources_QmlFiles @ 0002e920 size=108

/* WARNING: Unknown calling convention -- yet parameter storage is locked */
/* qCleanupResources_QmlFiles() */

void qCleanupResources_QmlFiles(void)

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



//==== metaObject @ 0002e9f0 size=112

/* WARNING: Removing unreachable block (ram,0x0002ea5c) */
/* A91::metaObject() const */

void __thiscall A91::metaObject(A91 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0002ea6c size=428

/* A91::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void A91::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0002ec20 size=148

/* A91::qt_metacast(char const*) */

void __thiscall A91::qt_metacast(A91 *this,char *param_1)

{
  int iVar1;
  A91 *pAVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (A91 *)0x0;
  }
  else {
    pAVar2 = (A91 *)strcmp(param_1,"A91");
    if (pAVar2 != (A91 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0002ecb0;
    }
  }
  pAVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0002ecb0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pAVar2);
}



//==== qt_metacall @ 0002ecc0 size=180

/* A91::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall A91::qt_metacall(A91 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~A91 @ 0002ed7c size=168

/* A91::~A91() */

void __thiscall A91::~A91(A91 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e64a8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0002edd0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002edd0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0002edd0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~A91 @ 0002ee3c size=172

/* A91::~A91() */

void __thiscall A91::~A91(A91 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e64a8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0002ee8c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002ee8c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0002ee8c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0002ef00 size=112

/* WARNING: Removing unreachable block (ram,0x0002ef6c) */
/* A94::metaObject() const */

void __thiscall A94::metaObject(A94 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0002ef7c size=428

/* A94::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void A94::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0002f130 size=148

/* A94::qt_metacast(char const*) */

void __thiscall A94::qt_metacast(A94 *this,char *param_1)

{
  int iVar1;
  A94 *pAVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (A94 *)0x0;
  }
  else {
    pAVar2 = (A94 *)strcmp(param_1,"A94");
    if (pAVar2 != (A94 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0002f1c0;
    }
  }
  pAVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0002f1c0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pAVar2);
}



//==== qt_metacall @ 0002f1d0 size=180

/* A94::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall A94::qt_metacall(A94 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~A94 @ 0002f28c size=168

/* A94::~A94() */

void __thiscall A94::~A94(A94 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6508;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0002f2e0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002f2e0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0002f2e0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~A94 @ 0002f34c size=172

/* A94::~A94() */

void __thiscall A94::~A94(A94 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6508;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0002f39c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002f39c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0002f39c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0002f410 size=112

/* WARNING: Removing unreachable block (ram,0x0002f47c) */
/* ambiance_BOOST_name::metaObject() const */

void __thiscall ambiance_BOOST_name::metaObject(ambiance_BOOST_name *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0002f48c size=4748

/* WARNING: Removing unreachable block (ram,0x000305d8) */
/* WARNING: Removing unreachable block (ram,0x000305d4) */
/* WARNING: Removing unreachable block (ram,0x000305f0) */
/* WARNING: Removing unreachable block (ram,0x000305f8) */
/* WARNING: Removing unreachable block (ram,0x000305e8) */
/* WARNING: Removing unreachable block (ram,0x000305e4) */
/* WARNING: Removing unreachable block (ram,0x00030604) */
/* WARNING: Removing unreachable block (ram,0x000305c8) */
/* WARNING: Removing unreachable block (ram,0x00030600) */
/* WARNING: Removing unreachable block (ram,0x000305cc) */
/* WARNING: Removing unreachable block (ram,0x000306a0) */
/* WARNING: Removing unreachable block (ram,0x000306a8) */
/* WARNING: Removing unreachable block (ram,0x000306b0) */
/* WARNING: Removing unreachable block (ram,0x000306b8) */
/* WARNING: Removing unreachable block (ram,0x000306c0) */
/* WARNING: Removing unreachable block (ram,0x000306c8) */
/* WARNING: Removing unreachable block (ram,0x000306d0) */
/* WARNING: Removing unreachable block (ram,0x000306d8) */
/* WARNING: Removing unreachable block (ram,0x000306e0) */
/* WARNING: Removing unreachable block (ram,0x000306e8) */
/* WARNING: Removing unreachable block (ram,0x000306f0) */
/* WARNING: Removing unreachable block (ram,0x000306f8) */
/* WARNING: Removing unreachable block (ram,0x00030700) */
/* WARNING: Removing unreachable block (ram,0x00030708) */
/* WARNING: Removing unreachable block (ram,0x00030710) */
/* WARNING: Removing unreachable block (ram,0x00030718) */
/* WARNING: Removing unreachable block (ram,0x00030660) */
/* WARNING: Removing unreachable block (ram,0x00030668) */
/* WARNING: Removing unreachable block (ram,0x00030670) */
/* WARNING: Removing unreachable block (ram,0x00030678) */
/* WARNING: Removing unreachable block (ram,0x00030680) */
/* WARNING: Removing unreachable block (ram,0x00030688) */
/* WARNING: Removing unreachable block (ram,0x00030690) */
/* WARNING: Removing unreachable block (ram,0x00030698) */
/* WARNING: Removing unreachable block (ram,0x00030640) */
/* WARNING: Removing unreachable block (ram,0x00030648) */
/* WARNING: Removing unreachable block (ram,0x00030650) */
/* WARNING: Removing unreachable block (ram,0x00030658) */
/* WARNING: Removing unreachable block (ram,0x00030630) */
/* WARNING: Removing unreachable block (ram,0x00030638) */
/* WARNING: Removing unreachable block (ram,0x00030628) */
/* WARNING: Removing unreachable block (ram,0x00030624) */
/* WARNING: Removing unreachable block (ram,0x0003061c) */
/* WARNING: Removing unreachable block (ram,0x0003062c) */
/* WARNING: Removing unreachable block (ram,0x0003063c) */
/* WARNING: Removing unreachable block (ram,0x00030634) */
/* WARNING: Removing unreachable block (ram,0x0003065c) */
/* WARNING: Removing unreachable block (ram,0x00030654) */
/* WARNING: Removing unreachable block (ram,0x0003064c) */
/* WARNING: Removing unreachable block (ram,0x00030644) */
/* WARNING: Removing unreachable block (ram,0x0003069c) */
/* WARNING: Removing unreachable block (ram,0x00030694) */
/* WARNING: Removing unreachable block (ram,0x0003068c) */
/* WARNING: Removing unreachable block (ram,0x00030684) */
/* WARNING: Removing unreachable block (ram,0x0003067c) */
/* WARNING: Removing unreachable block (ram,0x00030674) */
/* WARNING: Removing unreachable block (ram,0x0003066c) */
/* WARNING: Removing unreachable block (ram,0x00030664) */
/* WARNING: Removing unreachable block (ram,0x0003071c) */
/* WARNING: Removing unreachable block (ram,0x00030714) */
/* WARNING: Removing unreachable block (ram,0x0003070c) */
/* WARNING: Removing unreachable block (ram,0x00030704) */
/* WARNING: Removing unreachable block (ram,0x000306fc) */
/* WARNING: Removing unreachable block (ram,0x000306f4) */
/* WARNING: Removing unreachable block (ram,0x000306ec) */
/* WARNING: Removing unreachable block (ram,0x000306e4) */
/* WARNING: Removing unreachable block (ram,0x000306dc) */
/* WARNING: Removing unreachable block (ram,0x000306d4) */
/* WARNING: Removing unreachable block (ram,0x000306cc) */
/* WARNING: Removing unreachable block (ram,0x000306c4) */
/* WARNING: Removing unreachable block (ram,0x000306bc) */
/* WARNING: Removing unreachable block (ram,0x000306b4) */
/* WARNING: Removing unreachable block (ram,0x000306ac) */
/* WARNING: Removing unreachable block (ram,0x000306a4) */
/* WARNING: Removing unreachable block (ram,0x00030620) */
/* WARNING: Removing unreachable block (ram,0x00030610) */
/* WARNING: Removing unreachable block (ram,0x0003060c) */
/* WARNING: Removing unreachable block (ram,0x00030614) */
/* WARNING: Removing unreachable block (ram,0x00030608) */
/* WARNING: Removing unreachable block (ram,0x000305ec) */
/* WARNING: Removing unreachable block (ram,0x000305fc) */
/* WARNING: Removing unreachable block (ram,0x000305f4) */
/* WARNING: Removing unreachable block (ram,0x000305e0) */
/* WARNING: Removing unreachable block (ram,0x000305dc) */
/* WARNING: Removing unreachable block (ram,0x000305d0) */
/* WARNING: Removing unreachable block (ram,0x00030618) */
/* ambiance_BOOST_name::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void ambiance_BOOST_name::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  QColor *pQVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_2 != 1) goto switchD_0002f4d8_default;
  this = (QString *)*param_4;
  switch(param_3) {
  case 0:
    QString::operator=(this,(QString *)(param_1 + 8));
    return;
  case 1:
    QString::operator=(this,(QString *)(param_1 + 0xc));
    return;
  case 2:
    QString::operator=(this,(QString *)(param_1 + 0x10));
    return;
  case 3:
    QString::operator=(this,(QString *)(param_1 + 0x14));
    return;
  case 4:
    QString::operator=(this,(QString *)(param_1 + 0x18));
    return;
  case 5:
    QString::operator=(this,(QString *)(param_1 + 0x1c));
    return;
  case 6:
    QString::operator=(this,(QString *)(param_1 + 0x20));
    return;
  case 7:
    QString::operator=(this,(QString *)(param_1 + 0x24));
    return;
  case 8:
    QString::operator=(this,(QString *)(param_1 + 0x28));
    return;
  case 9:
    QString::operator=(this,(QString *)(param_1 + 0x2c));
    return;
  case 10:
    QString::operator=(this,(QString *)(param_1 + 0x30));
    return;
  case 0xb:
    QString::operator=(this,(QString *)(param_1 + 0x34));
    return;
  case 0xc:
    QString::operator=(this,(QString *)(param_1 + 0x38));
    return;
  case 0xd:
    QString::operator=(this,(QString *)(param_1 + 0x3c));
    return;
  case 0xe:
    QString::operator=(this,(QString *)(param_1 + 0x40));
    return;
  case 0xf:
    QString::operator=(this,(QString *)(param_1 + 0x44));
    return;
  case 0x10:
    QString::operator=(this,(QString *)(param_1 + 0x48));
    return;
  case 0x11:
    QString::operator=(this,(QString *)(param_1 + 0x4c));
    return;
  case 0x12:
    QString::operator=(this,(QString *)(param_1 + 0x50));
    return;
  case 0x13:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
    break;
  case 0x14:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
    break;
  case 0x15:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
    break;
  case 0x16:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
    break;
  case 0x17:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
    break;
  case 0x18:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
    break;
  case 0x19:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
    break;
  case 0x1a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
    break;
  case 0x1b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    break;
  case 0x1c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x66);
    break;
  case 0x1d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x68);
    break;
  case 0x1e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6a);
    break;
  case 0x1f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6c);
    break;
  case 0x20:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6e);
    break;
  case 0x21:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x70);
    break;
  case 0x22:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x72);
    break;
  case 0x23:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x74);
    break;
  case 0x24:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x76);
    break;
  case 0x25:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x78);
    break;
  case 0x26:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7a);
    break;
  case 0x27:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7c);
    break;
  case 0x28:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7e);
    break;
  case 0x29:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x80);
    break;
  case 0x2a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x82);
    break;
  case 0x2b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x84);
    break;
  case 0x2c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x86);
    break;
  case 0x2d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x88);
    break;
  case 0x2e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8a);
    break;
  case 0x2f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8c);
    break;
  case 0x30:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8e);
    break;
  case 0x31:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x90);
    break;
  case 0x32:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x92);
    break;
  case 0x33:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x94);
    break;
  case 0x34:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x96);
    break;
  case 0x35:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x98);
    break;
  case 0x36:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9a);
    break;
  case 0x37:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9c);
    break;
  case 0x38:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9e);
    break;
  case 0x39:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa0);
    break;
  case 0x3a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa2);
    break;
  case 0x3b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa4);
    break;
  case 0x3c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa6);
    break;
  case 0x3d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa8);
    break;
  case 0x3e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xaa);
    break;
  case 0x3f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xac);
    break;
  case 0x40:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xae);
    break;
  case 0x41:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb0);
    break;
  case 0x42:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb2);
    break;
  case 0x43:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb4);
    break;
  case 0x44:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb6);
    break;
  case 0x45:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb8);
    break;
  case 0x46:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xba);
    break;
  case 0x47:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbc);
    break;
  case 0x48:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbe);
    break;
  case 0x49:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc0);
    break;
  case 0x4a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc2);
    break;
  case 0x4b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc4);
    break;
  case 0x4c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc6);
    break;
  case 0x4d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 200);
    break;
  case 0x4e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xca);
    break;
  case 0x4f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xcc);
    break;
  case 0x50:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xce);
    break;
  case 0x51:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd0);
    break;
  case 0x52:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd2);
    break;
  case 0x53:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd4);
    break;
  case 0x54:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd6);
    break;
  case 0x55:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd8);
    break;
  case 0x56:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xda);
    break;
  case 0x57:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xdc);
    break;
  case 0x58:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xde);
    break;
  case 0x59:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe0);
    break;
  case 0x5a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe2);
    break;
  case 0x5b:
    pQVar2 = (QColor *)(param_1 + 0xe4);
    goto LAB_0001bbfc;
  case 0x5c:
    pQVar2 = (QColor *)(param_1 + 0xf4);
    goto LAB_0001bbfc;
  case 0x5d:
    pQVar2 = (QColor *)(param_1 + 0x104);
    goto LAB_0001bbfc;
  case 0x5e:
    pQVar2 = (QColor *)(param_1 + 0x114);
    goto LAB_0001bbfc;
  case 0x5f:
    pQVar2 = (QColor *)(param_1 + 0x124);
    goto LAB_0001bbfc;
  case 0x60:
    pQVar2 = (QColor *)(param_1 + 0x134);
    goto LAB_0001bbfc;
  case 0x61:
    pQVar2 = (QColor *)(param_1 + 0x144);
    goto LAB_0001bbfc;
  case 0x62:
    pQVar2 = (QColor *)(param_1 + 0x154);
    goto LAB_0001bbfc;
  case 99:
    pQVar2 = (QColor *)(param_1 + 0x164);
    goto LAB_0001bbfc;
  case 100:
    pQVar2 = (QColor *)(param_1 + 0x174);
    goto LAB_0001bbfc;
  case 0x65:
    pQVar2 = (QColor *)(param_1 + 0x184);
    goto LAB_0001bbfc;
  case 0x66:
    pQVar2 = (QColor *)(param_1 + 0x194);
    goto LAB_0001bbfc;
  case 0x67:
    pQVar2 = (QColor *)(param_1 + 0x1a4);
    goto LAB_0001bbfc;
  case 0x68:
    pQVar2 = (QColor *)(param_1 + 0x1b4);
    goto LAB_0001bbfc;
  case 0x69:
    pQVar2 = (QColor *)(param_1 + 0x1c4);
    goto LAB_0001bbfc;
  case 0x6a:
    pQVar2 = (QColor *)(param_1 + 0x1d4);
    goto LAB_0001bbfc;
  case 0x6b:
    pQVar2 = (QColor *)(param_1 + 0x1e4);
    goto LAB_0001bbfc;
  case 0x6c:
    pQVar2 = (QColor *)(param_1 + 500);
    goto LAB_0001bbfc;
  case 0x6d:
    pQVar2 = (QColor *)(param_1 + 0x204);
    goto LAB_0001bbfc;
  case 0x6e:
    pQVar2 = (QColor *)(param_1 + 0x214);
    goto LAB_0001bbfc;
  case 0x6f:
    pQVar2 = (QColor *)(param_1 + 0x224);
    goto LAB_0001bbfc;
  case 0x70:
    pQVar2 = (QColor *)(param_1 + 0x234);
    goto LAB_0001bbfc;
  case 0x71:
    pQVar2 = (QColor *)(param_1 + 0x244);
    goto LAB_0001bbfc;
  case 0x72:
    pQVar2 = (QColor *)(param_1 + 0x254);
    goto LAB_0001bbfc;
  case 0x73:
    pQVar2 = (QColor *)(param_1 + 0x264);
    goto LAB_0001bbfc;
  case 0x74:
    pQVar2 = (QColor *)(param_1 + 0x274);
    goto LAB_0001bbfc;
  case 0x75:
    pQVar2 = (QColor *)(param_1 + 0x284);
    goto LAB_0001bbfc;
  case 0x76:
    pQVar2 = (QColor *)(param_1 + 0x294);
    goto LAB_0001bbfc;
  case 0x77:
    pQVar2 = (QColor *)(param_1 + 0x2a4);
    goto LAB_0001bbfc;
  case 0x78:
    pQVar2 = (QColor *)(param_1 + 0x2b4);
    goto LAB_0001bbfc;
  case 0x79:
    pQVar2 = (QColor *)(param_1 + 0x2c4);
    goto LAB_0001bbfc;
  case 0x7a:
    pQVar2 = (QColor *)(param_1 + 0x2d4);
    goto LAB_0001bbfc;
  case 0x7b:
    pQVar2 = (QColor *)(param_1 + 0x2e4);
    goto LAB_0001bbfc;
  case 0x7c:
    pQVar2 = (QColor *)(param_1 + 0x2f4);
    goto LAB_0001bbfc;
  case 0x7d:
    pQVar2 = (QColor *)(param_1 + 0x304);
    goto LAB_0001bbfc;
  case 0x7e:
    pQVar2 = (QColor *)(param_1 + 0x314);
    goto LAB_0001bbfc;
  case 0x7f:
    pQVar2 = (QColor *)(param_1 + 0x324);
    goto LAB_0001bbfc;
  case 0x80:
    pQVar2 = (QColor *)(param_1 + 0x334);
    goto LAB_0001bbfc;
  case 0x81:
    pQVar2 = (QColor *)(param_1 + 0x344);
    goto LAB_0001bbfc;
  case 0x82:
    pQVar2 = (QColor *)(param_1 + 0x354);
    goto LAB_0001bbfc;
  case 0x83:
    pQVar2 = (QColor *)(param_1 + 0x364);
    goto LAB_0001bbfc;
  case 0x84:
    pQVar2 = (QColor *)(param_1 + 0x374);
    goto LAB_0001bbfc;
  case 0x85:
    pQVar2 = (QColor *)(param_1 + 900);
    goto LAB_0001bbfc;
  case 0x86:
    pQVar2 = (QColor *)(param_1 + 0x394);
    goto LAB_0001bbfc;
  case 0x87:
    pQVar2 = (QColor *)(param_1 + 0x3a4);
    goto LAB_0001bbfc;
  case 0x88:
    pQVar2 = (QColor *)(param_1 + 0x3b4);
    goto LAB_0001bbfc;
  case 0x89:
    pQVar2 = (QColor *)(param_1 + 0x3c4);
    goto LAB_0001bbfc;
  case 0x8a:
    pQVar2 = (QColor *)(param_1 + 0x3d4);
    goto LAB_0001bbfc;
  case 0x8b:
    pQVar2 = (QColor *)(param_1 + 0x3e4);
    goto LAB_0001bbfc;
  case 0x8c:
    pQVar2 = (QColor *)(param_1 + 0x3f4);
    goto LAB_0001bbfc;
  case 0x8d:
    pQVar2 = (QColor *)(param_1 + 0x404);
    goto LAB_0001bbfc;
  case 0x8e:
    pQVar2 = (QColor *)(param_1 + 0x414);
    goto LAB_0001bbfc;
  case 0x8f:
    pQVar2 = (QColor *)(param_1 + 0x424);
    goto LAB_0001bbfc;
  case 0x90:
    pQVar2 = (QColor *)(param_1 + 0x434);
    goto LAB_0001bbfc;
  case 0x91:
    pQVar2 = (QColor *)(param_1 + 0x444);
    goto LAB_0001bbfc;
  case 0x92:
    pQVar2 = (QColor *)(param_1 + 0x454);
    goto LAB_0001bbfc;
  case 0x93:
    pQVar2 = (QColor *)(param_1 + 0x464);
    goto LAB_0001bbfc;
  case 0x94:
    pQVar2 = (QColor *)(param_1 + 0x474);
    goto LAB_0001bbfc;
  case 0x95:
    pQVar2 = (QColor *)(param_1 + 0x484);
    goto LAB_0001bbfc;
  case 0x96:
    pQVar2 = (QColor *)(param_1 + 0x494);
    goto LAB_0001bbfc;
  case 0x97:
    pQVar2 = (QColor *)(param_1 + 0x4a4);
    goto LAB_0001bbfc;
  case 0x98:
    pQVar2 = (QColor *)(param_1 + 0x4b4);
    goto LAB_0001bbfc;
  case 0x99:
    pQVar2 = (QColor *)(param_1 + 0x4c4);
    goto LAB_0001bbfc;
  case 0x9a:
    pQVar2 = (QColor *)(param_1 + 0x4d4);
    goto LAB_0001bbfc;
  case 0x9b:
    pQVar2 = (QColor *)(param_1 + 0x4e4);
    goto LAB_0001bbfc;
  case 0x9c:
    pQVar2 = (QColor *)(param_1 + 0x4f4);
    goto LAB_0001bbfc;
  case 0x9d:
    pQVar2 = (QColor *)(param_1 + 0x504);
LAB_0001bbfc:
    QColor::operator=((QColor *)this,pQVar2);
    return;
  }
switchD_0002f4d8_default:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00030720 size=148

/* ambiance_BOOST_name::qt_metacast(char const*) */

void __thiscall ambiance_BOOST_name::qt_metacast(ambiance_BOOST_name *this,char *param_1)

{
  int iVar1;
  ambiance_BOOST_name *paVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (ambiance_BOOST_name *)0x0;
  }
  else {
    paVar2 = (ambiance_BOOST_name *)strcmp(param_1,"ambiance_BOOST_name");
    if (paVar2 != (ambiance_BOOST_name *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000307b0;
    }
  }
  paVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_000307b0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(paVar2);
}



//==== qt_metacall @ 000307c0 size=180

/* ambiance_BOOST_name::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
ambiance_BOOST_name::qt_metacall
          (ambiance_BOOST_name *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x9e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x9e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~ambiance_BOOST_name @ 0003087c size=1460

/* ambiance_BOOST_name::~ambiance_BOOST_name() */

void __thiscall ambiance_BOOST_name::~ambiance_BOOST_name(ambiance_BOOST_name *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x50);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6568;
  if (iVar4 == 0) {
LAB_000308c0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x50);
      goto LAB_000308c0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x4c);
  if (*(int *)pQVar3 == 0) {
LAB_000308dc:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x4c);
      goto LAB_000308dc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x48);
  if (*(int *)pQVar3 == 0) {
LAB_000308f8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x48);
      goto LAB_000308f8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x44);
  if (*(int *)pQVar3 == 0) {
LAB_00030914:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x44);
      goto LAB_00030914;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x40);
  if (*(int *)pQVar3 == 0) {
LAB_00030930:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x40);
      goto LAB_00030930;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x3c);
  if (*(int *)pQVar3 == 0) {
LAB_0003094c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x3c);
      goto LAB_0003094c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x38);
  if (*(int *)pQVar3 == 0) {
LAB_00030968:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x38);
      goto LAB_00030968;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x34);
  if (*(int *)pQVar3 == 0) {
LAB_00030984:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x34);
      goto LAB_00030984;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x30);
  if (*(int *)pQVar3 == 0) {
LAB_000309a0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x30);
      goto LAB_000309a0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x2c);
  if (*(int *)pQVar3 == 0) {
LAB_000309bc:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x2c);
      goto LAB_000309bc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x28);
  if (*(int *)pQVar3 == 0) {
LAB_000309d8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x28);
      goto LAB_000309d8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x24);
  if (*(int *)pQVar3 == 0) {
LAB_000309f4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x24);
      goto LAB_000309f4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x20);
  if (*(int *)pQVar3 == 0) {
LAB_00030a10:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x20);
      goto LAB_00030a10;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x1c);
  if (*(int *)pQVar3 == 0) {
LAB_00030a2c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x1c);
      goto LAB_00030a2c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x18);
  if (*(int *)pQVar3 == 0) {
LAB_00030a48:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x18);
      goto LAB_00030a48;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x14);
  if (*(int *)pQVar3 == 0) {
LAB_00030a64:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_00030a64;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar3 == 0) {
LAB_00030a80:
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
      goto LAB_00030a80;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_00030a9c:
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
      goto LAB_00030a9c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_00030ac4;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00030ac4;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00030ac4:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ambiance_BOOST_name @ 00030f20 size=80

/* ambiance_BOOST_name::~ambiance_BOOST_name() */

void __thiscall ambiance_BOOST_name::~ambiance_BOOST_name(ambiance_BOOST_name *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~ambiance_BOOST_name(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00030f78 size=112

/* WARNING: Removing unreachable block (ram,0x00030fe4) */
/* ambiance_RELAX_name::metaObject() const */

void __thiscall ambiance_RELAX_name::metaObject(ambiance_RELAX_name *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00030ff4 size=4760

/* WARNING: Removing unreachable block (ram,0x00032140) */
/* WARNING: Removing unreachable block (ram,0x0003213c) */
/* WARNING: Removing unreachable block (ram,0x00032158) */
/* WARNING: Removing unreachable block (ram,0x00032160) */
/* WARNING: Removing unreachable block (ram,0x00032150) */
/* WARNING: Removing unreachable block (ram,0x0003214c) */
/* WARNING: Removing unreachable block (ram,0x0003216c) */
/* WARNING: Removing unreachable block (ram,0x00032130) */
/* WARNING: Removing unreachable block (ram,0x00032168) */
/* WARNING: Removing unreachable block (ram,0x00032134) */
/* WARNING: Removing unreachable block (ram,0x00032208) */
/* WARNING: Removing unreachable block (ram,0x00032210) */
/* WARNING: Removing unreachable block (ram,0x00032218) */
/* WARNING: Removing unreachable block (ram,0x00032220) */
/* WARNING: Removing unreachable block (ram,0x00032228) */
/* WARNING: Removing unreachable block (ram,0x00032230) */
/* WARNING: Removing unreachable block (ram,0x00032238) */
/* WARNING: Removing unreachable block (ram,0x00032240) */
/* WARNING: Removing unreachable block (ram,0x00032248) */
/* WARNING: Removing unreachable block (ram,0x00032250) */
/* WARNING: Removing unreachable block (ram,0x00032258) */
/* WARNING: Removing unreachable block (ram,0x00032260) */
/* WARNING: Removing unreachable block (ram,0x00032268) */
/* WARNING: Removing unreachable block (ram,0x00032270) */
/* WARNING: Removing unreachable block (ram,0x00032278) */
/* WARNING: Removing unreachable block (ram,0x00032280) */
/* WARNING: Removing unreachable block (ram,0x000321c8) */
/* WARNING: Removing unreachable block (ram,0x000321d0) */
/* WARNING: Removing unreachable block (ram,0x000321d8) */
/* WARNING: Removing unreachable block (ram,0x000321e0) */
/* WARNING: Removing unreachable block (ram,0x000321e8) */
/* WARNING: Removing unreachable block (ram,0x000321f0) */
/* WARNING: Removing unreachable block (ram,0x000321f8) */
/* WARNING: Removing unreachable block (ram,0x00032200) */
/* WARNING: Removing unreachable block (ram,0x000321a8) */
/* WARNING: Removing unreachable block (ram,0x000321b0) */
/* WARNING: Removing unreachable block (ram,0x000321b8) */
/* WARNING: Removing unreachable block (ram,0x000321c0) */
/* WARNING: Removing unreachable block (ram,0x00032198) */
/* WARNING: Removing unreachable block (ram,0x000321a0) */
/* WARNING: Removing unreachable block (ram,0x00032190) */
/* WARNING: Removing unreachable block (ram,0x0003218c) */
/* WARNING: Removing unreachable block (ram,0x00032184) */
/* WARNING: Removing unreachable block (ram,0x00032194) */
/* WARNING: Removing unreachable block (ram,0x000321a4) */
/* WARNING: Removing unreachable block (ram,0x0003219c) */
/* WARNING: Removing unreachable block (ram,0x000321c4) */
/* WARNING: Removing unreachable block (ram,0x000321bc) */
/* WARNING: Removing unreachable block (ram,0x000321b4) */
/* WARNING: Removing unreachable block (ram,0x000321ac) */
/* WARNING: Removing unreachable block (ram,0x00032204) */
/* WARNING: Removing unreachable block (ram,0x000321fc) */
/* WARNING: Removing unreachable block (ram,0x000321f4) */
/* WARNING: Removing unreachable block (ram,0x000321ec) */
/* WARNING: Removing unreachable block (ram,0x000321e4) */
/* WARNING: Removing unreachable block (ram,0x000321dc) */
/* WARNING: Removing unreachable block (ram,0x000321d4) */
/* WARNING: Removing unreachable block (ram,0x000321cc) */
/* WARNING: Removing unreachable block (ram,0x00032284) */
/* WARNING: Removing unreachable block (ram,0x0003227c) */
/* WARNING: Removing unreachable block (ram,0x00032274) */
/* WARNING: Removing unreachable block (ram,0x0003226c) */
/* WARNING: Removing unreachable block (ram,0x00032264) */
/* WARNING: Removing unreachable block (ram,0x0003225c) */
/* WARNING: Removing unreachable block (ram,0x00032254) */
/* WARNING: Removing unreachable block (ram,0x0003224c) */
/* WARNING: Removing unreachable block (ram,0x00032244) */
/* WARNING: Removing unreachable block (ram,0x0003223c) */
/* WARNING: Removing unreachable block (ram,0x00032234) */
/* WARNING: Removing unreachable block (ram,0x0003222c) */
/* WARNING: Removing unreachable block (ram,0x00032224) */
/* WARNING: Removing unreachable block (ram,0x0003221c) */
/* WARNING: Removing unreachable block (ram,0x00032214) */
/* WARNING: Removing unreachable block (ram,0x0003220c) */
/* WARNING: Removing unreachable block (ram,0x00032188) */
/* WARNING: Removing unreachable block (ram,0x00032178) */
/* WARNING: Removing unreachable block (ram,0x00032174) */
/* WARNING: Removing unreachable block (ram,0x0003217c) */
/* WARNING: Removing unreachable block (ram,0x00032170) */
/* WARNING: Removing unreachable block (ram,0x00032154) */
/* WARNING: Removing unreachable block (ram,0x00032164) */
/* WARNING: Removing unreachable block (ram,0x0003215c) */
/* WARNING: Removing unreachable block (ram,0x00032148) */
/* WARNING: Removing unreachable block (ram,0x00032144) */
/* WARNING: Removing unreachable block (ram,0x00032138) */
/* WARNING: Removing unreachable block (ram,0x00032180) */
/* ambiance_RELAX_name::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void ambiance_RELAX_name::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  QColor *pQVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_2 != 1) goto switchD_00031040_default;
  this = (QString *)*param_4;
  switch(param_3) {
  case 0:
    QString::operator=(this,(QString *)(param_1 + 8));
    return;
  case 1:
    QString::operator=(this,(QString *)(param_1 + 0xc));
    return;
  case 2:
    QString::operator=(this,(QString *)(param_1 + 0x10));
    return;
  case 3:
    QString::operator=(this,(QString *)(param_1 + 0x14));
    return;
  case 4:
    QString::operator=(this,(QString *)(param_1 + 0x18));
    return;
  case 5:
    QString::operator=(this,(QString *)(param_1 + 0x1c));
    return;
  case 6:
    QString::operator=(this,(QString *)(param_1 + 0x20));
    return;
  case 7:
    QString::operator=(this,(QString *)(param_1 + 0x24));
    return;
  case 8:
    QString::operator=(this,(QString *)(param_1 + 0x28));
    return;
  case 9:
    QString::operator=(this,(QString *)(param_1 + 0x2c));
    return;
  case 10:
    QString::operator=(this,(QString *)(param_1 + 0x30));
    return;
  case 0xb:
    QString::operator=(this,(QString *)(param_1 + 0x34));
    return;
  case 0xc:
    QString::operator=(this,(QString *)(param_1 + 0x38));
    return;
  case 0xd:
    QString::operator=(this,(QString *)(param_1 + 0x3c));
    return;
  case 0xe:
    QString::operator=(this,(QString *)(param_1 + 0x40));
    return;
  case 0xf:
    QString::operator=(this,(QString *)(param_1 + 0x44));
    return;
  case 0x10:
    QString::operator=(this,(QString *)(param_1 + 0x48));
    return;
  case 0x11:
    QString::operator=(this,(QString *)(param_1 + 0x4c));
    return;
  case 0x12:
    QString::operator=(this,(QString *)(param_1 + 0x50));
    return;
  case 0x13:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
    break;
  case 0x14:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
    break;
  case 0x15:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
    break;
  case 0x16:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
    break;
  case 0x17:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
    break;
  case 0x18:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
    break;
  case 0x19:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
    break;
  case 0x1a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
    break;
  case 0x1b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    break;
  case 0x1c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x66);
    break;
  case 0x1d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x68);
    break;
  case 0x1e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6a);
    break;
  case 0x1f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6c);
    break;
  case 0x20:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6e);
    break;
  case 0x21:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x70);
    break;
  case 0x22:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x72);
    break;
  case 0x23:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x74);
    break;
  case 0x24:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x76);
    break;
  case 0x25:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x78);
    break;
  case 0x26:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7a);
    break;
  case 0x27:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7c);
    break;
  case 0x28:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7e);
    break;
  case 0x29:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x80);
    break;
  case 0x2a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x82);
    break;
  case 0x2b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x84);
    break;
  case 0x2c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x86);
    break;
  case 0x2d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x88);
    break;
  case 0x2e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8a);
    break;
  case 0x2f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8c);
    break;
  case 0x30:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8e);
    break;
  case 0x31:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x90);
    break;
  case 0x32:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x92);
    break;
  case 0x33:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x94);
    break;
  case 0x34:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x96);
    break;
  case 0x35:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x98);
    break;
  case 0x36:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9a);
    break;
  case 0x37:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9c);
    break;
  case 0x38:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9e);
    break;
  case 0x39:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa0);
    break;
  case 0x3a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa2);
    break;
  case 0x3b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa4);
    break;
  case 0x3c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa6);
    break;
  case 0x3d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa8);
    break;
  case 0x3e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xaa);
    break;
  case 0x3f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xac);
    break;
  case 0x40:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xae);
    break;
  case 0x41:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb0);
    break;
  case 0x42:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb2);
    break;
  case 0x43:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb4);
    break;
  case 0x44:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb6);
    break;
  case 0x45:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb8);
    break;
  case 0x46:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xba);
    break;
  case 0x47:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbc);
    break;
  case 0x48:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbe);
    break;
  case 0x49:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc0);
    break;
  case 0x4a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc2);
    break;
  case 0x4b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc4);
    break;
  case 0x4c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc6);
    break;
  case 0x4d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 200);
    break;
  case 0x4e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xca);
    break;
  case 0x4f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xcc);
    break;
  case 0x50:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xce);
    break;
  case 0x51:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd0);
    break;
  case 0x52:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd2);
    break;
  case 0x53:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd4);
    break;
  case 0x54:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd6);
    break;
  case 0x55:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd8);
    break;
  case 0x56:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xda);
    break;
  case 0x57:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xdc);
    break;
  case 0x58:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xde);
    break;
  case 0x59:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe0);
    break;
  case 0x5a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe2);
    break;
  case 0x5b:
    pQVar2 = (QColor *)(param_1 + 0xe4);
    goto LAB_0001bbfc;
  case 0x5c:
    pQVar2 = (QColor *)(param_1 + 0xf4);
    goto LAB_0001bbfc;
  case 0x5d:
    pQVar2 = (QColor *)(param_1 + 0x104);
    goto LAB_0001bbfc;
  case 0x5e:
    pQVar2 = (QColor *)(param_1 + 0x114);
    goto LAB_0001bbfc;
  case 0x5f:
    pQVar2 = (QColor *)(param_1 + 0x124);
    goto LAB_0001bbfc;
  case 0x60:
    pQVar2 = (QColor *)(param_1 + 0x134);
    goto LAB_0001bbfc;
  case 0x61:
    pQVar2 = (QColor *)(param_1 + 0x144);
    goto LAB_0001bbfc;
  case 0x62:
    pQVar2 = (QColor *)(param_1 + 0x154);
    goto LAB_0001bbfc;
  case 99:
    pQVar2 = (QColor *)(param_1 + 0x164);
    goto LAB_0001bbfc;
  case 100:
    pQVar2 = (QColor *)(param_1 + 0x174);
    goto LAB_0001bbfc;
  case 0x65:
    pQVar2 = (QColor *)(param_1 + 0x184);
    goto LAB_0001bbfc;
  case 0x66:
    pQVar2 = (QColor *)(param_1 + 0x194);
    goto LAB_0001bbfc;
  case 0x67:
    pQVar2 = (QColor *)(param_1 + 0x1a4);
    goto LAB_0001bbfc;
  case 0x68:
    pQVar2 = (QColor *)(param_1 + 0x1b4);
    goto LAB_0001bbfc;
  case 0x69:
    pQVar2 = (QColor *)(param_1 + 0x1c4);
    goto LAB_0001bbfc;
  case 0x6a:
    pQVar2 = (QColor *)(param_1 + 0x1d4);
    goto LAB_0001bbfc;
  case 0x6b:
    pQVar2 = (QColor *)(param_1 + 0x1e4);
    goto LAB_0001bbfc;
  case 0x6c:
    pQVar2 = (QColor *)(param_1 + 500);
    goto LAB_0001bbfc;
  case 0x6d:
    pQVar2 = (QColor *)(param_1 + 0x204);
    goto LAB_0001bbfc;
  case 0x6e:
    pQVar2 = (QColor *)(param_1 + 0x214);
    goto LAB_0001bbfc;
  case 0x6f:
    pQVar2 = (QColor *)(param_1 + 0x224);
    goto LAB_0001bbfc;
  case 0x70:
    pQVar2 = (QColor *)(param_1 + 0x234);
    goto LAB_0001bbfc;
  case 0x71:
    pQVar2 = (QColor *)(param_1 + 0x244);
    goto LAB_0001bbfc;
  case 0x72:
    pQVar2 = (QColor *)(param_1 + 0x254);
    goto LAB_0001bbfc;
  case 0x73:
    pQVar2 = (QColor *)(param_1 + 0x264);
    goto LAB_0001bbfc;
  case 0x74:
    pQVar2 = (QColor *)(param_1 + 0x274);
    goto LAB_0001bbfc;
  case 0x75:
    pQVar2 = (QColor *)(param_1 + 0x284);
    goto LAB_0001bbfc;
  case 0x76:
    pQVar2 = (QColor *)(param_1 + 0x294);
    goto LAB_0001bbfc;
  case 0x77:
    pQVar2 = (QColor *)(param_1 + 0x2a4);
    goto LAB_0001bbfc;
  case 0x78:
    pQVar2 = (QColor *)(param_1 + 0x2b4);
    goto LAB_0001bbfc;
  case 0x79:
    pQVar2 = (QColor *)(param_1 + 0x2c4);
    goto LAB_0001bbfc;
  case 0x7a:
    pQVar2 = (QColor *)(param_1 + 0x2d4);
    goto LAB_0001bbfc;
  case 0x7b:
    pQVar2 = (QColor *)(param_1 + 0x2e4);
    goto LAB_0001bbfc;
  case 0x7c:
    pQVar2 = (QColor *)(param_1 + 0x2f4);
    goto LAB_0001bbfc;
  case 0x7d:
    pQVar2 = (QColor *)(param_1 + 0x304);
    goto LAB_0001bbfc;
  case 0x7e:
    pQVar2 = (QColor *)(param_1 + 0x314);
    goto LAB_0001bbfc;
  case 0x7f:
    pQVar2 = (QColor *)(param_1 + 0x324);
    goto LAB_0001bbfc;
  case 0x80:
    pQVar2 = (QColor *)(param_1 + 0x334);
    goto LAB_0001bbfc;
  case 0x81:
    pQVar2 = (QColor *)(param_1 + 0x344);
    goto LAB_0001bbfc;
  case 0x82:
    pQVar2 = (QColor *)(param_1 + 0x354);
    goto LAB_0001bbfc;
  case 0x83:
    pQVar2 = (QColor *)(param_1 + 0x364);
    goto LAB_0001bbfc;
  case 0x84:
    pQVar2 = (QColor *)(param_1 + 0x374);
    goto LAB_0001bbfc;
  case 0x85:
    pQVar2 = (QColor *)(param_1 + 900);
    goto LAB_0001bbfc;
  case 0x86:
    pQVar2 = (QColor *)(param_1 + 0x394);
    goto LAB_0001bbfc;
  case 0x87:
    pQVar2 = (QColor *)(param_1 + 0x3a4);
    goto LAB_0001bbfc;
  case 0x88:
    pQVar2 = (QColor *)(param_1 + 0x3b4);
    goto LAB_0001bbfc;
  case 0x89:
    pQVar2 = (QColor *)(param_1 + 0x3c4);
    goto LAB_0001bbfc;
  case 0x8a:
    pQVar2 = (QColor *)(param_1 + 0x3d4);
    goto LAB_0001bbfc;
  case 0x8b:
    pQVar2 = (QColor *)(param_1 + 0x3e4);
    goto LAB_0001bbfc;
  case 0x8c:
    pQVar2 = (QColor *)(param_1 + 0x3f4);
    goto LAB_0001bbfc;
  case 0x8d:
    pQVar2 = (QColor *)(param_1 + 0x404);
    goto LAB_0001bbfc;
  case 0x8e:
    pQVar2 = (QColor *)(param_1 + 0x414);
    goto LAB_0001bbfc;
  case 0x8f:
    pQVar2 = (QColor *)(param_1 + 0x424);
    goto LAB_0001bbfc;
  case 0x90:
    pQVar2 = (QColor *)(param_1 + 0x434);
    goto LAB_0001bbfc;
  case 0x91:
    pQVar2 = (QColor *)(param_1 + 0x444);
    goto LAB_0001bbfc;
  case 0x92:
    pQVar2 = (QColor *)(param_1 + 0x454);
    goto LAB_0001bbfc;
  case 0x93:
    pQVar2 = (QColor *)(param_1 + 0x464);
    goto LAB_0001bbfc;
  case 0x94:
    pQVar2 = (QColor *)(param_1 + 0x474);
    goto LAB_0001bbfc;
  case 0x95:
    pQVar2 = (QColor *)(param_1 + 0x484);
    goto LAB_0001bbfc;
  case 0x96:
    pQVar2 = (QColor *)(param_1 + 0x494);
    goto LAB_0001bbfc;
  case 0x97:
    pQVar2 = (QColor *)(param_1 + 0x4a4);
    goto LAB_0001bbfc;
  case 0x98:
    pQVar2 = (QColor *)(param_1 + 0x4b4);
    goto LAB_0001bbfc;
  case 0x99:
    pQVar2 = (QColor *)(param_1 + 0x4c4);
    goto LAB_0001bbfc;
  case 0x9a:
    pQVar2 = (QColor *)(param_1 + 0x4d4);
    goto LAB_0001bbfc;
  case 0x9b:
    pQVar2 = (QColor *)(param_1 + 0x4e4);
    goto LAB_0001bbfc;
  case 0x9c:
    pQVar2 = (QColor *)(param_1 + 0x4f4);
    goto LAB_0001bbfc;
  case 0x9d:
    pQVar2 = (QColor *)(param_1 + 0x504);
LAB_0001bbfc:
    QColor::operator=((QColor *)this,pQVar2);
    return;
  }
switchD_00031040_default:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00032288 size=148

/* ambiance_RELAX_name::qt_metacast(char const*) */

void __thiscall ambiance_RELAX_name::qt_metacast(ambiance_RELAX_name *this,char *param_1)

{
  int iVar1;
  ambiance_RELAX_name *paVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (ambiance_RELAX_name *)0x0;
  }
  else {
    paVar2 = (ambiance_RELAX_name *)strcmp(param_1,"ambiance_RELAX_name");
    if (paVar2 != (ambiance_RELAX_name *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00032318;
    }
  }
  paVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00032318:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(paVar2);
}



//==== qt_metacall @ 00032328 size=180

/* ambiance_RELAX_name::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
ambiance_RELAX_name::qt_metacall
          (ambiance_RELAX_name *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x9e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x9e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~ambiance_RELAX_name @ 000323e4 size=1460

/* ambiance_RELAX_name::~ambiance_RELAX_name() */

void __thiscall ambiance_RELAX_name::~ambiance_RELAX_name(ambiance_RELAX_name *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x50);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e65c8;
  if (iVar4 == 0) {
LAB_00032428:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x50);
      goto LAB_00032428;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x4c);
  if (*(int *)pQVar3 == 0) {
LAB_00032444:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x4c);
      goto LAB_00032444;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x48);
  if (*(int *)pQVar3 == 0) {
LAB_00032460:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x48);
      goto LAB_00032460;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x44);
  if (*(int *)pQVar3 == 0) {
LAB_0003247c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x44);
      goto LAB_0003247c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x40);
  if (*(int *)pQVar3 == 0) {
LAB_00032498:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x40);
      goto LAB_00032498;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x3c);
  if (*(int *)pQVar3 == 0) {
LAB_000324b4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x3c);
      goto LAB_000324b4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x38);
  if (*(int *)pQVar3 == 0) {
LAB_000324d0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x38);
      goto LAB_000324d0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x34);
  if (*(int *)pQVar3 == 0) {
LAB_000324ec:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x34);
      goto LAB_000324ec;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x30);
  if (*(int *)pQVar3 == 0) {
LAB_00032508:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x30);
      goto LAB_00032508;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x2c);
  if (*(int *)pQVar3 == 0) {
LAB_00032524:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x2c);
      goto LAB_00032524;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x28);
  if (*(int *)pQVar3 == 0) {
LAB_00032540:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x28);
      goto LAB_00032540;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x24);
  if (*(int *)pQVar3 == 0) {
LAB_0003255c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x24);
      goto LAB_0003255c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x20);
  if (*(int *)pQVar3 == 0) {
LAB_00032578:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x20);
      goto LAB_00032578;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x1c);
  if (*(int *)pQVar3 == 0) {
LAB_00032594:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x1c);
      goto LAB_00032594;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x18);
  if (*(int *)pQVar3 == 0) {
LAB_000325b0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x18);
      goto LAB_000325b0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x14);
  if (*(int *)pQVar3 == 0) {
LAB_000325cc:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_000325cc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar3 == 0) {
LAB_000325e8:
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
      goto LAB_000325e8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_00032604:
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
      goto LAB_00032604;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_0003262c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003262c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003262c:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ambiance_RELAX_name @ 00032a88 size=80

/* ambiance_RELAX_name::~ambiance_RELAX_name() */

void __thiscall ambiance_RELAX_name::~ambiance_RELAX_name(ambiance_RELAX_name *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~ambiance_RELAX_name(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00032ae0 size=112

/* WARNING: Removing unreachable block (ram,0x00032b4c) */
/* dummy12::metaObject() const */

void __thiscall dummy12::metaObject(dummy12 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00032b5c size=428

/* dummy12::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void dummy12::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00032d10 size=148

/* dummy12::qt_metacast(char const*) */

void __thiscall dummy12::qt_metacast(dummy12 *this,char *param_1)

{
  int iVar1;
  dummy12 *pdVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (dummy12 *)0x0;
  }
  else {
    pdVar2 = (dummy12 *)strcmp(param_1,"dummy12");
    if (pdVar2 != (dummy12 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00032da0;
    }
  }
  pdVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00032da0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pdVar2);
}



//==== qt_metacall @ 00032db0 size=180

/* dummy12::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
dummy12::qt_metacall(dummy12 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~dummy12 @ 00032e6c size=168

/* dummy12::~dummy12() */

void __thiscall dummy12::~dummy12(dummy12 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6628;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00032ec0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00032ec0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00032ec0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~dummy12 @ 00032f2c size=172

/* dummy12::~dummy12() */

void __thiscall dummy12::~dummy12(dummy12 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6628;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00032f7c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00032f7c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00032f7c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00032ff0 size=112

/* WARNING: Removing unreachable block (ram,0x0003305c) */
/* dummy13::metaObject() const */

void __thiscall dummy13::metaObject(dummy13 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003306c size=428

/* dummy13::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void dummy13::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00033220 size=148

/* dummy13::qt_metacast(char const*) */

void __thiscall dummy13::qt_metacast(dummy13 *this,char *param_1)

{
  int iVar1;
  dummy13 *pdVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (dummy13 *)0x0;
  }
  else {
    pdVar2 = (dummy13 *)strcmp(param_1,"dummy13");
    if (pdVar2 != (dummy13 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000332b0;
    }
  }
  pdVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_000332b0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pdVar2);
}



//==== qt_metacall @ 000332c0 size=180

/* dummy13::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
dummy13::qt_metacall(dummy13 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~dummy13 @ 0003337c size=168

/* dummy13::~dummy13() */

void __thiscall dummy13::~dummy13(dummy13 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6688;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000333d0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000333d0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000333d0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~dummy13 @ 0003343c size=172

/* dummy13::~dummy13() */

void __thiscall dummy13::~dummy13(dummy13 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6688;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003348c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003348c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003348c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00033500 size=112

/* WARNING: Removing unreachable block (ram,0x0003356c) */
/* dummy14::metaObject() const */

void __thiscall dummy14::metaObject(dummy14 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003357c size=428

/* dummy14::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void dummy14::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00033730 size=148

/* dummy14::qt_metacast(char const*) */

void __thiscall dummy14::qt_metacast(dummy14 *this,char *param_1)

{
  int iVar1;
  dummy14 *pdVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (dummy14 *)0x0;
  }
  else {
    pdVar2 = (dummy14 *)strcmp(param_1,"dummy14");
    if (pdVar2 != (dummy14 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000337c0;
    }
  }
  pdVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_000337c0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pdVar2);
}



//==== qt_metacall @ 000337d0 size=180

/* dummy14::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
dummy14::qt_metacall(dummy14 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~dummy14 @ 0003388c size=168

/* dummy14::~dummy14() */

void __thiscall dummy14::~dummy14(dummy14 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e66e8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000338e0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000338e0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000338e0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~dummy14 @ 0003394c size=172

/* dummy14::~dummy14() */

void __thiscall dummy14::~dummy14(dummy14 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e66e8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003399c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003399c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003399c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00033a10 size=124

/* WARNING: Removing unreachable block (ram,0x00033a7c) */
/* K0_VP_L1::metaObject() const */

void __thiscall K0_VP_L1::metaObject(K0_VP_L1 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00033a8c size=844

/* K0_VP_L1::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void K0_VP_L1::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00033de0 size=148

/* K0_VP_L1::qt_metacast(char const*) */

void __thiscall K0_VP_L1::qt_metacast(K0_VP_L1 *this,char *param_1)

{
  int iVar1;
  K0_VP_L1 *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (K0_VP_L1 *)0x0;
  }
  else {
    pKVar2 = (K0_VP_L1 *)strcmp(param_1,"K0_VP_L1");
    if (pKVar2 != (K0_VP_L1 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00033e70;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00033e70:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 00033e80 size=180

/* K0_VP_L1::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
K0_VP_L1::qt_metacall(K0_VP_L1 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~K0_VP_L1 @ 00033f3c size=168

/* K0_VP_L1::~K0_VP_L1() */

void __thiscall K0_VP_L1::~K0_VP_L1(K0_VP_L1 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6748;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00033f90;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00033f90;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00033f90:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~K0_VP_L1 @ 00033ffc size=172

/* K0_VP_L1::~K0_VP_L1() */

void __thiscall K0_VP_L1::~K0_VP_L1(K0_VP_L1 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6748;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003404c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003404c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003404c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 000340c0 size=112

/* WARNING: Removing unreachable block (ram,0x0003412c) */
/* K0_VP_L2::metaObject() const */

void __thiscall K0_VP_L2::metaObject(K0_VP_L2 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003413c size=844

/* K0_VP_L2::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void K0_VP_L2::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00034490 size=148

/* K0_VP_L2::qt_metacast(char const*) */

void __thiscall K0_VP_L2::qt_metacast(K0_VP_L2 *this,char *param_1)

{
  int iVar1;
  K0_VP_L2 *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (K0_VP_L2 *)0x0;
  }
  else {
    pKVar2 = (K0_VP_L2 *)strcmp(param_1,"K0_VP_L2");
    if (pKVar2 != (K0_VP_L2 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00034520;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00034520:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 00034530 size=180

/* K0_VP_L2::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
K0_VP_L2::qt_metacall(K0_VP_L2 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~K0_VP_L2 @ 000345ec size=168

/* K0_VP_L2::~K0_VP_L2() */

void __thiscall K0_VP_L2::~K0_VP_L2(K0_VP_L2 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e67a8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00034640;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00034640;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00034640:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~K0_VP_L2 @ 000346ac size=172

/* K0_VP_L2::~K0_VP_L2() */

void __thiscall K0_VP_L2::~K0_VP_L2(K0_VP_L2 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e67a8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000346fc;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000346fc;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000346fc:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00034770 size=112

/* WARNING: Removing unreachable block (ram,0x000347dc) */
/* K0_VP_L3::metaObject() const */

void __thiscall K0_VP_L3::metaObject(K0_VP_L3 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 000347ec size=844

/* K0_VP_L3::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void K0_VP_L3::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00034b40 size=148

/* K0_VP_L3::qt_metacast(char const*) */

void __thiscall K0_VP_L3::qt_metacast(K0_VP_L3 *this,char *param_1)

{
  int iVar1;
  K0_VP_L3 *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (K0_VP_L3 *)0x0;
  }
  else {
    pKVar2 = (K0_VP_L3 *)strcmp(param_1,"K0_VP_L3");
    if (pKVar2 != (K0_VP_L3 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00034bd0;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00034bd0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 00034be0 size=180

/* K0_VP_L3::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
K0_VP_L3::qt_metacall(K0_VP_L3 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~K0_VP_L3 @ 00034c9c size=168

/* K0_VP_L3::~K0_VP_L3() */

void __thiscall K0_VP_L3::~K0_VP_L3(K0_VP_L3 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6808;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00034cf0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00034cf0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00034cf0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~K0_VP_L3 @ 00034d5c size=172

/* K0_VP_L3::~K0_VP_L3() */

void __thiscall K0_VP_L3::~K0_VP_L3(K0_VP_L3 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6808;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00034dac;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00034dac;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00034dac:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00034e20 size=112

/* WARNING: Removing unreachable block (ram,0x00034e8c) */
/* K0_VU_L1::metaObject() const */

void __thiscall K0_VU_L1::metaObject(K0_VU_L1 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00034e9c size=844

/* K0_VU_L1::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void K0_VU_L1::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 000351f0 size=148

/* K0_VU_L1::qt_metacast(char const*) */

void __thiscall K0_VU_L1::qt_metacast(K0_VU_L1 *this,char *param_1)

{
  int iVar1;
  K0_VU_L1 *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (K0_VU_L1 *)0x0;
  }
  else {
    pKVar2 = (K0_VU_L1 *)strcmp(param_1,"K0_VU_L1");
    if (pKVar2 != (K0_VU_L1 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00035280;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00035280:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 00035290 size=180

/* K0_VU_L1::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
K0_VU_L1::qt_metacall(K0_VU_L1 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~K0_VU_L1 @ 0003534c size=168

/* K0_VU_L1::~K0_VU_L1() */

void __thiscall K0_VU_L1::~K0_VU_L1(K0_VU_L1 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6868;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000353a0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000353a0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000353a0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~K0_VU_L1 @ 0003540c size=172

/* K0_VU_L1::~K0_VU_L1() */

void __thiscall K0_VU_L1::~K0_VU_L1(K0_VU_L1 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6868;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003545c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003545c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003545c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 000354d0 size=112

/* WARNING: Removing unreachable block (ram,0x0003553c) */
/* K0_VU_L2::metaObject() const */

void __thiscall K0_VU_L2::metaObject(K0_VU_L2 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003554c size=844

/* K0_VU_L2::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void K0_VU_L2::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 000358a0 size=148

/* K0_VU_L2::qt_metacast(char const*) */

void __thiscall K0_VU_L2::qt_metacast(K0_VU_L2 *this,char *param_1)

{
  int iVar1;
  K0_VU_L2 *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (K0_VU_L2 *)0x0;
  }
  else {
    pKVar2 = (K0_VU_L2 *)strcmp(param_1,"K0_VU_L2");
    if (pKVar2 != (K0_VU_L2 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00035930;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00035930:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 00035940 size=180

/* K0_VU_L2::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
K0_VU_L2::qt_metacall(K0_VU_L2 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~K0_VU_L2 @ 000359fc size=168

/* K0_VU_L2::~K0_VU_L2() */

void __thiscall K0_VU_L2::~K0_VU_L2(K0_VU_L2 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e68c8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00035a50;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00035a50;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00035a50:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~K0_VU_L2 @ 00035abc size=172

/* K0_VU_L2::~K0_VU_L2() */

void __thiscall K0_VU_L2::~K0_VU_L2(K0_VU_L2 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e68c8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00035b0c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00035b0c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00035b0c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00035b80 size=112

/* WARNING: Removing unreachable block (ram,0x00035bec) */
/* K0_VU_L3::metaObject() const */

void __thiscall K0_VU_L3::metaObject(K0_VU_L3 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00035bfc size=844

/* K0_VU_L3::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void K0_VU_L3::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00035f50 size=148

/* K0_VU_L3::qt_metacast(char const*) */

void __thiscall K0_VU_L3::qt_metacast(K0_VU_L3 *this,char *param_1)

{
  int iVar1;
  K0_VU_L3 *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (K0_VU_L3 *)0x0;
  }
  else {
    pKVar2 = (K0_VU_L3 *)strcmp(param_1,"K0_VU_L3");
    if (pKVar2 != (K0_VU_L3 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00035fe0;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00035fe0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 00035ff0 size=180

/* K0_VU_L3::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
K0_VU_L3::qt_metacall(K0_VU_L3 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~K0_VU_L3 @ 000360ac size=168

/* K0_VU_L3::~K0_VU_L3() */

void __thiscall K0_VU_L3::~K0_VU_L3(K0_VU_L3 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6928;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00036100;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00036100;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00036100:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~K0_VU_L3 @ 0003616c size=172

/* K0_VU_L3::~K0_VU_L3() */

void __thiscall K0_VU_L3::~K0_VU_L3(K0_VU_L3 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6928;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000361bc;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000361bc;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000361bc:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00036230 size=112

/* WARNING: Removing unreachable block (ram,0x0003629c) */
/* K9_AP_VP_L1::metaObject() const */

void __thiscall K9_AP_VP_L1::metaObject(K9_AP_VP_L1 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 000362ac size=844

/* K9_AP_VP_L1::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void K9_AP_VP_L1::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00036600 size=148

/* K9_AP_VP_L1::qt_metacast(char const*) */

void __thiscall K9_AP_VP_L1::qt_metacast(K9_AP_VP_L1 *this,char *param_1)

{
  int iVar1;
  K9_AP_VP_L1 *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (K9_AP_VP_L1 *)0x0;
  }
  else {
    pKVar2 = (K9_AP_VP_L1 *)strcmp(param_1,"K9_AP_VP_L1");
    if (pKVar2 != (K9_AP_VP_L1 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00036690;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00036690:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 000366a0 size=180

/* K9_AP_VP_L1::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
K9_AP_VP_L1::qt_metacall(K9_AP_VP_L1 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~K9_AP_VP_L1 @ 0003675c size=168

/* K9_AP_VP_L1::~K9_AP_VP_L1() */

void __thiscall K9_AP_VP_L1::~K9_AP_VP_L1(K9_AP_VP_L1 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6988;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000367b0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000367b0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000367b0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~K9_AP_VP_L1 @ 0003681c size=172

/* K9_AP_VP_L1::~K9_AP_VP_L1() */

void __thiscall K9_AP_VP_L1::~K9_AP_VP_L1(K9_AP_VP_L1 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6988;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003686c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003686c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003686c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 000368e0 size=112

/* WARNING: Removing unreachable block (ram,0x0003694c) */
/* K9_AP_VP_L2::metaObject() const */

void __thiscall K9_AP_VP_L2::metaObject(K9_AP_VP_L2 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003695c size=844

/* K9_AP_VP_L2::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void K9_AP_VP_L2::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00036cb0 size=148

/* K9_AP_VP_L2::qt_metacast(char const*) */

void __thiscall K9_AP_VP_L2::qt_metacast(K9_AP_VP_L2 *this,char *param_1)

{
  int iVar1;
  K9_AP_VP_L2 *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (K9_AP_VP_L2 *)0x0;
  }
  else {
    pKVar2 = (K9_AP_VP_L2 *)strcmp(param_1,"K9_AP_VP_L2");
    if (pKVar2 != (K9_AP_VP_L2 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00036d40;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00036d40:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 00036d50 size=180

/* K9_AP_VP_L2::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
K9_AP_VP_L2::qt_metacall(K9_AP_VP_L2 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~K9_AP_VP_L2 @ 00036e0c size=168

/* K9_AP_VP_L2::~K9_AP_VP_L2() */

void __thiscall K9_AP_VP_L2::~K9_AP_VP_L2(K9_AP_VP_L2 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e69e8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00036e60;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00036e60;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00036e60:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~K9_AP_VP_L2 @ 00036ecc size=172

/* K9_AP_VP_L2::~K9_AP_VP_L2() */

void __thiscall K9_AP_VP_L2::~K9_AP_VP_L2(K9_AP_VP_L2 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e69e8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00036f1c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00036f1c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00036f1c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00036f90 size=112

/* WARNING: Removing unreachable block (ram,0x00036ffc) */
/* K9_AP_VU_L1::metaObject() const */

void __thiscall K9_AP_VU_L1::metaObject(K9_AP_VU_L1 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003700c size=844

/* K9_AP_VU_L1::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void K9_AP_VU_L1::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00037360 size=148

/* K9_AP_VU_L1::qt_metacast(char const*) */

void __thiscall K9_AP_VU_L1::qt_metacast(K9_AP_VU_L1 *this,char *param_1)

{
  int iVar1;
  K9_AP_VU_L1 *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (K9_AP_VU_L1 *)0x0;
  }
  else {
    pKVar2 = (K9_AP_VU_L1 *)strcmp(param_1,"K9_AP_VU_L1");
    if (pKVar2 != (K9_AP_VU_L1 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000373f0;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_000373f0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 00037400 size=180

/* K9_AP_VU_L1::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
K9_AP_VU_L1::qt_metacall(K9_AP_VU_L1 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~K9_AP_VU_L1 @ 000374bc size=168

/* K9_AP_VU_L1::~K9_AP_VU_L1() */

void __thiscall K9_AP_VU_L1::~K9_AP_VU_L1(K9_AP_VU_L1 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6a48;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00037510;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00037510;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00037510:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~K9_AP_VU_L1 @ 0003757c size=172

/* K9_AP_VU_L1::~K9_AP_VU_L1() */

void __thiscall K9_AP_VU_L1::~K9_AP_VU_L1(K9_AP_VU_L1 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6a48;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000375cc;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000375cc;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000375cc:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00037640 size=112

/* WARNING: Removing unreachable block (ram,0x000376ac) */
/* K9_AP_VU_L2::metaObject() const */

void __thiscall K9_AP_VU_L2::metaObject(K9_AP_VU_L2 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 000376bc size=844

/* K9_AP_VU_L2::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void K9_AP_VU_L2::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00037a10 size=160

/* K9_AP_VU_L2::qt_metacast(char const*) */

void __thiscall K9_AP_VU_L2::qt_metacast(K9_AP_VU_L2 *this,char *param_1)

{
  int iVar1;
  K9_AP_VU_L2 *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (K9_AP_VU_L2 *)0x0;
  }
  else {
    pKVar2 = (K9_AP_VU_L2 *)strcmp(param_1,"K9_AP_VU_L2");
    if (pKVar2 != (K9_AP_VU_L2 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00037aa0;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00037aa0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 00037ab0 size=180

/* K9_AP_VU_L2::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
K9_AP_VU_L2::qt_metacall(K9_AP_VU_L2 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~K9_AP_VU_L2 @ 00037b6c size=168

/* K9_AP_VU_L2::~K9_AP_VU_L2() */

void __thiscall K9_AP_VU_L2::~K9_AP_VU_L2(K9_AP_VU_L2 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6aa8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00037bc0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00037bc0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00037bc0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~K9_AP_VU_L2 @ 00037c2c size=172

/* K9_AP_VU_L2::~K9_AP_VU_L2() */

void __thiscall K9_AP_VU_L2::~K9_AP_VU_L2(K9_AP_VU_L2 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6aa8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00037c7c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00037c7c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00037c7c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00037cf0 size=112

/* WARNING: Removing unreachable block (ram,0x00037d5c) */
/* M3::metaObject() const */

void __thiscall M3::metaObject(M3 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00037d6c size=428

/* M3::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void M3::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00037f20 size=148

/* M3::qt_metacast(char const*) */

void __thiscall M3::qt_metacast(M3 *this,char *param_1)

{
  int iVar1;
  M3 *pMVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (M3 *)0x0;
  }
  else {
    pMVar2 = (M3 *)strcmp(param_1,"M3");
    if (pMVar2 != (M3 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00037fb0;
    }
  }
  pMVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00037fb0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pMVar2);
}



//==== qt_metacall @ 00037fc0 size=180

/* M3::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall M3::qt_metacall(M3 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~M3 @ 0003807c size=168

/* M3::~M3() */

void __thiscall M3::~M3(M3 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6b08;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000380d0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000380d0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000380d0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~M3 @ 0003813c size=172

/* M3::~M3() */

void __thiscall M3::~M3(M3 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6b08;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003818c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003818c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003818c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00038200 size=112

/* WARNING: Removing unreachable block (ram,0x0003826c) */
/* P21::metaObject() const */

void __thiscall P21::metaObject(P21 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003827c size=428

/* P21::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P21::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00038430 size=148

/* P21::qt_metacast(char const*) */

void __thiscall P21::qt_metacast(P21 *this,char *param_1)

{
  int iVar1;
  P21 *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P21 *)0x0;
  }
  else {
    pPVar2 = (P21 *)strcmp(param_1,"P21");
    if (pPVar2 != (P21 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000384c0;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_000384c0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 000384d0 size=180

/* P21::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall P21::qt_metacall(P21 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P21 @ 0003858c size=168

/* P21::~P21() */

void __thiscall P21::~P21(P21 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6b68;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000385e0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000385e0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000385e0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P21 @ 0003864c size=172

/* P21::~P21() */

void __thiscall P21::~P21(P21 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6b68;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003869c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003869c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003869c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00038710 size=112

/* WARNING: Removing unreachable block (ram,0x0003877c) */
/* P21_Elec::metaObject() const */

void __thiscall P21_Elec::metaObject(P21_Elec *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003878c size=844

/* P21_Elec::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P21_Elec::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00038ae0 size=148

/* P21_Elec::qt_metacast(char const*) */

void __thiscall P21_Elec::qt_metacast(P21_Elec *this,char *param_1)

{
  int iVar1;
  P21_Elec *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P21_Elec *)0x0;
  }
  else {
    pPVar2 = (P21_Elec *)strcmp(param_1,"P21_Elec");
    if (pPVar2 != (P21_Elec *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00038b70;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00038b70:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 00038b80 size=180

/* P21_Elec::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
P21_Elec::qt_metacall(P21_Elec *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P21_Elec @ 00038c3c size=168

/* P21_Elec::~P21_Elec() */

void __thiscall P21_Elec::~P21_Elec(P21_Elec *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6bc8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00038c90;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00038c90;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00038c90:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P21_Elec @ 00038cfc size=172

/* P21_Elec::~P21_Elec() */

void __thiscall P21_Elec::~P21_Elec(P21_Elec *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6bc8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00038d4c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00038d4c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00038d4c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00038dc0 size=112

/* WARNING: Removing unreachable block (ram,0x00038e2c) */
/* P24::metaObject() const */

void __thiscall P24::metaObject(P24 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00038e3c size=428

/* P24::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P24::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00038ff0 size=148

/* P24::qt_metacast(char const*) */

void __thiscall P24::qt_metacast(P24 *this,char *param_1)

{
  int iVar1;
  P24 *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P24 *)0x0;
  }
  else {
    pPVar2 = (P24 *)strcmp(param_1,"P24");
    if (pPVar2 != (P24 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00039080;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00039080:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 00039090 size=180

/* P24::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall P24::qt_metacall(P24 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P24 @ 0003914c size=168

/* P24::~P24() */

void __thiscall P24::~P24(P24 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6c28;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000391a0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000391a0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000391a0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P24 @ 0003920c size=172

/* P24::~P24() */

void __thiscall P24::~P24(P24 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6c28;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003925c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003925c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003925c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 000392d0 size=112

/* WARNING: Removing unreachable block (ram,0x0003933c) */
/* P24_Elec::metaObject() const */

void __thiscall P24_Elec::metaObject(P24_Elec *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003934c size=844

/* P24_Elec::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P24_Elec::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 000396a0 size=148

/* P24_Elec::qt_metacast(char const*) */

void __thiscall P24_Elec::qt_metacast(P24_Elec *this,char *param_1)

{
  int iVar1;
  P24_Elec *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P24_Elec *)0x0;
  }
  else {
    pPVar2 = (P24_Elec *)strcmp(param_1,"P24_Elec");
    if (pPVar2 != (P24_Elec *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00039730;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00039730:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 00039740 size=180

/* P24_Elec::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
P24_Elec::qt_metacall(P24_Elec *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P24_Elec @ 000397fc size=168

/* P24_Elec::~P24_Elec() */

void __thiscall P24_Elec::~P24_Elec(P24_Elec *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6c88;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00039850;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00039850;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00039850:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P24_Elec @ 000398bc size=172

/* P24_Elec::~P24_Elec() */

void __thiscall P24_Elec::~P24_Elec(P24_Elec *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6c88;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003990c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003990c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003990c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00039980 size=112

/* WARNING: Removing unreachable block (ram,0x000399ec) */
/* P84::metaObject() const */

void __thiscall P84::metaObject(P84 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 000399fc size=428

/* P84::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P84::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00039bb0 size=148

/* P84::qt_metacast(char const*) */

void __thiscall P84::qt_metacast(P84 *this,char *param_1)

{
  int iVar1;
  P84 *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P84 *)0x0;
  }
  else {
    pPVar2 = (P84 *)strcmp(param_1,"P84");
    if (pPVar2 != (P84 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00039c40;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00039c40:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 00039c50 size=180

/* P84::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall P84::qt_metacall(P84 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P84 @ 00039d0c size=168

/* P84::~P84() */

void __thiscall P84::~P84(P84 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6ce8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00039d60;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00039d60;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00039d60:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P84 @ 00039dcc size=172

/* P84::~P84() */

void __thiscall P84::~P84(P84 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6ce8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00039e1c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00039e1c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00039e1c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00039e90 size=112

/* WARNING: Removing unreachable block (ram,0x00039efc) */
/* P84_MV::metaObject() const */

void __thiscall P84_MV::metaObject(P84_MV *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00039f0c size=428

/* P84_MV::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P84_MV::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003a0c0 size=148

/* P84_MV::qt_metacast(char const*) */

void __thiscall P84_MV::qt_metacast(P84_MV *this,char *param_1)

{
  int iVar1;
  P84_MV *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P84_MV *)0x0;
  }
  else {
    pPVar2 = (P84_MV *)strcmp(param_1,"P84_MV");
    if (pPVar2 != (P84_MV *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003a150;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003a150:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 0003a160 size=180

/* P84_MV::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall P84_MV::qt_metacall(P84_MV *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P84_MV @ 0003a21c size=168

/* P84_MV::~P84_MV() */

void __thiscall P84_MV::~P84_MV(P84_MV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6d48;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003a270;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003a270;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003a270:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P84_MV @ 0003a2dc size=172

/* P84_MV::~P84_MV() */

void __thiscall P84_MV::~P84_MV(P84_MV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6d48;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003a32c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003a32c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003a32c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003a3a0 size=112

/* WARNING: Removing unreachable block (ram,0x0003a40c) */
/* P84_PHEV::metaObject() const */

void __thiscall P84_PHEV::metaObject(P84_PHEV *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003a41c size=844

/* P84_PHEV::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P84_PHEV::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003a770 size=148

/* P84_PHEV::qt_metacast(char const*) */

void __thiscall P84_PHEV::qt_metacast(P84_PHEV *this,char *param_1)

{
  int iVar1;
  P84_PHEV *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P84_PHEV *)0x0;
  }
  else {
    pPVar2 = (P84_PHEV *)strcmp(param_1,"P84_PHEV");
    if (pPVar2 != (P84_PHEV *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003a800;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003a800:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 0003a810 size=180

/* P84_PHEV::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
P84_PHEV::qt_metacall(P84_PHEV *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P84_PHEV @ 0003a8cc size=168

/* P84_PHEV::~P84_PHEV() */

void __thiscall P84_PHEV::~P84_PHEV(P84_PHEV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6da8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003a920;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003a920;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003a920:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P84_PHEV @ 0003a98c size=172

/* P84_PHEV::~P84_PHEV() */

void __thiscall P84_PHEV::~P84_PHEV(P84_PHEV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6da8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003a9dc;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003a9dc;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003a9dc:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003aa50 size=112

/* WARNING: Removing unreachable block (ram,0x0003aabc) */
/* P84_PHEV_MV::metaObject() const */

void __thiscall P84_PHEV_MV::metaObject(P84_PHEV_MV *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003aacc size=844

/* P84_PHEV_MV::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P84_PHEV_MV::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003ae20 size=148

/* P84_PHEV_MV::qt_metacast(char const*) */

void __thiscall P84_PHEV_MV::qt_metacast(P84_PHEV_MV *this,char *param_1)

{
  int iVar1;
  P84_PHEV_MV *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P84_PHEV_MV *)0x0;
  }
  else {
    pPVar2 = (P84_PHEV_MV *)strcmp(param_1,"P84_PHEV_MV");
    if (pPVar2 != (P84_PHEV_MV *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003aeb0;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003aeb0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 0003aec0 size=180

/* P84_PHEV_MV::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
P84_PHEV_MV::qt_metacall(P84_PHEV_MV *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P84_PHEV_MV @ 0003af7c size=168

/* P84_PHEV_MV::~P84_PHEV_MV() */

void __thiscall P84_PHEV_MV::~P84_PHEV_MV(P84_PHEV_MV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6e08;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003afd0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003afd0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003afd0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P84_PHEV_MV @ 0003b03c size=172

/* P84_PHEV_MV::~P84_PHEV_MV() */

void __thiscall P84_PHEV_MV::~P84_PHEV_MV(P84_PHEV_MV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6e08;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003b08c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003b08c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003b08c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003b100 size=112

/* WARNING: Removing unreachable block (ram,0x0003b16c) */
/* P87::metaObject() const */

void __thiscall P87::metaObject(P87 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003b17c size=428

/* P87::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P87::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003b330 size=148

/* P87::qt_metacast(char const*) */

void __thiscall P87::qt_metacast(P87 *this,char *param_1)

{
  int iVar1;
  P87 *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P87 *)0x0;
  }
  else {
    pPVar2 = (P87 *)strcmp(param_1,"P87");
    if (pPVar2 != (P87 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003b3c0;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003b3c0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 0003b3d0 size=180

/* P87::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall P87::qt_metacall(P87 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P87 @ 0003b48c size=168

/* P87::~P87() */

void __thiscall P87::~P87(P87 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6e68;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003b4e0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003b4e0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003b4e0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P87 @ 0003b54c size=172

/* P87::~P87() */

void __thiscall P87::~P87(P87 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6e68;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003b59c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003b59c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003b59c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003b610 size=112

/* WARNING: Removing unreachable block (ram,0x0003b67c) */
/* P87_MV::metaObject() const */

void __thiscall P87_MV::metaObject(P87_MV *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003b68c size=428

/* P87_MV::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P87_MV::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003b840 size=148

/* P87_MV::qt_metacast(char const*) */

void __thiscall P87_MV::qt_metacast(P87_MV *this,char *param_1)

{
  int iVar1;
  P87_MV *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P87_MV *)0x0;
  }
  else {
    pPVar2 = (P87_MV *)strcmp(param_1,"P87_MV");
    if (pPVar2 != (P87_MV *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003b8d0;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003b8d0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 0003b8e0 size=180

/* P87_MV::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall P87_MV::qt_metacall(P87_MV *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P87_MV @ 0003b99c size=168

/* P87_MV::~P87_MV() */

void __thiscall P87_MV::~P87_MV(P87_MV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6ec8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003b9f0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003b9f0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003b9f0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P87_MV @ 0003ba5c size=172

/* P87_MV::~P87_MV() */

void __thiscall P87_MV::~P87_MV(P87_MV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6ec8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003baac;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003baac;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003baac:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003bb20 size=112

/* WARNING: Removing unreachable block (ram,0x0003bb8c) */
/* P87_PHEV::metaObject() const */

void __thiscall P87_PHEV::metaObject(P87_PHEV *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003bb9c size=844

/* P87_PHEV::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P87_PHEV::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003bef0 size=148

/* P87_PHEV::qt_metacast(char const*) */

void __thiscall P87_PHEV::qt_metacast(P87_PHEV *this,char *param_1)

{
  int iVar1;
  P87_PHEV *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P87_PHEV *)0x0;
  }
  else {
    pPVar2 = (P87_PHEV *)strcmp(param_1,"P87_PHEV");
    if (pPVar2 != (P87_PHEV *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003bf80;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003bf80:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 0003bf90 size=180

/* P87_PHEV::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
P87_PHEV::qt_metacall(P87_PHEV *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P87_PHEV @ 0003c04c size=168

/* P87_PHEV::~P87_PHEV() */

void __thiscall P87_PHEV::~P87_PHEV(P87_PHEV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6f28;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003c0a0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003c0a0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003c0a0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P87_PHEV @ 0003c10c size=172

/* P87_PHEV::~P87_PHEV() */

void __thiscall P87_PHEV::~P87_PHEV(P87_PHEV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6f28;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003c15c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003c15c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003c15c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003c1d0 size=112

/* WARNING: Removing unreachable block (ram,0x0003c23c) */
/* P87_PHEV_MV::metaObject() const */

void __thiscall P87_PHEV_MV::metaObject(P87_PHEV_MV *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003c24c size=844

/* P87_PHEV_MV::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void P87_PHEV_MV::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003c5a0 size=148

/* P87_PHEV_MV::qt_metacast(char const*) */

void __thiscall P87_PHEV_MV::qt_metacast(P87_PHEV_MV *this,char *param_1)

{
  int iVar1;
  P87_PHEV_MV *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (P87_PHEV_MV *)0x0;
  }
  else {
    pPVar2 = (P87_PHEV_MV *)strcmp(param_1,"P87_PHEV_MV");
    if (pPVar2 != (P87_PHEV_MV *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003c630;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003c630:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 0003c640 size=180

/* P87_PHEV_MV::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
P87_PHEV_MV::qt_metacall(P87_PHEV_MV *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~P87_PHEV_MV @ 0003c6fc size=168

/* P87_PHEV_MV::~P87_PHEV_MV() */

void __thiscall P87_PHEV_MV::~P87_PHEV_MV(P87_PHEV_MV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6f88;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003c750;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003c750;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003c750:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~P87_PHEV_MV @ 0003c7bc size=172

/* P87_PHEV_MV::~P87_PHEV_MV() */

void __thiscall P87_PHEV_MV::~P87_PHEV_MV(P87_PHEV_MV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6f88;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003c80c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003c80c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003c80c:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003c880 size=112

/* WARNING: Removing unreachable block (ram,0x0003c8ec) */
/* PH_ambiance_7_name::metaObject() const */

void __thiscall PH_ambiance_7_name::metaObject(PH_ambiance_7_name *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003c8fc size=116

/* WARNING: Removing unreachable block (ram,0x0003c96c) */
/* PH_ambiance_7_name::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void PH_ambiance_7_name::qt_static_metacall(int param_1,int param_2,int param_3,undefined4 *param_4)

{
  if ((param_2 == 1) && (param_3 == 0)) {
    QString::operator=((QString *)*param_4,(QString *)(param_1 + 8));
    return;
  }
  return;
}



//==== qt_metacast @ 0003c978 size=148

/* PH_ambiance_7_name::qt_metacast(char const*) */

void __thiscall PH_ambiance_7_name::qt_metacast(PH_ambiance_7_name *this,char *param_1)

{
  int iVar1;
  PH_ambiance_7_name *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (PH_ambiance_7_name *)0x0;
  }
  else {
    pPVar2 = (PH_ambiance_7_name *)strcmp(param_1,"PH_ambiance_7_name");
    if (pPVar2 != (PH_ambiance_7_name *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003ca08;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003ca08:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 0003ca18 size=180

/* PH_ambiance_7_name::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
PH_ambiance_7_name::qt_metacall
          (PH_ambiance_7_name *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -1;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -1;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~PH_ambiance_7_name @ 0003cad4 size=168

/* PH_ambiance_7_name::~PH_ambiance_7_name() */

void __thiscall PH_ambiance_7_name::~PH_ambiance_7_name(PH_ambiance_7_name *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6fe8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003cb28;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003cb28;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003cb28:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~PH_ambiance_7_name @ 0003cb94 size=172

/* PH_ambiance_7_name::~PH_ambiance_7_name() */

void __thiscall PH_ambiance_7_name::~PH_ambiance_7_name(PH_ambiance_7_name *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e6fe8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003cbe4;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003cbe4;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003cbe4:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003cc58 size=112

/* WARNING: Removing unreachable block (ram,0x0003ccc4) */
/* PH_ambiance_8_name::metaObject() const */

void __thiscall PH_ambiance_8_name::metaObject(PH_ambiance_8_name *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003ccd4 size=116

/* WARNING: Removing unreachable block (ram,0x0003cd44) */
/* PH_ambiance_8_name::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void PH_ambiance_8_name::qt_static_metacall(int param_1,int param_2,int param_3,undefined4 *param_4)

{
  if ((param_2 == 1) && (param_3 == 0)) {
    QString::operator=((QString *)*param_4,(QString *)(param_1 + 8));
    return;
  }
  return;
}



//==== qt_metacast @ 0003cd50 size=148

/* PH_ambiance_8_name::qt_metacast(char const*) */

void __thiscall PH_ambiance_8_name::qt_metacast(PH_ambiance_8_name *this,char *param_1)

{
  int iVar1;
  PH_ambiance_8_name *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (PH_ambiance_8_name *)0x0;
  }
  else {
    pPVar2 = (PH_ambiance_8_name *)strcmp(param_1,"PH_ambiance_8_name");
    if (pPVar2 != (PH_ambiance_8_name *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003cde0;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003cde0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 0003cdf0 size=180

/* PH_ambiance_8_name::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
PH_ambiance_8_name::qt_metacall
          (PH_ambiance_8_name *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -1;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -1;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~PH_ambiance_8_name @ 0003ceac size=168

/* PH_ambiance_8_name::~PH_ambiance_8_name() */

void __thiscall PH_ambiance_8_name::~PH_ambiance_8_name(PH_ambiance_8_name *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7048;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003cf00;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003cf00;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003cf00:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~PH_ambiance_8_name @ 0003cf6c size=172

/* PH_ambiance_8_name::~PH_ambiance_8_name() */

void __thiscall PH_ambiance_8_name::~PH_ambiance_8_name(PH_ambiance_8_name *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7048;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003cfbc;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003cfbc;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003cfbc:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003d030 size=112

/* WARNING: Removing unreachable block (ram,0x0003d09c) */
/* PH_PPS_mode_3_name::metaObject() const */

void __thiscall PH_PPS_mode_3_name::metaObject(PH_PPS_mode_3_name *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003d0ac size=116

/* WARNING: Removing unreachable block (ram,0x0003d11c) */
/* PH_PPS_mode_3_name::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void PH_PPS_mode_3_name::qt_static_metacall(int param_1,int param_2,int param_3,undefined4 *param_4)

{
  if ((param_2 == 1) && (param_3 == 0)) {
    QString::operator=((QString *)*param_4,(QString *)(param_1 + 8));
    return;
  }
  return;
}



//==== qt_metacast @ 0003d128 size=148

/* PH_PPS_mode_3_name::qt_metacast(char const*) */

void __thiscall PH_PPS_mode_3_name::qt_metacast(PH_PPS_mode_3_name *this,char *param_1)

{
  int iVar1;
  PH_PPS_mode_3_name *pPVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (PH_PPS_mode_3_name *)0x0;
  }
  else {
    pPVar2 = (PH_PPS_mode_3_name *)strcmp(param_1,"PH_PPS_mode_3_name");
    if (pPVar2 != (PH_PPS_mode_3_name *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003d1b8;
    }
  }
  pPVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003d1b8:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar2);
}



//==== qt_metacall @ 0003d1c8 size=180

/* PH_PPS_mode_3_name::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
PH_PPS_mode_3_name::qt_metacall
          (PH_PPS_mode_3_name *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -1;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -1;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~PH_PPS_mode_3_name @ 0003d284 size=168

/* PH_PPS_mode_3_name::~PH_PPS_mode_3_name() */

void __thiscall PH_PPS_mode_3_name::~PH_PPS_mode_3_name(PH_PPS_mode_3_name *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e70a8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003d2d8;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003d2d8;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003d2d8:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~PH_PPS_mode_3_name @ 0003d344 size=172

/* PH_PPS_mode_3_name::~PH_PPS_mode_3_name() */

void __thiscall PH_PPS_mode_3_name::~PH_PPS_mode_3_name(PH_PPS_mode_3_name *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e70a8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003d394;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003d394;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003d394:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003d408 size=112

/* WARNING: Removing unreachable block (ram,0x0003d474) */
/* R82::metaObject() const */

void __thiscall R82::metaObject(R82 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003d484 size=428

/* R82::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void R82::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003d638 size=148

/* R82::qt_metacast(char const*) */

void __thiscall R82::qt_metacast(R82 *this,char *param_1)

{
  int iVar1;
  R82 *pRVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (R82 *)0x0;
  }
  else {
    pRVar2 = (R82 *)strcmp(param_1,"R82");
    if (pRVar2 != (R82 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003d6c8;
    }
  }
  pRVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003d6c8:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pRVar2);
}



//==== qt_metacall @ 0003d6d8 size=180

/* R82::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall R82::qt_metacall(R82 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~R82 @ 0003d794 size=168

/* R82::~R82() */

void __thiscall R82::~R82(R82 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7108;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003d7e8;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003d7e8;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003d7e8:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~R82 @ 0003d854 size=172

/* R82::~R82() */

void __thiscall R82::~R82(R82 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7108;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003d8a4;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003d8a4;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003d8a4:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003d918 size=112

/* WARNING: Removing unreachable block (ram,0x0003d984) */
/* R82_PHEV::metaObject() const */

void __thiscall R82_PHEV::metaObject(R82_PHEV *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003d994 size=844

/* R82_PHEV::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void R82_PHEV::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003dce8 size=148

/* R82_PHEV::qt_metacast(char const*) */

void __thiscall R82_PHEV::qt_metacast(R82_PHEV *this,char *param_1)

{
  int iVar1;
  R82_PHEV *pRVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (R82_PHEV *)0x0;
  }
  else {
    pRVar2 = (R82_PHEV *)strcmp(param_1,"R82_PHEV");
    if (pRVar2 != (R82_PHEV *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003dd78;
    }
  }
  pRVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003dd78:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pRVar2);
}



//==== qt_metacall @ 0003dd88 size=180

/* R82_PHEV::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
R82_PHEV::qt_metacall(R82_PHEV *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~R82_PHEV @ 0003de44 size=168

/* R82_PHEV::~R82_PHEV() */

void __thiscall R82_PHEV::~R82_PHEV(R82_PHEV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7168;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003de98;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003de98;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003de98:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~R82_PHEV @ 0003df04 size=172

/* R82_PHEV::~R82_PHEV() */

void __thiscall R82_PHEV::~R82_PHEV(R82_PHEV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7168;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003df54;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003df54;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003df54:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003dfc8 size=112

/* WARNING: Removing unreachable block (ram,0x0003e034) */
/* R82_PHEV_Perfo::metaObject() const */

void __thiscall R82_PHEV_Perfo::metaObject(R82_PHEV_Perfo *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003e044 size=844

/* R82_PHEV_Perfo::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void R82_PHEV_Perfo::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003e398 size=148

/* R82_PHEV_Perfo::qt_metacast(char const*) */

void __thiscall R82_PHEV_Perfo::qt_metacast(R82_PHEV_Perfo *this,char *param_1)

{
  int iVar1;
  R82_PHEV_Perfo *pRVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (R82_PHEV_Perfo *)0x0;
  }
  else {
    pRVar2 = (R82_PHEV_Perfo *)strcmp(param_1,"R82_PHEV_Perfo");
    if (pRVar2 != (R82_PHEV_Perfo *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003e428;
    }
  }
  pRVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003e428:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pRVar2);
}



//==== qt_metacall @ 0003e438 size=180

/* R82_PHEV_Perfo::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
R82_PHEV_Perfo::qt_metacall(R82_PHEV_Perfo *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~R82_PHEV_Perfo @ 0003e4f4 size=168

/* R82_PHEV_Perfo::~R82_PHEV_Perfo() */

void __thiscall R82_PHEV_Perfo::~R82_PHEV_Perfo(R82_PHEV_Perfo *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e71c8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003e548;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003e548;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003e548:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~R82_PHEV_Perfo @ 0003e5b4 size=172

/* R82_PHEV_Perfo::~R82_PHEV_Perfo() */

void __thiscall R82_PHEV_Perfo::~R82_PHEV_Perfo(R82_PHEV_Perfo *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e71c8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003e604;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003e604;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003e604:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003e678 size=112

/* WARNING: Removing unreachable block (ram,0x0003e6e4) */
/* R83::metaObject() const */

void __thiscall R83::metaObject(R83 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003e6f4 size=428

/* R83::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void R83::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003e8a8 size=148

/* R83::qt_metacast(char const*) */

void __thiscall R83::qt_metacast(R83 *this,char *param_1)

{
  int iVar1;
  R83 *pRVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (R83 *)0x0;
  }
  else {
    pRVar2 = (R83 *)strcmp(param_1,"R83");
    if (pRVar2 != (R83 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003e938;
    }
  }
  pRVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003e938:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pRVar2);
}



//==== qt_metacall @ 0003e948 size=180

/* R83::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall R83::qt_metacall(R83 *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~R83 @ 0003ea04 size=168

/* R83::~R83() */

void __thiscall R83::~R83(R83 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7228;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003ea58;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003ea58;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003ea58:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~R83 @ 0003eac4 size=172

/* R83::~R83() */

void __thiscall R83::~R83(R83 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7228;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003eb14;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003eb14;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003eb14:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003eb88 size=112

/* WARNING: Removing unreachable block (ram,0x0003ebf4) */
/* R83_PHEV::metaObject() const */

void __thiscall R83_PHEV::metaObject(R83_PHEV *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003ec04 size=844

/* R83_PHEV::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void R83_PHEV::qt_static_metacall(int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003ef58 size=148

/* R83_PHEV::qt_metacast(char const*) */

void __thiscall R83_PHEV::qt_metacast(R83_PHEV *this,char *param_1)

{
  int iVar1;
  R83_PHEV *pRVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (R83_PHEV *)0x0;
  }
  else {
    pRVar2 = (R83_PHEV *)strcmp(param_1,"R83_PHEV");
    if (pRVar2 != (R83_PHEV *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003efe8;
    }
  }
  pRVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003efe8:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pRVar2);
}



//==== qt_metacall @ 0003eff8 size=180

/* R83_PHEV::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
R83_PHEV::qt_metacall(R83_PHEV *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~R83_PHEV @ 0003f0b4 size=168

/* R83_PHEV::~R83_PHEV() */

void __thiscall R83_PHEV::~R83_PHEV(R83_PHEV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7288;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003f108;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003f108;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003f108:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~R83_PHEV @ 0003f174 size=172

/* R83_PHEV::~R83_PHEV() */

void __thiscall R83_PHEV::~R83_PHEV(R83_PHEV *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7288;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003f1c4;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003f1c4;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003f1c4:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003f238 size=112

/* WARNING: Removing unreachable block (ram,0x0003f2a4) */
/* R83_PHEV_Perfo::metaObject() const */

void __thiscall R83_PHEV_Perfo::metaObject(R83_PHEV_Perfo *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003f2b4 size=844

/* R83_PHEV_Perfo::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void R83_PHEV_Perfo::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
      break;
    case 0x14:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x32);
      break;
    case 0x15:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x34);
      break;
    case 0x16:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x36);
      break;
    case 0x17:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x38);
      break;
    case 0x18:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3a);
      break;
    case 0x19:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3c);
      break;
    case 0x1a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x3e);
      break;
    case 0x1b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x40);
      break;
    case 0x1c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x42);
      break;
    case 0x1d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x44);
      break;
    case 0x1e:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x46);
      break;
    case 0x1f:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x48);
      break;
    case 0x20:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4a);
      break;
    case 0x21:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4c);
      break;
    case 0x22:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x4e);
      break;
    case 0x23:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x50);
      break;
    case 0x24:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x52);
      break;
    case 0x25:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
      break;
    case 0x26:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
      break;
    case 0x27:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
      break;
    case 0x28:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
      break;
    case 0x29:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
      break;
    case 0x2a:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
      break;
    case 0x2b:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
      break;
    case 0x2c:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
      break;
    case 0x2d:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003f608 size=148

/* R83_PHEV_Perfo::qt_metacast(char const*) */

void __thiscall R83_PHEV_Perfo::qt_metacast(R83_PHEV_Perfo *this,char *param_1)

{
  int iVar1;
  R83_PHEV_Perfo *pRVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (R83_PHEV_Perfo *)0x0;
  }
  else {
    pRVar2 = (R83_PHEV_Perfo *)strcmp(param_1,"R83_PHEV_Perfo");
    if (pRVar2 != (R83_PHEV_Perfo *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0003f698;
    }
  }
  pRVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0003f698:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pRVar2);
}



//==== qt_metacall @ 0003f6a8 size=180

/* R83_PHEV_Perfo::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
R83_PHEV_Perfo::qt_metacall(R83_PHEV_Perfo *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x2e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x2e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~R83_PHEV_Perfo @ 0003f764 size=168

/* R83_PHEV_Perfo::~R83_PHEV_Perfo() */

void __thiscall R83_PHEV_Perfo::~R83_PHEV_Perfo(R83_PHEV_Perfo *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e72e8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003f7b8;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003f7b8;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003f7b8:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~R83_PHEV_Perfo @ 0003f824 size=172

/* R83_PHEV_Perfo::~R83_PHEV_Perfo() */

void __thiscall R83_PHEV_Perfo::~R83_PHEV_Perfo(R83_PHEV_Perfo *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e72e8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0003f874;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0003f874;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003f874:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0003f8e8 size=112

/* WARNING: Removing unreachable block (ram,0x0003f954) */
/* settings_2571_Label_SkinName_Pixel_ambiance_1::metaObject() const */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_1::metaObject
          (settings_2571_Label_SkinName_Pixel_ambiance_1 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0003f964 size=4748

/* WARNING: Removing unreachable block (ram,0x00040ab0) */
/* WARNING: Removing unreachable block (ram,0x00040aac) */
/* WARNING: Removing unreachable block (ram,0x00040ac8) */
/* WARNING: Removing unreachable block (ram,0x00040ad0) */
/* WARNING: Removing unreachable block (ram,0x00040ac0) */
/* WARNING: Removing unreachable block (ram,0x00040abc) */
/* WARNING: Removing unreachable block (ram,0x00040adc) */
/* WARNING: Removing unreachable block (ram,0x00040aa0) */
/* WARNING: Removing unreachable block (ram,0x00040ad8) */
/* WARNING: Removing unreachable block (ram,0x00040aa4) */
/* WARNING: Removing unreachable block (ram,0x00040b78) */
/* WARNING: Removing unreachable block (ram,0x00040b80) */
/* WARNING: Removing unreachable block (ram,0x00040b88) */
/* WARNING: Removing unreachable block (ram,0x00040b90) */
/* WARNING: Removing unreachable block (ram,0x00040b98) */
/* WARNING: Removing unreachable block (ram,0x00040ba0) */
/* WARNING: Removing unreachable block (ram,0x00040ba8) */
/* WARNING: Removing unreachable block (ram,0x00040bb0) */
/* WARNING: Removing unreachable block (ram,0x00040bb8) */
/* WARNING: Removing unreachable block (ram,0x00040bc0) */
/* WARNING: Removing unreachable block (ram,0x00040bc8) */
/* WARNING: Removing unreachable block (ram,0x00040bd0) */
/* WARNING: Removing unreachable block (ram,0x00040bd8) */
/* WARNING: Removing unreachable block (ram,0x00040be0) */
/* WARNING: Removing unreachable block (ram,0x00040be8) */
/* WARNING: Removing unreachable block (ram,0x00040bf0) */
/* WARNING: Removing unreachable block (ram,0x00040b38) */
/* WARNING: Removing unreachable block (ram,0x00040b40) */
/* WARNING: Removing unreachable block (ram,0x00040b48) */
/* WARNING: Removing unreachable block (ram,0x00040b50) */
/* WARNING: Removing unreachable block (ram,0x00040b58) */
/* WARNING: Removing unreachable block (ram,0x00040b60) */
/* WARNING: Removing unreachable block (ram,0x00040b68) */
/* WARNING: Removing unreachable block (ram,0x00040b70) */
/* WARNING: Removing unreachable block (ram,0x00040b18) */
/* WARNING: Removing unreachable block (ram,0x00040b20) */
/* WARNING: Removing unreachable block (ram,0x00040b28) */
/* WARNING: Removing unreachable block (ram,0x00040b30) */
/* WARNING: Removing unreachable block (ram,0x00040b08) */
/* WARNING: Removing unreachable block (ram,0x00040b10) */
/* WARNING: Removing unreachable block (ram,0x00040b00) */
/* WARNING: Removing unreachable block (ram,0x00040afc) */
/* WARNING: Removing unreachable block (ram,0x00040af4) */
/* WARNING: Removing unreachable block (ram,0x00040b04) */
/* WARNING: Removing unreachable block (ram,0x00040b14) */
/* WARNING: Removing unreachable block (ram,0x00040b0c) */
/* WARNING: Removing unreachable block (ram,0x00040b34) */
/* WARNING: Removing unreachable block (ram,0x00040b2c) */
/* WARNING: Removing unreachable block (ram,0x00040b24) */
/* WARNING: Removing unreachable block (ram,0x00040b1c) */
/* WARNING: Removing unreachable block (ram,0x00040b74) */
/* WARNING: Removing unreachable block (ram,0x00040b6c) */
/* WARNING: Removing unreachable block (ram,0x00040b64) */
/* WARNING: Removing unreachable block (ram,0x00040b5c) */
/* WARNING: Removing unreachable block (ram,0x00040b54) */
/* WARNING: Removing unreachable block (ram,0x00040b4c) */
/* WARNING: Removing unreachable block (ram,0x00040b44) */
/* WARNING: Removing unreachable block (ram,0x00040b3c) */
/* WARNING: Removing unreachable block (ram,0x00040bf4) */
/* WARNING: Removing unreachable block (ram,0x00040bec) */
/* WARNING: Removing unreachable block (ram,0x00040be4) */
/* WARNING: Removing unreachable block (ram,0x00040bdc) */
/* WARNING: Removing unreachable block (ram,0x00040bd4) */
/* WARNING: Removing unreachable block (ram,0x00040bcc) */
/* WARNING: Removing unreachable block (ram,0x00040bc4) */
/* WARNING: Removing unreachable block (ram,0x00040bbc) */
/* WARNING: Removing unreachable block (ram,0x00040bb4) */
/* WARNING: Removing unreachable block (ram,0x00040bac) */
/* WARNING: Removing unreachable block (ram,0x00040ba4) */
/* WARNING: Removing unreachable block (ram,0x00040b9c) */
/* WARNING: Removing unreachable block (ram,0x00040b94) */
/* WARNING: Removing unreachable block (ram,0x00040b8c) */
/* WARNING: Removing unreachable block (ram,0x00040b84) */
/* WARNING: Removing unreachable block (ram,0x00040b7c) */
/* WARNING: Removing unreachable block (ram,0x00040af8) */
/* WARNING: Removing unreachable block (ram,0x00040ae8) */
/* WARNING: Removing unreachable block (ram,0x00040ae4) */
/* WARNING: Removing unreachable block (ram,0x00040aec) */
/* WARNING: Removing unreachable block (ram,0x00040ae0) */
/* WARNING: Removing unreachable block (ram,0x00040ac4) */
/* WARNING: Removing unreachable block (ram,0x00040ad4) */
/* WARNING: Removing unreachable block (ram,0x00040acc) */
/* WARNING: Removing unreachable block (ram,0x00040ab8) */
/* WARNING: Removing unreachable block (ram,0x00040ab4) */
/* WARNING: Removing unreachable block (ram,0x00040aa8) */
/* WARNING: Removing unreachable block (ram,0x00040af0) */
/* settings_2571_Label_SkinName_Pixel_ambiance_1::qt_static_metacall(QObject*, QMetaObject::Call,
   int, void**) */

void settings_2571_Label_SkinName_Pixel_ambiance_1::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  QColor *pQVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_2 != 1) goto switchD_0003f9b0_default;
  this = (QString *)*param_4;
  switch(param_3) {
  case 0:
    QString::operator=(this,(QString *)(param_1 + 8));
    return;
  case 1:
    QString::operator=(this,(QString *)(param_1 + 0xc));
    return;
  case 2:
    QString::operator=(this,(QString *)(param_1 + 0x10));
    return;
  case 3:
    QString::operator=(this,(QString *)(param_1 + 0x14));
    return;
  case 4:
    QString::operator=(this,(QString *)(param_1 + 0x18));
    return;
  case 5:
    QString::operator=(this,(QString *)(param_1 + 0x1c));
    return;
  case 6:
    QString::operator=(this,(QString *)(param_1 + 0x20));
    return;
  case 7:
    QString::operator=(this,(QString *)(param_1 + 0x24));
    return;
  case 8:
    QString::operator=(this,(QString *)(param_1 + 0x28));
    return;
  case 9:
    QString::operator=(this,(QString *)(param_1 + 0x2c));
    return;
  case 10:
    QString::operator=(this,(QString *)(param_1 + 0x30));
    return;
  case 0xb:
    QString::operator=(this,(QString *)(param_1 + 0x34));
    return;
  case 0xc:
    QString::operator=(this,(QString *)(param_1 + 0x38));
    return;
  case 0xd:
    QString::operator=(this,(QString *)(param_1 + 0x3c));
    return;
  case 0xe:
    QString::operator=(this,(QString *)(param_1 + 0x40));
    return;
  case 0xf:
    QString::operator=(this,(QString *)(param_1 + 0x44));
    return;
  case 0x10:
    QString::operator=(this,(QString *)(param_1 + 0x48));
    return;
  case 0x11:
    QString::operator=(this,(QString *)(param_1 + 0x4c));
    return;
  case 0x12:
    QString::operator=(this,(QString *)(param_1 + 0x50));
    return;
  case 0x13:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
    break;
  case 0x14:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
    break;
  case 0x15:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
    break;
  case 0x16:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
    break;
  case 0x17:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
    break;
  case 0x18:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
    break;
  case 0x19:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
    break;
  case 0x1a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
    break;
  case 0x1b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    break;
  case 0x1c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x66);
    break;
  case 0x1d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x68);
    break;
  case 0x1e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6a);
    break;
  case 0x1f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6c);
    break;
  case 0x20:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6e);
    break;
  case 0x21:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x70);
    break;
  case 0x22:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x72);
    break;
  case 0x23:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x74);
    break;
  case 0x24:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x76);
    break;
  case 0x25:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x78);
    break;
  case 0x26:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7a);
    break;
  case 0x27:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7c);
    break;
  case 0x28:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7e);
    break;
  case 0x29:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x80);
    break;
  case 0x2a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x82);
    break;
  case 0x2b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x84);
    break;
  case 0x2c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x86);
    break;
  case 0x2d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x88);
    break;
  case 0x2e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8a);
    break;
  case 0x2f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8c);
    break;
  case 0x30:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8e);
    break;
  case 0x31:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x90);
    break;
  case 0x32:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x92);
    break;
  case 0x33:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x94);
    break;
  case 0x34:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x96);
    break;
  case 0x35:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x98);
    break;
  case 0x36:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9a);
    break;
  case 0x37:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9c);
    break;
  case 0x38:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9e);
    break;
  case 0x39:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa0);
    break;
  case 0x3a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa2);
    break;
  case 0x3b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa4);
    break;
  case 0x3c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa6);
    break;
  case 0x3d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa8);
    break;
  case 0x3e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xaa);
    break;
  case 0x3f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xac);
    break;
  case 0x40:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xae);
    break;
  case 0x41:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb0);
    break;
  case 0x42:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb2);
    break;
  case 0x43:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb4);
    break;
  case 0x44:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb6);
    break;
  case 0x45:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb8);
    break;
  case 0x46:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xba);
    break;
  case 0x47:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbc);
    break;
  case 0x48:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbe);
    break;
  case 0x49:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc0);
    break;
  case 0x4a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc2);
    break;
  case 0x4b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc4);
    break;
  case 0x4c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc6);
    break;
  case 0x4d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 200);
    break;
  case 0x4e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xca);
    break;
  case 0x4f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xcc);
    break;
  case 0x50:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xce);
    break;
  case 0x51:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd0);
    break;
  case 0x52:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd2);
    break;
  case 0x53:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd4);
    break;
  case 0x54:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd6);
    break;
  case 0x55:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd8);
    break;
  case 0x56:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xda);
    break;
  case 0x57:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xdc);
    break;
  case 0x58:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xde);
    break;
  case 0x59:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe0);
    break;
  case 0x5a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe2);
    break;
  case 0x5b:
    pQVar2 = (QColor *)(param_1 + 0xe4);
    goto LAB_0001bbfc;
  case 0x5c:
    pQVar2 = (QColor *)(param_1 + 0xf4);
    goto LAB_0001bbfc;
  case 0x5d:
    pQVar2 = (QColor *)(param_1 + 0x104);
    goto LAB_0001bbfc;
  case 0x5e:
    pQVar2 = (QColor *)(param_1 + 0x114);
    goto LAB_0001bbfc;
  case 0x5f:
    pQVar2 = (QColor *)(param_1 + 0x124);
    goto LAB_0001bbfc;
  case 0x60:
    pQVar2 = (QColor *)(param_1 + 0x134);
    goto LAB_0001bbfc;
  case 0x61:
    pQVar2 = (QColor *)(param_1 + 0x144);
    goto LAB_0001bbfc;
  case 0x62:
    pQVar2 = (QColor *)(param_1 + 0x154);
    goto LAB_0001bbfc;
  case 99:
    pQVar2 = (QColor *)(param_1 + 0x164);
    goto LAB_0001bbfc;
  case 100:
    pQVar2 = (QColor *)(param_1 + 0x174);
    goto LAB_0001bbfc;
  case 0x65:
    pQVar2 = (QColor *)(param_1 + 0x184);
    goto LAB_0001bbfc;
  case 0x66:
    pQVar2 = (QColor *)(param_1 + 0x194);
    goto LAB_0001bbfc;
  case 0x67:
    pQVar2 = (QColor *)(param_1 + 0x1a4);
    goto LAB_0001bbfc;
  case 0x68:
    pQVar2 = (QColor *)(param_1 + 0x1b4);
    goto LAB_0001bbfc;
  case 0x69:
    pQVar2 = (QColor *)(param_1 + 0x1c4);
    goto LAB_0001bbfc;
  case 0x6a:
    pQVar2 = (QColor *)(param_1 + 0x1d4);
    goto LAB_0001bbfc;
  case 0x6b:
    pQVar2 = (QColor *)(param_1 + 0x1e4);
    goto LAB_0001bbfc;
  case 0x6c:
    pQVar2 = (QColor *)(param_1 + 500);
    goto LAB_0001bbfc;
  case 0x6d:
    pQVar2 = (QColor *)(param_1 + 0x204);
    goto LAB_0001bbfc;
  case 0x6e:
    pQVar2 = (QColor *)(param_1 + 0x214);
    goto LAB_0001bbfc;
  case 0x6f:
    pQVar2 = (QColor *)(param_1 + 0x224);
    goto LAB_0001bbfc;
  case 0x70:
    pQVar2 = (QColor *)(param_1 + 0x234);
    goto LAB_0001bbfc;
  case 0x71:
    pQVar2 = (QColor *)(param_1 + 0x244);
    goto LAB_0001bbfc;
  case 0x72:
    pQVar2 = (QColor *)(param_1 + 0x254);
    goto LAB_0001bbfc;
  case 0x73:
    pQVar2 = (QColor *)(param_1 + 0x264);
    goto LAB_0001bbfc;
  case 0x74:
    pQVar2 = (QColor *)(param_1 + 0x274);
    goto LAB_0001bbfc;
  case 0x75:
    pQVar2 = (QColor *)(param_1 + 0x284);
    goto LAB_0001bbfc;
  case 0x76:
    pQVar2 = (QColor *)(param_1 + 0x294);
    goto LAB_0001bbfc;
  case 0x77:
    pQVar2 = (QColor *)(param_1 + 0x2a4);
    goto LAB_0001bbfc;
  case 0x78:
    pQVar2 = (QColor *)(param_1 + 0x2b4);
    goto LAB_0001bbfc;
  case 0x79:
    pQVar2 = (QColor *)(param_1 + 0x2c4);
    goto LAB_0001bbfc;
  case 0x7a:
    pQVar2 = (QColor *)(param_1 + 0x2d4);
    goto LAB_0001bbfc;
  case 0x7b:
    pQVar2 = (QColor *)(param_1 + 0x2e4);
    goto LAB_0001bbfc;
  case 0x7c:
    pQVar2 = (QColor *)(param_1 + 0x2f4);
    goto LAB_0001bbfc;
  case 0x7d:
    pQVar2 = (QColor *)(param_1 + 0x304);
    goto LAB_0001bbfc;
  case 0x7e:
    pQVar2 = (QColor *)(param_1 + 0x314);
    goto LAB_0001bbfc;
  case 0x7f:
    pQVar2 = (QColor *)(param_1 + 0x324);
    goto LAB_0001bbfc;
  case 0x80:
    pQVar2 = (QColor *)(param_1 + 0x334);
    goto LAB_0001bbfc;
  case 0x81:
    pQVar2 = (QColor *)(param_1 + 0x344);
    goto LAB_0001bbfc;
  case 0x82:
    pQVar2 = (QColor *)(param_1 + 0x354);
    goto LAB_0001bbfc;
  case 0x83:
    pQVar2 = (QColor *)(param_1 + 0x364);
    goto LAB_0001bbfc;
  case 0x84:
    pQVar2 = (QColor *)(param_1 + 0x374);
    goto LAB_0001bbfc;
  case 0x85:
    pQVar2 = (QColor *)(param_1 + 900);
    goto LAB_0001bbfc;
  case 0x86:
    pQVar2 = (QColor *)(param_1 + 0x394);
    goto LAB_0001bbfc;
  case 0x87:
    pQVar2 = (QColor *)(param_1 + 0x3a4);
    goto LAB_0001bbfc;
  case 0x88:
    pQVar2 = (QColor *)(param_1 + 0x3b4);
    goto LAB_0001bbfc;
  case 0x89:
    pQVar2 = (QColor *)(param_1 + 0x3c4);
    goto LAB_0001bbfc;
  case 0x8a:
    pQVar2 = (QColor *)(param_1 + 0x3d4);
    goto LAB_0001bbfc;
  case 0x8b:
    pQVar2 = (QColor *)(param_1 + 0x3e4);
    goto LAB_0001bbfc;
  case 0x8c:
    pQVar2 = (QColor *)(param_1 + 0x3f4);
    goto LAB_0001bbfc;
  case 0x8d:
    pQVar2 = (QColor *)(param_1 + 0x404);
    goto LAB_0001bbfc;
  case 0x8e:
    pQVar2 = (QColor *)(param_1 + 0x414);
    goto LAB_0001bbfc;
  case 0x8f:
    pQVar2 = (QColor *)(param_1 + 0x424);
    goto LAB_0001bbfc;
  case 0x90:
    pQVar2 = (QColor *)(param_1 + 0x434);
    goto LAB_0001bbfc;
  case 0x91:
    pQVar2 = (QColor *)(param_1 + 0x444);
    goto LAB_0001bbfc;
  case 0x92:
    pQVar2 = (QColor *)(param_1 + 0x454);
    goto LAB_0001bbfc;
  case 0x93:
    pQVar2 = (QColor *)(param_1 + 0x464);
    goto LAB_0001bbfc;
  case 0x94:
    pQVar2 = (QColor *)(param_1 + 0x474);
    goto LAB_0001bbfc;
  case 0x95:
    pQVar2 = (QColor *)(param_1 + 0x484);
    goto LAB_0001bbfc;
  case 0x96:
    pQVar2 = (QColor *)(param_1 + 0x494);
    goto LAB_0001bbfc;
  case 0x97:
    pQVar2 = (QColor *)(param_1 + 0x4a4);
    goto LAB_0001bbfc;
  case 0x98:
    pQVar2 = (QColor *)(param_1 + 0x4b4);
    goto LAB_0001bbfc;
  case 0x99:
    pQVar2 = (QColor *)(param_1 + 0x4c4);
    goto LAB_0001bbfc;
  case 0x9a:
    pQVar2 = (QColor *)(param_1 + 0x4d4);
    goto LAB_0001bbfc;
  case 0x9b:
    pQVar2 = (QColor *)(param_1 + 0x4e4);
    goto LAB_0001bbfc;
  case 0x9c:
    pQVar2 = (QColor *)(param_1 + 0x4f4);
    goto LAB_0001bbfc;
  case 0x9d:
    pQVar2 = (QColor *)(param_1 + 0x504);
LAB_0001bbfc:
    QColor::operator=((QColor *)this,pQVar2);
    return;
  }
switchD_0003f9b0_default:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00040bf8 size=148

/* settings_2571_Label_SkinName_Pixel_ambiance_1::qt_metacast(char const*) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_1::qt_metacast
          (settings_2571_Label_SkinName_Pixel_ambiance_1 *this,char *param_1)

{
  int iVar1;
  settings_2571_Label_SkinName_Pixel_ambiance_1 *psVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (settings_2571_Label_SkinName_Pixel_ambiance_1 *)0x0;
  }
  else {
    psVar2 = (settings_2571_Label_SkinName_Pixel_ambiance_1 *)
             strcmp(param_1,"settings_2571_Label_SkinName_Pixel_ambiance_1");
    if (psVar2 != (settings_2571_Label_SkinName_Pixel_ambiance_1 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00040c88;
    }
  }
  psVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00040c88:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(psVar2);
}



//==== qt_metacall @ 00040c98 size=180

/* settings_2571_Label_SkinName_Pixel_ambiance_1::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_1::qt_metacall
          (settings_2571_Label_SkinName_Pixel_ambiance_1 *this,uint param_2,undefined4 param_3,
          undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x9e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x9e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_1 @ 00040d54 size=1460

/* settings_2571_Label_SkinName_Pixel_ambiance_1::~settings_2571_Label_SkinName_Pixel_ambiance_1()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_1::~settings_2571_Label_SkinName_Pixel_ambiance_1
          (settings_2571_Label_SkinName_Pixel_ambiance_1 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x50);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7348;
  if (iVar4 == 0) {
LAB_00040d98:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x50);
      goto LAB_00040d98;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x4c);
  if (*(int *)pQVar3 == 0) {
LAB_00040db4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x4c);
      goto LAB_00040db4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x48);
  if (*(int *)pQVar3 == 0) {
LAB_00040dd0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x48);
      goto LAB_00040dd0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x44);
  if (*(int *)pQVar3 == 0) {
LAB_00040dec:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x44);
      goto LAB_00040dec;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x40);
  if (*(int *)pQVar3 == 0) {
LAB_00040e08:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x40);
      goto LAB_00040e08;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x3c);
  if (*(int *)pQVar3 == 0) {
LAB_00040e24:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x3c);
      goto LAB_00040e24;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x38);
  if (*(int *)pQVar3 == 0) {
LAB_00040e40:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x38);
      goto LAB_00040e40;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x34);
  if (*(int *)pQVar3 == 0) {
LAB_00040e5c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x34);
      goto LAB_00040e5c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x30);
  if (*(int *)pQVar3 == 0) {
LAB_00040e78:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x30);
      goto LAB_00040e78;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x2c);
  if (*(int *)pQVar3 == 0) {
LAB_00040e94:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x2c);
      goto LAB_00040e94;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x28);
  if (*(int *)pQVar3 == 0) {
LAB_00040eb0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x28);
      goto LAB_00040eb0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x24);
  if (*(int *)pQVar3 == 0) {
LAB_00040ecc:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x24);
      goto LAB_00040ecc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x20);
  if (*(int *)pQVar3 == 0) {
LAB_00040ee8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x20);
      goto LAB_00040ee8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x1c);
  if (*(int *)pQVar3 == 0) {
LAB_00040f04:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x1c);
      goto LAB_00040f04;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x18);
  if (*(int *)pQVar3 == 0) {
LAB_00040f20:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x18);
      goto LAB_00040f20;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x14);
  if (*(int *)pQVar3 == 0) {
LAB_00040f3c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_00040f3c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar3 == 0) {
LAB_00040f58:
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
      goto LAB_00040f58;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_00040f74:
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
      goto LAB_00040f74;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_00040f9c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00040f9c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00040f9c:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_1 @ 000413f8 size=80

/* settings_2571_Label_SkinName_Pixel_ambiance_1::~settings_2571_Label_SkinName_Pixel_ambiance_1()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_1::~settings_2571_Label_SkinName_Pixel_ambiance_1
          (settings_2571_Label_SkinName_Pixel_ambiance_1 *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~settings_2571_Label_SkinName_Pixel_ambiance_1(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00041450 size=112

/* WARNING: Removing unreachable block (ram,0x000414bc) */
/* settings_2571_Label_SkinName_Pixel_ambiance_2::metaObject() const */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_2::metaObject
          (settings_2571_Label_SkinName_Pixel_ambiance_2 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 000414cc size=4748

/* WARNING: Removing unreachable block (ram,0x00042618) */
/* WARNING: Removing unreachable block (ram,0x00042614) */
/* WARNING: Removing unreachable block (ram,0x00042630) */
/* WARNING: Removing unreachable block (ram,0x00042638) */
/* WARNING: Removing unreachable block (ram,0x00042628) */
/* WARNING: Removing unreachable block (ram,0x00042624) */
/* WARNING: Removing unreachable block (ram,0x00042644) */
/* WARNING: Removing unreachable block (ram,0x00042608) */
/* WARNING: Removing unreachable block (ram,0x00042640) */
/* WARNING: Removing unreachable block (ram,0x0004260c) */
/* WARNING: Removing unreachable block (ram,0x000426e0) */
/* WARNING: Removing unreachable block (ram,0x000426e8) */
/* WARNING: Removing unreachable block (ram,0x000426f0) */
/* WARNING: Removing unreachable block (ram,0x000426f8) */
/* WARNING: Removing unreachable block (ram,0x00042700) */
/* WARNING: Removing unreachable block (ram,0x00042708) */
/* WARNING: Removing unreachable block (ram,0x00042710) */
/* WARNING: Removing unreachable block (ram,0x00042718) */
/* WARNING: Removing unreachable block (ram,0x00042720) */
/* WARNING: Removing unreachable block (ram,0x00042728) */
/* WARNING: Removing unreachable block (ram,0x00042730) */
/* WARNING: Removing unreachable block (ram,0x00042738) */
/* WARNING: Removing unreachable block (ram,0x00042740) */
/* WARNING: Removing unreachable block (ram,0x00042748) */
/* WARNING: Removing unreachable block (ram,0x00042750) */
/* WARNING: Removing unreachable block (ram,0x00042758) */
/* WARNING: Removing unreachable block (ram,0x000426a0) */
/* WARNING: Removing unreachable block (ram,0x000426a8) */
/* WARNING: Removing unreachable block (ram,0x000426b0) */
/* WARNING: Removing unreachable block (ram,0x000426b8) */
/* WARNING: Removing unreachable block (ram,0x000426c0) */
/* WARNING: Removing unreachable block (ram,0x000426c8) */
/* WARNING: Removing unreachable block (ram,0x000426d0) */
/* WARNING: Removing unreachable block (ram,0x000426d8) */
/* WARNING: Removing unreachable block (ram,0x00042680) */
/* WARNING: Removing unreachable block (ram,0x00042688) */
/* WARNING: Removing unreachable block (ram,0x00042690) */
/* WARNING: Removing unreachable block (ram,0x00042698) */
/* WARNING: Removing unreachable block (ram,0x00042670) */
/* WARNING: Removing unreachable block (ram,0x00042678) */
/* WARNING: Removing unreachable block (ram,0x00042668) */
/* WARNING: Removing unreachable block (ram,0x00042664) */
/* WARNING: Removing unreachable block (ram,0x0004265c) */
/* WARNING: Removing unreachable block (ram,0x0004266c) */
/* WARNING: Removing unreachable block (ram,0x0004267c) */
/* WARNING: Removing unreachable block (ram,0x00042674) */
/* WARNING: Removing unreachable block (ram,0x0004269c) */
/* WARNING: Removing unreachable block (ram,0x00042694) */
/* WARNING: Removing unreachable block (ram,0x0004268c) */
/* WARNING: Removing unreachable block (ram,0x00042684) */
/* WARNING: Removing unreachable block (ram,0x000426dc) */
/* WARNING: Removing unreachable block (ram,0x000426d4) */
/* WARNING: Removing unreachable block (ram,0x000426cc) */
/* WARNING: Removing unreachable block (ram,0x000426c4) */
/* WARNING: Removing unreachable block (ram,0x000426bc) */
/* WARNING: Removing unreachable block (ram,0x000426b4) */
/* WARNING: Removing unreachable block (ram,0x000426ac) */
/* WARNING: Removing unreachable block (ram,0x000426a4) */
/* WARNING: Removing unreachable block (ram,0x0004275c) */
/* WARNING: Removing unreachable block (ram,0x00042754) */
/* WARNING: Removing unreachable block (ram,0x0004274c) */
/* WARNING: Removing unreachable block (ram,0x00042744) */
/* WARNING: Removing unreachable block (ram,0x0004273c) */
/* WARNING: Removing unreachable block (ram,0x00042734) */
/* WARNING: Removing unreachable block (ram,0x0004272c) */
/* WARNING: Removing unreachable block (ram,0x00042724) */
/* WARNING: Removing unreachable block (ram,0x0004271c) */
/* WARNING: Removing unreachable block (ram,0x00042714) */
/* WARNING: Removing unreachable block (ram,0x0004270c) */
/* WARNING: Removing unreachable block (ram,0x00042704) */
/* WARNING: Removing unreachable block (ram,0x000426fc) */
/* WARNING: Removing unreachable block (ram,0x000426f4) */
/* WARNING: Removing unreachable block (ram,0x000426ec) */
/* WARNING: Removing unreachable block (ram,0x000426e4) */
/* WARNING: Removing unreachable block (ram,0x00042660) */
/* WARNING: Removing unreachable block (ram,0x00042650) */
/* WARNING: Removing unreachable block (ram,0x0004264c) */
/* WARNING: Removing unreachable block (ram,0x00042654) */
/* WARNING: Removing unreachable block (ram,0x00042648) */
/* WARNING: Removing unreachable block (ram,0x0004262c) */
/* WARNING: Removing unreachable block (ram,0x0004263c) */
/* WARNING: Removing unreachable block (ram,0x00042634) */
/* WARNING: Removing unreachable block (ram,0x00042620) */
/* WARNING: Removing unreachable block (ram,0x0004261c) */
/* WARNING: Removing unreachable block (ram,0x00042610) */
/* WARNING: Removing unreachable block (ram,0x00042658) */
/* settings_2571_Label_SkinName_Pixel_ambiance_2::qt_static_metacall(QObject*, QMetaObject::Call,
   int, void**) */

void settings_2571_Label_SkinName_Pixel_ambiance_2::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  QColor *pQVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_2 != 1) goto switchD_00041518_default;
  this = (QString *)*param_4;
  switch(param_3) {
  case 0:
    QString::operator=(this,(QString *)(param_1 + 8));
    return;
  case 1:
    QString::operator=(this,(QString *)(param_1 + 0xc));
    return;
  case 2:
    QString::operator=(this,(QString *)(param_1 + 0x10));
    return;
  case 3:
    QString::operator=(this,(QString *)(param_1 + 0x14));
    return;
  case 4:
    QString::operator=(this,(QString *)(param_1 + 0x18));
    return;
  case 5:
    QString::operator=(this,(QString *)(param_1 + 0x1c));
    return;
  case 6:
    QString::operator=(this,(QString *)(param_1 + 0x20));
    return;
  case 7:
    QString::operator=(this,(QString *)(param_1 + 0x24));
    return;
  case 8:
    QString::operator=(this,(QString *)(param_1 + 0x28));
    return;
  case 9:
    QString::operator=(this,(QString *)(param_1 + 0x2c));
    return;
  case 10:
    QString::operator=(this,(QString *)(param_1 + 0x30));
    return;
  case 0xb:
    QString::operator=(this,(QString *)(param_1 + 0x34));
    return;
  case 0xc:
    QString::operator=(this,(QString *)(param_1 + 0x38));
    return;
  case 0xd:
    QString::operator=(this,(QString *)(param_1 + 0x3c));
    return;
  case 0xe:
    QString::operator=(this,(QString *)(param_1 + 0x40));
    return;
  case 0xf:
    QString::operator=(this,(QString *)(param_1 + 0x44));
    return;
  case 0x10:
    QString::operator=(this,(QString *)(param_1 + 0x48));
    return;
  case 0x11:
    QString::operator=(this,(QString *)(param_1 + 0x4c));
    return;
  case 0x12:
    QString::operator=(this,(QString *)(param_1 + 0x50));
    return;
  case 0x13:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
    break;
  case 0x14:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
    break;
  case 0x15:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
    break;
  case 0x16:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
    break;
  case 0x17:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
    break;
  case 0x18:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
    break;
  case 0x19:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
    break;
  case 0x1a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
    break;
  case 0x1b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    break;
  case 0x1c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x66);
    break;
  case 0x1d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x68);
    break;
  case 0x1e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6a);
    break;
  case 0x1f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6c);
    break;
  case 0x20:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6e);
    break;
  case 0x21:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x70);
    break;
  case 0x22:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x72);
    break;
  case 0x23:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x74);
    break;
  case 0x24:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x76);
    break;
  case 0x25:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x78);
    break;
  case 0x26:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7a);
    break;
  case 0x27:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7c);
    break;
  case 0x28:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7e);
    break;
  case 0x29:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x80);
    break;
  case 0x2a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x82);
    break;
  case 0x2b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x84);
    break;
  case 0x2c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x86);
    break;
  case 0x2d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x88);
    break;
  case 0x2e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8a);
    break;
  case 0x2f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8c);
    break;
  case 0x30:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8e);
    break;
  case 0x31:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x90);
    break;
  case 0x32:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x92);
    break;
  case 0x33:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x94);
    break;
  case 0x34:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x96);
    break;
  case 0x35:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x98);
    break;
  case 0x36:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9a);
    break;
  case 0x37:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9c);
    break;
  case 0x38:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9e);
    break;
  case 0x39:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa0);
    break;
  case 0x3a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa2);
    break;
  case 0x3b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa4);
    break;
  case 0x3c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa6);
    break;
  case 0x3d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa8);
    break;
  case 0x3e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xaa);
    break;
  case 0x3f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xac);
    break;
  case 0x40:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xae);
    break;
  case 0x41:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb0);
    break;
  case 0x42:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb2);
    break;
  case 0x43:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb4);
    break;
  case 0x44:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb6);
    break;
  case 0x45:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb8);
    break;
  case 0x46:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xba);
    break;
  case 0x47:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbc);
    break;
  case 0x48:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbe);
    break;
  case 0x49:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc0);
    break;
  case 0x4a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc2);
    break;
  case 0x4b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc4);
    break;
  case 0x4c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc6);
    break;
  case 0x4d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 200);
    break;
  case 0x4e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xca);
    break;
  case 0x4f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xcc);
    break;
  case 0x50:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xce);
    break;
  case 0x51:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd0);
    break;
  case 0x52:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd2);
    break;
  case 0x53:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd4);
    break;
  case 0x54:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd6);
    break;
  case 0x55:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd8);
    break;
  case 0x56:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xda);
    break;
  case 0x57:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xdc);
    break;
  case 0x58:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xde);
    break;
  case 0x59:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe0);
    break;
  case 0x5a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe2);
    break;
  case 0x5b:
    pQVar2 = (QColor *)(param_1 + 0xe4);
    goto LAB_0001bbfc;
  case 0x5c:
    pQVar2 = (QColor *)(param_1 + 0xf4);
    goto LAB_0001bbfc;
  case 0x5d:
    pQVar2 = (QColor *)(param_1 + 0x104);
    goto LAB_0001bbfc;
  case 0x5e:
    pQVar2 = (QColor *)(param_1 + 0x114);
    goto LAB_0001bbfc;
  case 0x5f:
    pQVar2 = (QColor *)(param_1 + 0x124);
    goto LAB_0001bbfc;
  case 0x60:
    pQVar2 = (QColor *)(param_1 + 0x134);
    goto LAB_0001bbfc;
  case 0x61:
    pQVar2 = (QColor *)(param_1 + 0x144);
    goto LAB_0001bbfc;
  case 0x62:
    pQVar2 = (QColor *)(param_1 + 0x154);
    goto LAB_0001bbfc;
  case 99:
    pQVar2 = (QColor *)(param_1 + 0x164);
    goto LAB_0001bbfc;
  case 100:
    pQVar2 = (QColor *)(param_1 + 0x174);
    goto LAB_0001bbfc;
  case 0x65:
    pQVar2 = (QColor *)(param_1 + 0x184);
    goto LAB_0001bbfc;
  case 0x66:
    pQVar2 = (QColor *)(param_1 + 0x194);
    goto LAB_0001bbfc;
  case 0x67:
    pQVar2 = (QColor *)(param_1 + 0x1a4);
    goto LAB_0001bbfc;
  case 0x68:
    pQVar2 = (QColor *)(param_1 + 0x1b4);
    goto LAB_0001bbfc;
  case 0x69:
    pQVar2 = (QColor *)(param_1 + 0x1c4);
    goto LAB_0001bbfc;
  case 0x6a:
    pQVar2 = (QColor *)(param_1 + 0x1d4);
    goto LAB_0001bbfc;
  case 0x6b:
    pQVar2 = (QColor *)(param_1 + 0x1e4);
    goto LAB_0001bbfc;
  case 0x6c:
    pQVar2 = (QColor *)(param_1 + 500);
    goto LAB_0001bbfc;
  case 0x6d:
    pQVar2 = (QColor *)(param_1 + 0x204);
    goto LAB_0001bbfc;
  case 0x6e:
    pQVar2 = (QColor *)(param_1 + 0x214);
    goto LAB_0001bbfc;
  case 0x6f:
    pQVar2 = (QColor *)(param_1 + 0x224);
    goto LAB_0001bbfc;
  case 0x70:
    pQVar2 = (QColor *)(param_1 + 0x234);
    goto LAB_0001bbfc;
  case 0x71:
    pQVar2 = (QColor *)(param_1 + 0x244);
    goto LAB_0001bbfc;
  case 0x72:
    pQVar2 = (QColor *)(param_1 + 0x254);
    goto LAB_0001bbfc;
  case 0x73:
    pQVar2 = (QColor *)(param_1 + 0x264);
    goto LAB_0001bbfc;
  case 0x74:
    pQVar2 = (QColor *)(param_1 + 0x274);
    goto LAB_0001bbfc;
  case 0x75:
    pQVar2 = (QColor *)(param_1 + 0x284);
    goto LAB_0001bbfc;
  case 0x76:
    pQVar2 = (QColor *)(param_1 + 0x294);
    goto LAB_0001bbfc;
  case 0x77:
    pQVar2 = (QColor *)(param_1 + 0x2a4);
    goto LAB_0001bbfc;
  case 0x78:
    pQVar2 = (QColor *)(param_1 + 0x2b4);
    goto LAB_0001bbfc;
  case 0x79:
    pQVar2 = (QColor *)(param_1 + 0x2c4);
    goto LAB_0001bbfc;
  case 0x7a:
    pQVar2 = (QColor *)(param_1 + 0x2d4);
    goto LAB_0001bbfc;
  case 0x7b:
    pQVar2 = (QColor *)(param_1 + 0x2e4);
    goto LAB_0001bbfc;
  case 0x7c:
    pQVar2 = (QColor *)(param_1 + 0x2f4);
    goto LAB_0001bbfc;
  case 0x7d:
    pQVar2 = (QColor *)(param_1 + 0x304);
    goto LAB_0001bbfc;
  case 0x7e:
    pQVar2 = (QColor *)(param_1 + 0x314);
    goto LAB_0001bbfc;
  case 0x7f:
    pQVar2 = (QColor *)(param_1 + 0x324);
    goto LAB_0001bbfc;
  case 0x80:
    pQVar2 = (QColor *)(param_1 + 0x334);
    goto LAB_0001bbfc;
  case 0x81:
    pQVar2 = (QColor *)(param_1 + 0x344);
    goto LAB_0001bbfc;
  case 0x82:
    pQVar2 = (QColor *)(param_1 + 0x354);
    goto LAB_0001bbfc;
  case 0x83:
    pQVar2 = (QColor *)(param_1 + 0x364);
    goto LAB_0001bbfc;
  case 0x84:
    pQVar2 = (QColor *)(param_1 + 0x374);
    goto LAB_0001bbfc;
  case 0x85:
    pQVar2 = (QColor *)(param_1 + 900);
    goto LAB_0001bbfc;
  case 0x86:
    pQVar2 = (QColor *)(param_1 + 0x394);
    goto LAB_0001bbfc;
  case 0x87:
    pQVar2 = (QColor *)(param_1 + 0x3a4);
    goto LAB_0001bbfc;
  case 0x88:
    pQVar2 = (QColor *)(param_1 + 0x3b4);
    goto LAB_0001bbfc;
  case 0x89:
    pQVar2 = (QColor *)(param_1 + 0x3c4);
    goto LAB_0001bbfc;
  case 0x8a:
    pQVar2 = (QColor *)(param_1 + 0x3d4);
    goto LAB_0001bbfc;
  case 0x8b:
    pQVar2 = (QColor *)(param_1 + 0x3e4);
    goto LAB_0001bbfc;
  case 0x8c:
    pQVar2 = (QColor *)(param_1 + 0x3f4);
    goto LAB_0001bbfc;
  case 0x8d:
    pQVar2 = (QColor *)(param_1 + 0x404);
    goto LAB_0001bbfc;
  case 0x8e:
    pQVar2 = (QColor *)(param_1 + 0x414);
    goto LAB_0001bbfc;
  case 0x8f:
    pQVar2 = (QColor *)(param_1 + 0x424);
    goto LAB_0001bbfc;
  case 0x90:
    pQVar2 = (QColor *)(param_1 + 0x434);
    goto LAB_0001bbfc;
  case 0x91:
    pQVar2 = (QColor *)(param_1 + 0x444);
    goto LAB_0001bbfc;
  case 0x92:
    pQVar2 = (QColor *)(param_1 + 0x454);
    goto LAB_0001bbfc;
  case 0x93:
    pQVar2 = (QColor *)(param_1 + 0x464);
    goto LAB_0001bbfc;
  case 0x94:
    pQVar2 = (QColor *)(param_1 + 0x474);
    goto LAB_0001bbfc;
  case 0x95:
    pQVar2 = (QColor *)(param_1 + 0x484);
    goto LAB_0001bbfc;
  case 0x96:
    pQVar2 = (QColor *)(param_1 + 0x494);
    goto LAB_0001bbfc;
  case 0x97:
    pQVar2 = (QColor *)(param_1 + 0x4a4);
    goto LAB_0001bbfc;
  case 0x98:
    pQVar2 = (QColor *)(param_1 + 0x4b4);
    goto LAB_0001bbfc;
  case 0x99:
    pQVar2 = (QColor *)(param_1 + 0x4c4);
    goto LAB_0001bbfc;
  case 0x9a:
    pQVar2 = (QColor *)(param_1 + 0x4d4);
    goto LAB_0001bbfc;
  case 0x9b:
    pQVar2 = (QColor *)(param_1 + 0x4e4);
    goto LAB_0001bbfc;
  case 0x9c:
    pQVar2 = (QColor *)(param_1 + 0x4f4);
    goto LAB_0001bbfc;
  case 0x9d:
    pQVar2 = (QColor *)(param_1 + 0x504);
LAB_0001bbfc:
    QColor::operator=((QColor *)this,pQVar2);
    return;
  }
switchD_00041518_default:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00042760 size=148

/* settings_2571_Label_SkinName_Pixel_ambiance_2::qt_metacast(char const*) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_2::qt_metacast
          (settings_2571_Label_SkinName_Pixel_ambiance_2 *this,char *param_1)

{
  int iVar1;
  settings_2571_Label_SkinName_Pixel_ambiance_2 *psVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (settings_2571_Label_SkinName_Pixel_ambiance_2 *)0x0;
  }
  else {
    psVar2 = (settings_2571_Label_SkinName_Pixel_ambiance_2 *)
             strcmp(param_1,"settings_2571_Label_SkinName_Pixel_ambiance_2");
    if (psVar2 != (settings_2571_Label_SkinName_Pixel_ambiance_2 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000427f0;
    }
  }
  psVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_000427f0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(psVar2);
}



//==== qt_metacall @ 00042800 size=180

/* settings_2571_Label_SkinName_Pixel_ambiance_2::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_2::qt_metacall
          (settings_2571_Label_SkinName_Pixel_ambiance_2 *this,uint param_2,undefined4 param_3,
          undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x9e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x9e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_2 @ 000428bc size=1460

/* settings_2571_Label_SkinName_Pixel_ambiance_2::~settings_2571_Label_SkinName_Pixel_ambiance_2()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_2::~settings_2571_Label_SkinName_Pixel_ambiance_2
          (settings_2571_Label_SkinName_Pixel_ambiance_2 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x50);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e73a8;
  if (iVar4 == 0) {
LAB_00042900:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x50);
      goto LAB_00042900;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x4c);
  if (*(int *)pQVar3 == 0) {
LAB_0004291c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x4c);
      goto LAB_0004291c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x48);
  if (*(int *)pQVar3 == 0) {
LAB_00042938:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x48);
      goto LAB_00042938;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x44);
  if (*(int *)pQVar3 == 0) {
LAB_00042954:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x44);
      goto LAB_00042954;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x40);
  if (*(int *)pQVar3 == 0) {
LAB_00042970:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x40);
      goto LAB_00042970;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x3c);
  if (*(int *)pQVar3 == 0) {
LAB_0004298c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x3c);
      goto LAB_0004298c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x38);
  if (*(int *)pQVar3 == 0) {
LAB_000429a8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x38);
      goto LAB_000429a8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x34);
  if (*(int *)pQVar3 == 0) {
LAB_000429c4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x34);
      goto LAB_000429c4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x30);
  if (*(int *)pQVar3 == 0) {
LAB_000429e0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x30);
      goto LAB_000429e0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x2c);
  if (*(int *)pQVar3 == 0) {
LAB_000429fc:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x2c);
      goto LAB_000429fc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x28);
  if (*(int *)pQVar3 == 0) {
LAB_00042a18:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x28);
      goto LAB_00042a18;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x24);
  if (*(int *)pQVar3 == 0) {
LAB_00042a34:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x24);
      goto LAB_00042a34;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x20);
  if (*(int *)pQVar3 == 0) {
LAB_00042a50:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x20);
      goto LAB_00042a50;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x1c);
  if (*(int *)pQVar3 == 0) {
LAB_00042a6c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x1c);
      goto LAB_00042a6c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x18);
  if (*(int *)pQVar3 == 0) {
LAB_00042a88:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x18);
      goto LAB_00042a88;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x14);
  if (*(int *)pQVar3 == 0) {
LAB_00042aa4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_00042aa4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar3 == 0) {
LAB_00042ac0:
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
      goto LAB_00042ac0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_00042adc:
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
      goto LAB_00042adc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_00042b04;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00042b04;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00042b04:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_2 @ 00042f60 size=80

/* settings_2571_Label_SkinName_Pixel_ambiance_2::~settings_2571_Label_SkinName_Pixel_ambiance_2()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_2::~settings_2571_Label_SkinName_Pixel_ambiance_2
          (settings_2571_Label_SkinName_Pixel_ambiance_2 *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~settings_2571_Label_SkinName_Pixel_ambiance_2(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00042fb8 size=112

/* WARNING: Removing unreachable block (ram,0x00043024) */
/* settings_2571_Label_SkinName_Pixel_ambiance_3::metaObject() const */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_3::metaObject
          (settings_2571_Label_SkinName_Pixel_ambiance_3 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00043034 size=4748

/* WARNING: Removing unreachable block (ram,0x00044180) */
/* WARNING: Removing unreachable block (ram,0x0004417c) */
/* WARNING: Removing unreachable block (ram,0x00044198) */
/* WARNING: Removing unreachable block (ram,0x000441a0) */
/* WARNING: Removing unreachable block (ram,0x00044190) */
/* WARNING: Removing unreachable block (ram,0x0004418c) */
/* WARNING: Removing unreachable block (ram,0x000441ac) */
/* WARNING: Removing unreachable block (ram,0x00044170) */
/* WARNING: Removing unreachable block (ram,0x000441a8) */
/* WARNING: Removing unreachable block (ram,0x00044174) */
/* WARNING: Removing unreachable block (ram,0x00044248) */
/* WARNING: Removing unreachable block (ram,0x00044250) */
/* WARNING: Removing unreachable block (ram,0x00044258) */
/* WARNING: Removing unreachable block (ram,0x00044260) */
/* WARNING: Removing unreachable block (ram,0x00044268) */
/* WARNING: Removing unreachable block (ram,0x00044270) */
/* WARNING: Removing unreachable block (ram,0x00044278) */
/* WARNING: Removing unreachable block (ram,0x00044280) */
/* WARNING: Removing unreachable block (ram,0x00044288) */
/* WARNING: Removing unreachable block (ram,0x00044290) */
/* WARNING: Removing unreachable block (ram,0x00044298) */
/* WARNING: Removing unreachable block (ram,0x000442a0) */
/* WARNING: Removing unreachable block (ram,0x000442a8) */
/* WARNING: Removing unreachable block (ram,0x000442b0) */
/* WARNING: Removing unreachable block (ram,0x000442b8) */
/* WARNING: Removing unreachable block (ram,0x000442c0) */
/* WARNING: Removing unreachable block (ram,0x00044208) */
/* WARNING: Removing unreachable block (ram,0x00044210) */
/* WARNING: Removing unreachable block (ram,0x00044218) */
/* WARNING: Removing unreachable block (ram,0x00044220) */
/* WARNING: Removing unreachable block (ram,0x00044228) */
/* WARNING: Removing unreachable block (ram,0x00044230) */
/* WARNING: Removing unreachable block (ram,0x00044238) */
/* WARNING: Removing unreachable block (ram,0x00044240) */
/* WARNING: Removing unreachable block (ram,0x000441e8) */
/* WARNING: Removing unreachable block (ram,0x000441f0) */
/* WARNING: Removing unreachable block (ram,0x000441f8) */
/* WARNING: Removing unreachable block (ram,0x00044200) */
/* WARNING: Removing unreachable block (ram,0x000441d8) */
/* WARNING: Removing unreachable block (ram,0x000441e0) */
/* WARNING: Removing unreachable block (ram,0x000441d0) */
/* WARNING: Removing unreachable block (ram,0x000441cc) */
/* WARNING: Removing unreachable block (ram,0x000441c4) */
/* WARNING: Removing unreachable block (ram,0x000441d4) */
/* WARNING: Removing unreachable block (ram,0x000441e4) */
/* WARNING: Removing unreachable block (ram,0x000441dc) */
/* WARNING: Removing unreachable block (ram,0x00044204) */
/* WARNING: Removing unreachable block (ram,0x000441fc) */
/* WARNING: Removing unreachable block (ram,0x000441f4) */
/* WARNING: Removing unreachable block (ram,0x000441ec) */
/* WARNING: Removing unreachable block (ram,0x00044244) */
/* WARNING: Removing unreachable block (ram,0x0004423c) */
/* WARNING: Removing unreachable block (ram,0x00044234) */
/* WARNING: Removing unreachable block (ram,0x0004422c) */
/* WARNING: Removing unreachable block (ram,0x00044224) */
/* WARNING: Removing unreachable block (ram,0x0004421c) */
/* WARNING: Removing unreachable block (ram,0x00044214) */
/* WARNING: Removing unreachable block (ram,0x0004420c) */
/* WARNING: Removing unreachable block (ram,0x000442c4) */
/* WARNING: Removing unreachable block (ram,0x000442bc) */
/* WARNING: Removing unreachable block (ram,0x000442b4) */
/* WARNING: Removing unreachable block (ram,0x000442ac) */
/* WARNING: Removing unreachable block (ram,0x000442a4) */
/* WARNING: Removing unreachable block (ram,0x0004429c) */
/* WARNING: Removing unreachable block (ram,0x00044294) */
/* WARNING: Removing unreachable block (ram,0x0004428c) */
/* WARNING: Removing unreachable block (ram,0x00044284) */
/* WARNING: Removing unreachable block (ram,0x0004427c) */
/* WARNING: Removing unreachable block (ram,0x00044274) */
/* WARNING: Removing unreachable block (ram,0x0004426c) */
/* WARNING: Removing unreachable block (ram,0x00044264) */
/* WARNING: Removing unreachable block (ram,0x0004425c) */
/* WARNING: Removing unreachable block (ram,0x00044254) */
/* WARNING: Removing unreachable block (ram,0x0004424c) */
/* WARNING: Removing unreachable block (ram,0x000441c8) */
/* WARNING: Removing unreachable block (ram,0x000441b8) */
/* WARNING: Removing unreachable block (ram,0x000441b4) */
/* WARNING: Removing unreachable block (ram,0x000441bc) */
/* WARNING: Removing unreachable block (ram,0x000441b0) */
/* WARNING: Removing unreachable block (ram,0x00044194) */
/* WARNING: Removing unreachable block (ram,0x000441a4) */
/* WARNING: Removing unreachable block (ram,0x0004419c) */
/* WARNING: Removing unreachable block (ram,0x00044188) */
/* WARNING: Removing unreachable block (ram,0x00044184) */
/* WARNING: Removing unreachable block (ram,0x00044178) */
/* WARNING: Removing unreachable block (ram,0x000441c0) */
/* settings_2571_Label_SkinName_Pixel_ambiance_3::qt_static_metacall(QObject*, QMetaObject::Call,
   int, void**) */

void settings_2571_Label_SkinName_Pixel_ambiance_3::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  QColor *pQVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_2 != 1) goto switchD_00043080_default;
  this = (QString *)*param_4;
  switch(param_3) {
  case 0:
    QString::operator=(this,(QString *)(param_1 + 8));
    return;
  case 1:
    QString::operator=(this,(QString *)(param_1 + 0xc));
    return;
  case 2:
    QString::operator=(this,(QString *)(param_1 + 0x10));
    return;
  case 3:
    QString::operator=(this,(QString *)(param_1 + 0x14));
    return;
  case 4:
    QString::operator=(this,(QString *)(param_1 + 0x18));
    return;
  case 5:
    QString::operator=(this,(QString *)(param_1 + 0x1c));
    return;
  case 6:
    QString::operator=(this,(QString *)(param_1 + 0x20));
    return;
  case 7:
    QString::operator=(this,(QString *)(param_1 + 0x24));
    return;
  case 8:
    QString::operator=(this,(QString *)(param_1 + 0x28));
    return;
  case 9:
    QString::operator=(this,(QString *)(param_1 + 0x2c));
    return;
  case 10:
    QString::operator=(this,(QString *)(param_1 + 0x30));
    return;
  case 0xb:
    QString::operator=(this,(QString *)(param_1 + 0x34));
    return;
  case 0xc:
    QString::operator=(this,(QString *)(param_1 + 0x38));
    return;
  case 0xd:
    QString::operator=(this,(QString *)(param_1 + 0x3c));
    return;
  case 0xe:
    QString::operator=(this,(QString *)(param_1 + 0x40));
    return;
  case 0xf:
    QString::operator=(this,(QString *)(param_1 + 0x44));
    return;
  case 0x10:
    QString::operator=(this,(QString *)(param_1 + 0x48));
    return;
  case 0x11:
    QString::operator=(this,(QString *)(param_1 + 0x4c));
    return;
  case 0x12:
    QString::operator=(this,(QString *)(param_1 + 0x50));
    return;
  case 0x13:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
    break;
  case 0x14:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
    break;
  case 0x15:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
    break;
  case 0x16:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
    break;
  case 0x17:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
    break;
  case 0x18:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
    break;
  case 0x19:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
    break;
  case 0x1a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
    break;
  case 0x1b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    break;
  case 0x1c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x66);
    break;
  case 0x1d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x68);
    break;
  case 0x1e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6a);
    break;
  case 0x1f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6c);
    break;
  case 0x20:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6e);
    break;
  case 0x21:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x70);
    break;
  case 0x22:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x72);
    break;
  case 0x23:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x74);
    break;
  case 0x24:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x76);
    break;
  case 0x25:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x78);
    break;
  case 0x26:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7a);
    break;
  case 0x27:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7c);
    break;
  case 0x28:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7e);
    break;
  case 0x29:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x80);
    break;
  case 0x2a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x82);
    break;
  case 0x2b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x84);
    break;
  case 0x2c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x86);
    break;
  case 0x2d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x88);
    break;
  case 0x2e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8a);
    break;
  case 0x2f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8c);
    break;
  case 0x30:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8e);
    break;
  case 0x31:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x90);
    break;
  case 0x32:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x92);
    break;
  case 0x33:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x94);
    break;
  case 0x34:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x96);
    break;
  case 0x35:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x98);
    break;
  case 0x36:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9a);
    break;
  case 0x37:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9c);
    break;
  case 0x38:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9e);
    break;
  case 0x39:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa0);
    break;
  case 0x3a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa2);
    break;
  case 0x3b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa4);
    break;
  case 0x3c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa6);
    break;
  case 0x3d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa8);
    break;
  case 0x3e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xaa);
    break;
  case 0x3f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xac);
    break;
  case 0x40:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xae);
    break;
  case 0x41:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb0);
    break;
  case 0x42:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb2);
    break;
  case 0x43:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb4);
    break;
  case 0x44:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb6);
    break;
  case 0x45:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb8);
    break;
  case 0x46:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xba);
    break;
  case 0x47:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbc);
    break;
  case 0x48:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbe);
    break;
  case 0x49:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc0);
    break;
  case 0x4a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc2);
    break;
  case 0x4b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc4);
    break;
  case 0x4c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc6);
    break;
  case 0x4d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 200);
    break;
  case 0x4e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xca);
    break;
  case 0x4f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xcc);
    break;
  case 0x50:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xce);
    break;
  case 0x51:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd0);
    break;
  case 0x52:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd2);
    break;
  case 0x53:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd4);
    break;
  case 0x54:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd6);
    break;
  case 0x55:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd8);
    break;
  case 0x56:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xda);
    break;
  case 0x57:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xdc);
    break;
  case 0x58:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xde);
    break;
  case 0x59:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe0);
    break;
  case 0x5a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe2);
    break;
  case 0x5b:
    pQVar2 = (QColor *)(param_1 + 0xe4);
    goto LAB_0001bbfc;
  case 0x5c:
    pQVar2 = (QColor *)(param_1 + 0xf4);
    goto LAB_0001bbfc;
  case 0x5d:
    pQVar2 = (QColor *)(param_1 + 0x104);
    goto LAB_0001bbfc;
  case 0x5e:
    pQVar2 = (QColor *)(param_1 + 0x114);
    goto LAB_0001bbfc;
  case 0x5f:
    pQVar2 = (QColor *)(param_1 + 0x124);
    goto LAB_0001bbfc;
  case 0x60:
    pQVar2 = (QColor *)(param_1 + 0x134);
    goto LAB_0001bbfc;
  case 0x61:
    pQVar2 = (QColor *)(param_1 + 0x144);
    goto LAB_0001bbfc;
  case 0x62:
    pQVar2 = (QColor *)(param_1 + 0x154);
    goto LAB_0001bbfc;
  case 99:
    pQVar2 = (QColor *)(param_1 + 0x164);
    goto LAB_0001bbfc;
  case 100:
    pQVar2 = (QColor *)(param_1 + 0x174);
    goto LAB_0001bbfc;
  case 0x65:
    pQVar2 = (QColor *)(param_1 + 0x184);
    goto LAB_0001bbfc;
  case 0x66:
    pQVar2 = (QColor *)(param_1 + 0x194);
    goto LAB_0001bbfc;
  case 0x67:
    pQVar2 = (QColor *)(param_1 + 0x1a4);
    goto LAB_0001bbfc;
  case 0x68:
    pQVar2 = (QColor *)(param_1 + 0x1b4);
    goto LAB_0001bbfc;
  case 0x69:
    pQVar2 = (QColor *)(param_1 + 0x1c4);
    goto LAB_0001bbfc;
  case 0x6a:
    pQVar2 = (QColor *)(param_1 + 0x1d4);
    goto LAB_0001bbfc;
  case 0x6b:
    pQVar2 = (QColor *)(param_1 + 0x1e4);
    goto LAB_0001bbfc;
  case 0x6c:
    pQVar2 = (QColor *)(param_1 + 500);
    goto LAB_0001bbfc;
  case 0x6d:
    pQVar2 = (QColor *)(param_1 + 0x204);
    goto LAB_0001bbfc;
  case 0x6e:
    pQVar2 = (QColor *)(param_1 + 0x214);
    goto LAB_0001bbfc;
  case 0x6f:
    pQVar2 = (QColor *)(param_1 + 0x224);
    goto LAB_0001bbfc;
  case 0x70:
    pQVar2 = (QColor *)(param_1 + 0x234);
    goto LAB_0001bbfc;
  case 0x71:
    pQVar2 = (QColor *)(param_1 + 0x244);
    goto LAB_0001bbfc;
  case 0x72:
    pQVar2 = (QColor *)(param_1 + 0x254);
    goto LAB_0001bbfc;
  case 0x73:
    pQVar2 = (QColor *)(param_1 + 0x264);
    goto LAB_0001bbfc;
  case 0x74:
    pQVar2 = (QColor *)(param_1 + 0x274);
    goto LAB_0001bbfc;
  case 0x75:
    pQVar2 = (QColor *)(param_1 + 0x284);
    goto LAB_0001bbfc;
  case 0x76:
    pQVar2 = (QColor *)(param_1 + 0x294);
    goto LAB_0001bbfc;
  case 0x77:
    pQVar2 = (QColor *)(param_1 + 0x2a4);
    goto LAB_0001bbfc;
  case 0x78:
    pQVar2 = (QColor *)(param_1 + 0x2b4);
    goto LAB_0001bbfc;
  case 0x79:
    pQVar2 = (QColor *)(param_1 + 0x2c4);
    goto LAB_0001bbfc;
  case 0x7a:
    pQVar2 = (QColor *)(param_1 + 0x2d4);
    goto LAB_0001bbfc;
  case 0x7b:
    pQVar2 = (QColor *)(param_1 + 0x2e4);
    goto LAB_0001bbfc;
  case 0x7c:
    pQVar2 = (QColor *)(param_1 + 0x2f4);
    goto LAB_0001bbfc;
  case 0x7d:
    pQVar2 = (QColor *)(param_1 + 0x304);
    goto LAB_0001bbfc;
  case 0x7e:
    pQVar2 = (QColor *)(param_1 + 0x314);
    goto LAB_0001bbfc;
  case 0x7f:
    pQVar2 = (QColor *)(param_1 + 0x324);
    goto LAB_0001bbfc;
  case 0x80:
    pQVar2 = (QColor *)(param_1 + 0x334);
    goto LAB_0001bbfc;
  case 0x81:
    pQVar2 = (QColor *)(param_1 + 0x344);
    goto LAB_0001bbfc;
  case 0x82:
    pQVar2 = (QColor *)(param_1 + 0x354);
    goto LAB_0001bbfc;
  case 0x83:
    pQVar2 = (QColor *)(param_1 + 0x364);
    goto LAB_0001bbfc;
  case 0x84:
    pQVar2 = (QColor *)(param_1 + 0x374);
    goto LAB_0001bbfc;
  case 0x85:
    pQVar2 = (QColor *)(param_1 + 900);
    goto LAB_0001bbfc;
  case 0x86:
    pQVar2 = (QColor *)(param_1 + 0x394);
    goto LAB_0001bbfc;
  case 0x87:
    pQVar2 = (QColor *)(param_1 + 0x3a4);
    goto LAB_0001bbfc;
  case 0x88:
    pQVar2 = (QColor *)(param_1 + 0x3b4);
    goto LAB_0001bbfc;
  case 0x89:
    pQVar2 = (QColor *)(param_1 + 0x3c4);
    goto LAB_0001bbfc;
  case 0x8a:
    pQVar2 = (QColor *)(param_1 + 0x3d4);
    goto LAB_0001bbfc;
  case 0x8b:
    pQVar2 = (QColor *)(param_1 + 0x3e4);
    goto LAB_0001bbfc;
  case 0x8c:
    pQVar2 = (QColor *)(param_1 + 0x3f4);
    goto LAB_0001bbfc;
  case 0x8d:
    pQVar2 = (QColor *)(param_1 + 0x404);
    goto LAB_0001bbfc;
  case 0x8e:
    pQVar2 = (QColor *)(param_1 + 0x414);
    goto LAB_0001bbfc;
  case 0x8f:
    pQVar2 = (QColor *)(param_1 + 0x424);
    goto LAB_0001bbfc;
  case 0x90:
    pQVar2 = (QColor *)(param_1 + 0x434);
    goto LAB_0001bbfc;
  case 0x91:
    pQVar2 = (QColor *)(param_1 + 0x444);
    goto LAB_0001bbfc;
  case 0x92:
    pQVar2 = (QColor *)(param_1 + 0x454);
    goto LAB_0001bbfc;
  case 0x93:
    pQVar2 = (QColor *)(param_1 + 0x464);
    goto LAB_0001bbfc;
  case 0x94:
    pQVar2 = (QColor *)(param_1 + 0x474);
    goto LAB_0001bbfc;
  case 0x95:
    pQVar2 = (QColor *)(param_1 + 0x484);
    goto LAB_0001bbfc;
  case 0x96:
    pQVar2 = (QColor *)(param_1 + 0x494);
    goto LAB_0001bbfc;
  case 0x97:
    pQVar2 = (QColor *)(param_1 + 0x4a4);
    goto LAB_0001bbfc;
  case 0x98:
    pQVar2 = (QColor *)(param_1 + 0x4b4);
    goto LAB_0001bbfc;
  case 0x99:
    pQVar2 = (QColor *)(param_1 + 0x4c4);
    goto LAB_0001bbfc;
  case 0x9a:
    pQVar2 = (QColor *)(param_1 + 0x4d4);
    goto LAB_0001bbfc;
  case 0x9b:
    pQVar2 = (QColor *)(param_1 + 0x4e4);
    goto LAB_0001bbfc;
  case 0x9c:
    pQVar2 = (QColor *)(param_1 + 0x4f4);
    goto LAB_0001bbfc;
  case 0x9d:
    pQVar2 = (QColor *)(param_1 + 0x504);
LAB_0001bbfc:
    QColor::operator=((QColor *)this,pQVar2);
    return;
  }
switchD_00043080_default:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 000442c8 size=148

/* settings_2571_Label_SkinName_Pixel_ambiance_3::qt_metacast(char const*) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_3::qt_metacast
          (settings_2571_Label_SkinName_Pixel_ambiance_3 *this,char *param_1)

{
  int iVar1;
  settings_2571_Label_SkinName_Pixel_ambiance_3 *psVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (settings_2571_Label_SkinName_Pixel_ambiance_3 *)0x0;
  }
  else {
    psVar2 = (settings_2571_Label_SkinName_Pixel_ambiance_3 *)
             strcmp(param_1,"settings_2571_Label_SkinName_Pixel_ambiance_3");
    if (psVar2 != (settings_2571_Label_SkinName_Pixel_ambiance_3 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00044358;
    }
  }
  psVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00044358:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(psVar2);
}



//==== qt_metacall @ 00044368 size=180

/* settings_2571_Label_SkinName_Pixel_ambiance_3::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_3::qt_metacall
          (settings_2571_Label_SkinName_Pixel_ambiance_3 *this,uint param_2,undefined4 param_3,
          undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x9e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x9e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_3 @ 00044424 size=1460

/* settings_2571_Label_SkinName_Pixel_ambiance_3::~settings_2571_Label_SkinName_Pixel_ambiance_3()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_3::~settings_2571_Label_SkinName_Pixel_ambiance_3
          (settings_2571_Label_SkinName_Pixel_ambiance_3 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x50);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7408;
  if (iVar4 == 0) {
LAB_00044468:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x50);
      goto LAB_00044468;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x4c);
  if (*(int *)pQVar3 == 0) {
LAB_00044484:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x4c);
      goto LAB_00044484;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x48);
  if (*(int *)pQVar3 == 0) {
LAB_000444a0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x48);
      goto LAB_000444a0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x44);
  if (*(int *)pQVar3 == 0) {
LAB_000444bc:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x44);
      goto LAB_000444bc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x40);
  if (*(int *)pQVar3 == 0) {
LAB_000444d8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x40);
      goto LAB_000444d8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x3c);
  if (*(int *)pQVar3 == 0) {
LAB_000444f4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x3c);
      goto LAB_000444f4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x38);
  if (*(int *)pQVar3 == 0) {
LAB_00044510:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x38);
      goto LAB_00044510;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x34);
  if (*(int *)pQVar3 == 0) {
LAB_0004452c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x34);
      goto LAB_0004452c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x30);
  if (*(int *)pQVar3 == 0) {
LAB_00044548:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x30);
      goto LAB_00044548;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x2c);
  if (*(int *)pQVar3 == 0) {
LAB_00044564:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x2c);
      goto LAB_00044564;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x28);
  if (*(int *)pQVar3 == 0) {
LAB_00044580:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x28);
      goto LAB_00044580;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x24);
  if (*(int *)pQVar3 == 0) {
LAB_0004459c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x24);
      goto LAB_0004459c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x20);
  if (*(int *)pQVar3 == 0) {
LAB_000445b8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x20);
      goto LAB_000445b8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x1c);
  if (*(int *)pQVar3 == 0) {
LAB_000445d4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x1c);
      goto LAB_000445d4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x18);
  if (*(int *)pQVar3 == 0) {
LAB_000445f0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x18);
      goto LAB_000445f0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x14);
  if (*(int *)pQVar3 == 0) {
LAB_0004460c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_0004460c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar3 == 0) {
LAB_00044628:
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
      goto LAB_00044628;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_00044644:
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
      goto LAB_00044644;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_0004466c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0004466c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0004466c:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_3 @ 00044ac8 size=80

/* settings_2571_Label_SkinName_Pixel_ambiance_3::~settings_2571_Label_SkinName_Pixel_ambiance_3()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_3::~settings_2571_Label_SkinName_Pixel_ambiance_3
          (settings_2571_Label_SkinName_Pixel_ambiance_3 *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~settings_2571_Label_SkinName_Pixel_ambiance_3(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00044b20 size=112

/* WARNING: Removing unreachable block (ram,0x00044b8c) */
/* settings_2571_Label_SkinName_Pixel_ambiance_4::metaObject() const */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_4::metaObject
          (settings_2571_Label_SkinName_Pixel_ambiance_4 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00044b9c size=4748

/* WARNING: Removing unreachable block (ram,0x00045ce8) */
/* WARNING: Removing unreachable block (ram,0x00045ce4) */
/* WARNING: Removing unreachable block (ram,0x00045d00) */
/* WARNING: Removing unreachable block (ram,0x00045d08) */
/* WARNING: Removing unreachable block (ram,0x00045cf8) */
/* WARNING: Removing unreachable block (ram,0x00045cf4) */
/* WARNING: Removing unreachable block (ram,0x00045d14) */
/* WARNING: Removing unreachable block (ram,0x00045cd8) */
/* WARNING: Removing unreachable block (ram,0x00045d10) */
/* WARNING: Removing unreachable block (ram,0x00045cdc) */
/* WARNING: Removing unreachable block (ram,0x00045db0) */
/* WARNING: Removing unreachable block (ram,0x00045db8) */
/* WARNING: Removing unreachable block (ram,0x00045dc0) */
/* WARNING: Removing unreachable block (ram,0x00045dc8) */
/* WARNING: Removing unreachable block (ram,0x00045dd0) */
/* WARNING: Removing unreachable block (ram,0x00045dd8) */
/* WARNING: Removing unreachable block (ram,0x00045de0) */
/* WARNING: Removing unreachable block (ram,0x00045de8) */
/* WARNING: Removing unreachable block (ram,0x00045df0) */
/* WARNING: Removing unreachable block (ram,0x00045df8) */
/* WARNING: Removing unreachable block (ram,0x00045e00) */
/* WARNING: Removing unreachable block (ram,0x00045e08) */
/* WARNING: Removing unreachable block (ram,0x00045e10) */
/* WARNING: Removing unreachable block (ram,0x00045e18) */
/* WARNING: Removing unreachable block (ram,0x00045e20) */
/* WARNING: Removing unreachable block (ram,0x00045e28) */
/* WARNING: Removing unreachable block (ram,0x00045d70) */
/* WARNING: Removing unreachable block (ram,0x00045d78) */
/* WARNING: Removing unreachable block (ram,0x00045d80) */
/* WARNING: Removing unreachable block (ram,0x00045d88) */
/* WARNING: Removing unreachable block (ram,0x00045d90) */
/* WARNING: Removing unreachable block (ram,0x00045d98) */
/* WARNING: Removing unreachable block (ram,0x00045da0) */
/* WARNING: Removing unreachable block (ram,0x00045da8) */
/* WARNING: Removing unreachable block (ram,0x00045d50) */
/* WARNING: Removing unreachable block (ram,0x00045d58) */
/* WARNING: Removing unreachable block (ram,0x00045d60) */
/* WARNING: Removing unreachable block (ram,0x00045d68) */
/* WARNING: Removing unreachable block (ram,0x00045d40) */
/* WARNING: Removing unreachable block (ram,0x00045d48) */
/* WARNING: Removing unreachable block (ram,0x00045d38) */
/* WARNING: Removing unreachable block (ram,0x00045d34) */
/* WARNING: Removing unreachable block (ram,0x00045d2c) */
/* WARNING: Removing unreachable block (ram,0x00045d3c) */
/* WARNING: Removing unreachable block (ram,0x00045d4c) */
/* WARNING: Removing unreachable block (ram,0x00045d44) */
/* WARNING: Removing unreachable block (ram,0x00045d6c) */
/* WARNING: Removing unreachable block (ram,0x00045d64) */
/* WARNING: Removing unreachable block (ram,0x00045d5c) */
/* WARNING: Removing unreachable block (ram,0x00045d54) */
/* WARNING: Removing unreachable block (ram,0x00045dac) */
/* WARNING: Removing unreachable block (ram,0x00045da4) */
/* WARNING: Removing unreachable block (ram,0x00045d9c) */
/* WARNING: Removing unreachable block (ram,0x00045d94) */
/* WARNING: Removing unreachable block (ram,0x00045d8c) */
/* WARNING: Removing unreachable block (ram,0x00045d84) */
/* WARNING: Removing unreachable block (ram,0x00045d7c) */
/* WARNING: Removing unreachable block (ram,0x00045d74) */
/* WARNING: Removing unreachable block (ram,0x00045e2c) */
/* WARNING: Removing unreachable block (ram,0x00045e24) */
/* WARNING: Removing unreachable block (ram,0x00045e1c) */
/* WARNING: Removing unreachable block (ram,0x00045e14) */
/* WARNING: Removing unreachable block (ram,0x00045e0c) */
/* WARNING: Removing unreachable block (ram,0x00045e04) */
/* WARNING: Removing unreachable block (ram,0x00045dfc) */
/* WARNING: Removing unreachable block (ram,0x00045df4) */
/* WARNING: Removing unreachable block (ram,0x00045dec) */
/* WARNING: Removing unreachable block (ram,0x00045de4) */
/* WARNING: Removing unreachable block (ram,0x00045ddc) */
/* WARNING: Removing unreachable block (ram,0x00045dd4) */
/* WARNING: Removing unreachable block (ram,0x00045dcc) */
/* WARNING: Removing unreachable block (ram,0x00045dc4) */
/* WARNING: Removing unreachable block (ram,0x00045dbc) */
/* WARNING: Removing unreachable block (ram,0x00045db4) */
/* WARNING: Removing unreachable block (ram,0x00045d30) */
/* WARNING: Removing unreachable block (ram,0x00045d20) */
/* WARNING: Removing unreachable block (ram,0x00045d1c) */
/* WARNING: Removing unreachable block (ram,0x00045d24) */
/* WARNING: Removing unreachable block (ram,0x00045d18) */
/* WARNING: Removing unreachable block (ram,0x00045cfc) */
/* WARNING: Removing unreachable block (ram,0x00045d0c) */
/* WARNING: Removing unreachable block (ram,0x00045d04) */
/* WARNING: Removing unreachable block (ram,0x00045cf0) */
/* WARNING: Removing unreachable block (ram,0x00045cec) */
/* WARNING: Removing unreachable block (ram,0x00045ce0) */
/* WARNING: Removing unreachable block (ram,0x00045d28) */
/* settings_2571_Label_SkinName_Pixel_ambiance_4::qt_static_metacall(QObject*, QMetaObject::Call,
   int, void**) */

void settings_2571_Label_SkinName_Pixel_ambiance_4::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  QColor *pQVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_2 != 1) goto switchD_00044be8_default;
  this = (QString *)*param_4;
  switch(param_3) {
  case 0:
    QString::operator=(this,(QString *)(param_1 + 8));
    return;
  case 1:
    QString::operator=(this,(QString *)(param_1 + 0xc));
    return;
  case 2:
    QString::operator=(this,(QString *)(param_1 + 0x10));
    return;
  case 3:
    QString::operator=(this,(QString *)(param_1 + 0x14));
    return;
  case 4:
    QString::operator=(this,(QString *)(param_1 + 0x18));
    return;
  case 5:
    QString::operator=(this,(QString *)(param_1 + 0x1c));
    return;
  case 6:
    QString::operator=(this,(QString *)(param_1 + 0x20));
    return;
  case 7:
    QString::operator=(this,(QString *)(param_1 + 0x24));
    return;
  case 8:
    QString::operator=(this,(QString *)(param_1 + 0x28));
    return;
  case 9:
    QString::operator=(this,(QString *)(param_1 + 0x2c));
    return;
  case 10:
    QString::operator=(this,(QString *)(param_1 + 0x30));
    return;
  case 0xb:
    QString::operator=(this,(QString *)(param_1 + 0x34));
    return;
  case 0xc:
    QString::operator=(this,(QString *)(param_1 + 0x38));
    return;
  case 0xd:
    QString::operator=(this,(QString *)(param_1 + 0x3c));
    return;
  case 0xe:
    QString::operator=(this,(QString *)(param_1 + 0x40));
    return;
  case 0xf:
    QString::operator=(this,(QString *)(param_1 + 0x44));
    return;
  case 0x10:
    QString::operator=(this,(QString *)(param_1 + 0x48));
    return;
  case 0x11:
    QString::operator=(this,(QString *)(param_1 + 0x4c));
    return;
  case 0x12:
    QString::operator=(this,(QString *)(param_1 + 0x50));
    return;
  case 0x13:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
    break;
  case 0x14:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
    break;
  case 0x15:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
    break;
  case 0x16:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
    break;
  case 0x17:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
    break;
  case 0x18:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
    break;
  case 0x19:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
    break;
  case 0x1a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
    break;
  case 0x1b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    break;
  case 0x1c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x66);
    break;
  case 0x1d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x68);
    break;
  case 0x1e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6a);
    break;
  case 0x1f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6c);
    break;
  case 0x20:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6e);
    break;
  case 0x21:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x70);
    break;
  case 0x22:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x72);
    break;
  case 0x23:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x74);
    break;
  case 0x24:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x76);
    break;
  case 0x25:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x78);
    break;
  case 0x26:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7a);
    break;
  case 0x27:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7c);
    break;
  case 0x28:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7e);
    break;
  case 0x29:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x80);
    break;
  case 0x2a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x82);
    break;
  case 0x2b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x84);
    break;
  case 0x2c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x86);
    break;
  case 0x2d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x88);
    break;
  case 0x2e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8a);
    break;
  case 0x2f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8c);
    break;
  case 0x30:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8e);
    break;
  case 0x31:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x90);
    break;
  case 0x32:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x92);
    break;
  case 0x33:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x94);
    break;
  case 0x34:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x96);
    break;
  case 0x35:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x98);
    break;
  case 0x36:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9a);
    break;
  case 0x37:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9c);
    break;
  case 0x38:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9e);
    break;
  case 0x39:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa0);
    break;
  case 0x3a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa2);
    break;
  case 0x3b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa4);
    break;
  case 0x3c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa6);
    break;
  case 0x3d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa8);
    break;
  case 0x3e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xaa);
    break;
  case 0x3f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xac);
    break;
  case 0x40:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xae);
    break;
  case 0x41:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb0);
    break;
  case 0x42:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb2);
    break;
  case 0x43:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb4);
    break;
  case 0x44:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb6);
    break;
  case 0x45:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb8);
    break;
  case 0x46:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xba);
    break;
  case 0x47:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbc);
    break;
  case 0x48:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbe);
    break;
  case 0x49:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc0);
    break;
  case 0x4a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc2);
    break;
  case 0x4b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc4);
    break;
  case 0x4c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc6);
    break;
  case 0x4d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 200);
    break;
  case 0x4e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xca);
    break;
  case 0x4f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xcc);
    break;
  case 0x50:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xce);
    break;
  case 0x51:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd0);
    break;
  case 0x52:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd2);
    break;
  case 0x53:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd4);
    break;
  case 0x54:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd6);
    break;
  case 0x55:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd8);
    break;
  case 0x56:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xda);
    break;
  case 0x57:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xdc);
    break;
  case 0x58:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xde);
    break;
  case 0x59:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe0);
    break;
  case 0x5a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe2);
    break;
  case 0x5b:
    pQVar2 = (QColor *)(param_1 + 0xe4);
    goto LAB_0001bbfc;
  case 0x5c:
    pQVar2 = (QColor *)(param_1 + 0xf4);
    goto LAB_0001bbfc;
  case 0x5d:
    pQVar2 = (QColor *)(param_1 + 0x104);
    goto LAB_0001bbfc;
  case 0x5e:
    pQVar2 = (QColor *)(param_1 + 0x114);
    goto LAB_0001bbfc;
  case 0x5f:
    pQVar2 = (QColor *)(param_1 + 0x124);
    goto LAB_0001bbfc;
  case 0x60:
    pQVar2 = (QColor *)(param_1 + 0x134);
    goto LAB_0001bbfc;
  case 0x61:
    pQVar2 = (QColor *)(param_1 + 0x144);
    goto LAB_0001bbfc;
  case 0x62:
    pQVar2 = (QColor *)(param_1 + 0x154);
    goto LAB_0001bbfc;
  case 99:
    pQVar2 = (QColor *)(param_1 + 0x164);
    goto LAB_0001bbfc;
  case 100:
    pQVar2 = (QColor *)(param_1 + 0x174);
    goto LAB_0001bbfc;
  case 0x65:
    pQVar2 = (QColor *)(param_1 + 0x184);
    goto LAB_0001bbfc;
  case 0x66:
    pQVar2 = (QColor *)(param_1 + 0x194);
    goto LAB_0001bbfc;
  case 0x67:
    pQVar2 = (QColor *)(param_1 + 0x1a4);
    goto LAB_0001bbfc;
  case 0x68:
    pQVar2 = (QColor *)(param_1 + 0x1b4);
    goto LAB_0001bbfc;
  case 0x69:
    pQVar2 = (QColor *)(param_1 + 0x1c4);
    goto LAB_0001bbfc;
  case 0x6a:
    pQVar2 = (QColor *)(param_1 + 0x1d4);
    goto LAB_0001bbfc;
  case 0x6b:
    pQVar2 = (QColor *)(param_1 + 0x1e4);
    goto LAB_0001bbfc;
  case 0x6c:
    pQVar2 = (QColor *)(param_1 + 500);
    goto LAB_0001bbfc;
  case 0x6d:
    pQVar2 = (QColor *)(param_1 + 0x204);
    goto LAB_0001bbfc;
  case 0x6e:
    pQVar2 = (QColor *)(param_1 + 0x214);
    goto LAB_0001bbfc;
  case 0x6f:
    pQVar2 = (QColor *)(param_1 + 0x224);
    goto LAB_0001bbfc;
  case 0x70:
    pQVar2 = (QColor *)(param_1 + 0x234);
    goto LAB_0001bbfc;
  case 0x71:
    pQVar2 = (QColor *)(param_1 + 0x244);
    goto LAB_0001bbfc;
  case 0x72:
    pQVar2 = (QColor *)(param_1 + 0x254);
    goto LAB_0001bbfc;
  case 0x73:
    pQVar2 = (QColor *)(param_1 + 0x264);
    goto LAB_0001bbfc;
  case 0x74:
    pQVar2 = (QColor *)(param_1 + 0x274);
    goto LAB_0001bbfc;
  case 0x75:
    pQVar2 = (QColor *)(param_1 + 0x284);
    goto LAB_0001bbfc;
  case 0x76:
    pQVar2 = (QColor *)(param_1 + 0x294);
    goto LAB_0001bbfc;
  case 0x77:
    pQVar2 = (QColor *)(param_1 + 0x2a4);
    goto LAB_0001bbfc;
  case 0x78:
    pQVar2 = (QColor *)(param_1 + 0x2b4);
    goto LAB_0001bbfc;
  case 0x79:
    pQVar2 = (QColor *)(param_1 + 0x2c4);
    goto LAB_0001bbfc;
  case 0x7a:
    pQVar2 = (QColor *)(param_1 + 0x2d4);
    goto LAB_0001bbfc;
  case 0x7b:
    pQVar2 = (QColor *)(param_1 + 0x2e4);
    goto LAB_0001bbfc;
  case 0x7c:
    pQVar2 = (QColor *)(param_1 + 0x2f4);
    goto LAB_0001bbfc;
  case 0x7d:
    pQVar2 = (QColor *)(param_1 + 0x304);
    goto LAB_0001bbfc;
  case 0x7e:
    pQVar2 = (QColor *)(param_1 + 0x314);
    goto LAB_0001bbfc;
  case 0x7f:
    pQVar2 = (QColor *)(param_1 + 0x324);
    goto LAB_0001bbfc;
  case 0x80:
    pQVar2 = (QColor *)(param_1 + 0x334);
    goto LAB_0001bbfc;
  case 0x81:
    pQVar2 = (QColor *)(param_1 + 0x344);
    goto LAB_0001bbfc;
  case 0x82:
    pQVar2 = (QColor *)(param_1 + 0x354);
    goto LAB_0001bbfc;
  case 0x83:
    pQVar2 = (QColor *)(param_1 + 0x364);
    goto LAB_0001bbfc;
  case 0x84:
    pQVar2 = (QColor *)(param_1 + 0x374);
    goto LAB_0001bbfc;
  case 0x85:
    pQVar2 = (QColor *)(param_1 + 900);
    goto LAB_0001bbfc;
  case 0x86:
    pQVar2 = (QColor *)(param_1 + 0x394);
    goto LAB_0001bbfc;
  case 0x87:
    pQVar2 = (QColor *)(param_1 + 0x3a4);
    goto LAB_0001bbfc;
  case 0x88:
    pQVar2 = (QColor *)(param_1 + 0x3b4);
    goto LAB_0001bbfc;
  case 0x89:
    pQVar2 = (QColor *)(param_1 + 0x3c4);
    goto LAB_0001bbfc;
  case 0x8a:
    pQVar2 = (QColor *)(param_1 + 0x3d4);
    goto LAB_0001bbfc;
  case 0x8b:
    pQVar2 = (QColor *)(param_1 + 0x3e4);
    goto LAB_0001bbfc;
  case 0x8c:
    pQVar2 = (QColor *)(param_1 + 0x3f4);
    goto LAB_0001bbfc;
  case 0x8d:
    pQVar2 = (QColor *)(param_1 + 0x404);
    goto LAB_0001bbfc;
  case 0x8e:
    pQVar2 = (QColor *)(param_1 + 0x414);
    goto LAB_0001bbfc;
  case 0x8f:
    pQVar2 = (QColor *)(param_1 + 0x424);
    goto LAB_0001bbfc;
  case 0x90:
    pQVar2 = (QColor *)(param_1 + 0x434);
    goto LAB_0001bbfc;
  case 0x91:
    pQVar2 = (QColor *)(param_1 + 0x444);
    goto LAB_0001bbfc;
  case 0x92:
    pQVar2 = (QColor *)(param_1 + 0x454);
    goto LAB_0001bbfc;
  case 0x93:
    pQVar2 = (QColor *)(param_1 + 0x464);
    goto LAB_0001bbfc;
  case 0x94:
    pQVar2 = (QColor *)(param_1 + 0x474);
    goto LAB_0001bbfc;
  case 0x95:
    pQVar2 = (QColor *)(param_1 + 0x484);
    goto LAB_0001bbfc;
  case 0x96:
    pQVar2 = (QColor *)(param_1 + 0x494);
    goto LAB_0001bbfc;
  case 0x97:
    pQVar2 = (QColor *)(param_1 + 0x4a4);
    goto LAB_0001bbfc;
  case 0x98:
    pQVar2 = (QColor *)(param_1 + 0x4b4);
    goto LAB_0001bbfc;
  case 0x99:
    pQVar2 = (QColor *)(param_1 + 0x4c4);
    goto LAB_0001bbfc;
  case 0x9a:
    pQVar2 = (QColor *)(param_1 + 0x4d4);
    goto LAB_0001bbfc;
  case 0x9b:
    pQVar2 = (QColor *)(param_1 + 0x4e4);
    goto LAB_0001bbfc;
  case 0x9c:
    pQVar2 = (QColor *)(param_1 + 0x4f4);
    goto LAB_0001bbfc;
  case 0x9d:
    pQVar2 = (QColor *)(param_1 + 0x504);
LAB_0001bbfc:
    QColor::operator=((QColor *)this,pQVar2);
    return;
  }
switchD_00044be8_default:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00045e30 size=148

/* settings_2571_Label_SkinName_Pixel_ambiance_4::qt_metacast(char const*) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_4::qt_metacast
          (settings_2571_Label_SkinName_Pixel_ambiance_4 *this,char *param_1)

{
  int iVar1;
  settings_2571_Label_SkinName_Pixel_ambiance_4 *psVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (settings_2571_Label_SkinName_Pixel_ambiance_4 *)0x0;
  }
  else {
    psVar2 = (settings_2571_Label_SkinName_Pixel_ambiance_4 *)
             strcmp(param_1,"settings_2571_Label_SkinName_Pixel_ambiance_4");
    if (psVar2 != (settings_2571_Label_SkinName_Pixel_ambiance_4 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00045ec0;
    }
  }
  psVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00045ec0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(psVar2);
}



//==== qt_metacall @ 00045ed0 size=180

/* settings_2571_Label_SkinName_Pixel_ambiance_4::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_4::qt_metacall
          (settings_2571_Label_SkinName_Pixel_ambiance_4 *this,uint param_2,undefined4 param_3,
          undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x9e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x9e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_4 @ 00045f8c size=1460

/* settings_2571_Label_SkinName_Pixel_ambiance_4::~settings_2571_Label_SkinName_Pixel_ambiance_4()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_4::~settings_2571_Label_SkinName_Pixel_ambiance_4
          (settings_2571_Label_SkinName_Pixel_ambiance_4 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x50);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7468;
  if (iVar4 == 0) {
LAB_00045fd0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x50);
      goto LAB_00045fd0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x4c);
  if (*(int *)pQVar3 == 0) {
LAB_00045fec:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x4c);
      goto LAB_00045fec;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x48);
  if (*(int *)pQVar3 == 0) {
LAB_00046008:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x48);
      goto LAB_00046008;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x44);
  if (*(int *)pQVar3 == 0) {
LAB_00046024:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x44);
      goto LAB_00046024;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x40);
  if (*(int *)pQVar3 == 0) {
LAB_00046040:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x40);
      goto LAB_00046040;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x3c);
  if (*(int *)pQVar3 == 0) {
LAB_0004605c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x3c);
      goto LAB_0004605c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x38);
  if (*(int *)pQVar3 == 0) {
LAB_00046078:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x38);
      goto LAB_00046078;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x34);
  if (*(int *)pQVar3 == 0) {
LAB_00046094:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x34);
      goto LAB_00046094;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x30);
  if (*(int *)pQVar3 == 0) {
LAB_000460b0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x30);
      goto LAB_000460b0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x2c);
  if (*(int *)pQVar3 == 0) {
LAB_000460cc:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x2c);
      goto LAB_000460cc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x28);
  if (*(int *)pQVar3 == 0) {
LAB_000460e8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x28);
      goto LAB_000460e8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x24);
  if (*(int *)pQVar3 == 0) {
LAB_00046104:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x24);
      goto LAB_00046104;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x20);
  if (*(int *)pQVar3 == 0) {
LAB_00046120:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x20);
      goto LAB_00046120;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x1c);
  if (*(int *)pQVar3 == 0) {
LAB_0004613c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x1c);
      goto LAB_0004613c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x18);
  if (*(int *)pQVar3 == 0) {
LAB_00046158:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x18);
      goto LAB_00046158;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x14);
  if (*(int *)pQVar3 == 0) {
LAB_00046174:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_00046174;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar3 == 0) {
LAB_00046190:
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
      goto LAB_00046190;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_000461ac:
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
      goto LAB_000461ac;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_000461d4;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000461d4;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000461d4:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_4 @ 00046630 size=80

/* settings_2571_Label_SkinName_Pixel_ambiance_4::~settings_2571_Label_SkinName_Pixel_ambiance_4()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_4::~settings_2571_Label_SkinName_Pixel_ambiance_4
          (settings_2571_Label_SkinName_Pixel_ambiance_4 *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~settings_2571_Label_SkinName_Pixel_ambiance_4(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00046688 size=112

/* WARNING: Removing unreachable block (ram,0x000466f4) */
/* settings_2571_Label_SkinName_Pixel_ambiance_5::metaObject() const */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_5::metaObject
          (settings_2571_Label_SkinName_Pixel_ambiance_5 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00046704 size=4748

/* WARNING: Removing unreachable block (ram,0x00047850) */
/* WARNING: Removing unreachable block (ram,0x0004784c) */
/* WARNING: Removing unreachable block (ram,0x00047868) */
/* WARNING: Removing unreachable block (ram,0x00047870) */
/* WARNING: Removing unreachable block (ram,0x00047860) */
/* WARNING: Removing unreachable block (ram,0x0004785c) */
/* WARNING: Removing unreachable block (ram,0x0004787c) */
/* WARNING: Removing unreachable block (ram,0x00047840) */
/* WARNING: Removing unreachable block (ram,0x00047878) */
/* WARNING: Removing unreachable block (ram,0x00047844) */
/* WARNING: Removing unreachable block (ram,0x00047918) */
/* WARNING: Removing unreachable block (ram,0x00047920) */
/* WARNING: Removing unreachable block (ram,0x00047928) */
/* WARNING: Removing unreachable block (ram,0x00047930) */
/* WARNING: Removing unreachable block (ram,0x00047938) */
/* WARNING: Removing unreachable block (ram,0x00047940) */
/* WARNING: Removing unreachable block (ram,0x00047948) */
/* WARNING: Removing unreachable block (ram,0x00047950) */
/* WARNING: Removing unreachable block (ram,0x00047958) */
/* WARNING: Removing unreachable block (ram,0x00047960) */
/* WARNING: Removing unreachable block (ram,0x00047968) */
/* WARNING: Removing unreachable block (ram,0x00047970) */
/* WARNING: Removing unreachable block (ram,0x00047978) */
/* WARNING: Removing unreachable block (ram,0x00047980) */
/* WARNING: Removing unreachable block (ram,0x00047988) */
/* WARNING: Removing unreachable block (ram,0x00047990) */
/* WARNING: Removing unreachable block (ram,0x000478d8) */
/* WARNING: Removing unreachable block (ram,0x000478e0) */
/* WARNING: Removing unreachable block (ram,0x000478e8) */
/* WARNING: Removing unreachable block (ram,0x000478f0) */
/* WARNING: Removing unreachable block (ram,0x000478f8) */
/* WARNING: Removing unreachable block (ram,0x00047900) */
/* WARNING: Removing unreachable block (ram,0x00047908) */
/* WARNING: Removing unreachable block (ram,0x00047910) */
/* WARNING: Removing unreachable block (ram,0x000478b8) */
/* WARNING: Removing unreachable block (ram,0x000478c0) */
/* WARNING: Removing unreachable block (ram,0x000478c8) */
/* WARNING: Removing unreachable block (ram,0x000478d0) */
/* WARNING: Removing unreachable block (ram,0x000478a8) */
/* WARNING: Removing unreachable block (ram,0x000478b0) */
/* WARNING: Removing unreachable block (ram,0x000478a0) */
/* WARNING: Removing unreachable block (ram,0x0004789c) */
/* WARNING: Removing unreachable block (ram,0x00047894) */
/* WARNING: Removing unreachable block (ram,0x000478a4) */
/* WARNING: Removing unreachable block (ram,0x000478b4) */
/* WARNING: Removing unreachable block (ram,0x000478ac) */
/* WARNING: Removing unreachable block (ram,0x000478d4) */
/* WARNING: Removing unreachable block (ram,0x000478cc) */
/* WARNING: Removing unreachable block (ram,0x000478c4) */
/* WARNING: Removing unreachable block (ram,0x000478bc) */
/* WARNING: Removing unreachable block (ram,0x00047914) */
/* WARNING: Removing unreachable block (ram,0x0004790c) */
/* WARNING: Removing unreachable block (ram,0x00047904) */
/* WARNING: Removing unreachable block (ram,0x000478fc) */
/* WARNING: Removing unreachable block (ram,0x000478f4) */
/* WARNING: Removing unreachable block (ram,0x000478ec) */
/* WARNING: Removing unreachable block (ram,0x000478e4) */
/* WARNING: Removing unreachable block (ram,0x000478dc) */
/* WARNING: Removing unreachable block (ram,0x00047994) */
/* WARNING: Removing unreachable block (ram,0x0004798c) */
/* WARNING: Removing unreachable block (ram,0x00047984) */
/* WARNING: Removing unreachable block (ram,0x0004797c) */
/* WARNING: Removing unreachable block (ram,0x00047974) */
/* WARNING: Removing unreachable block (ram,0x0004796c) */
/* WARNING: Removing unreachable block (ram,0x00047964) */
/* WARNING: Removing unreachable block (ram,0x0004795c) */
/* WARNING: Removing unreachable block (ram,0x00047954) */
/* WARNING: Removing unreachable block (ram,0x0004794c) */
/* WARNING: Removing unreachable block (ram,0x00047944) */
/* WARNING: Removing unreachable block (ram,0x0004793c) */
/* WARNING: Removing unreachable block (ram,0x00047934) */
/* WARNING: Removing unreachable block (ram,0x0004792c) */
/* WARNING: Removing unreachable block (ram,0x00047924) */
/* WARNING: Removing unreachable block (ram,0x0004791c) */
/* WARNING: Removing unreachable block (ram,0x00047898) */
/* WARNING: Removing unreachable block (ram,0x00047888) */
/* WARNING: Removing unreachable block (ram,0x00047884) */
/* WARNING: Removing unreachable block (ram,0x0004788c) */
/* WARNING: Removing unreachable block (ram,0x00047880) */
/* WARNING: Removing unreachable block (ram,0x00047864) */
/* WARNING: Removing unreachable block (ram,0x00047874) */
/* WARNING: Removing unreachable block (ram,0x0004786c) */
/* WARNING: Removing unreachable block (ram,0x00047858) */
/* WARNING: Removing unreachable block (ram,0x00047854) */
/* WARNING: Removing unreachable block (ram,0x00047848) */
/* WARNING: Removing unreachable block (ram,0x00047890) */
/* settings_2571_Label_SkinName_Pixel_ambiance_5::qt_static_metacall(QObject*, QMetaObject::Call,
   int, void**) */

void settings_2571_Label_SkinName_Pixel_ambiance_5::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  QColor *pQVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_2 != 1) goto switchD_00046750_default;
  this = (QString *)*param_4;
  switch(param_3) {
  case 0:
    QString::operator=(this,(QString *)(param_1 + 8));
    return;
  case 1:
    QString::operator=(this,(QString *)(param_1 + 0xc));
    return;
  case 2:
    QString::operator=(this,(QString *)(param_1 + 0x10));
    return;
  case 3:
    QString::operator=(this,(QString *)(param_1 + 0x14));
    return;
  case 4:
    QString::operator=(this,(QString *)(param_1 + 0x18));
    return;
  case 5:
    QString::operator=(this,(QString *)(param_1 + 0x1c));
    return;
  case 6:
    QString::operator=(this,(QString *)(param_1 + 0x20));
    return;
  case 7:
    QString::operator=(this,(QString *)(param_1 + 0x24));
    return;
  case 8:
    QString::operator=(this,(QString *)(param_1 + 0x28));
    return;
  case 9:
    QString::operator=(this,(QString *)(param_1 + 0x2c));
    return;
  case 10:
    QString::operator=(this,(QString *)(param_1 + 0x30));
    return;
  case 0xb:
    QString::operator=(this,(QString *)(param_1 + 0x34));
    return;
  case 0xc:
    QString::operator=(this,(QString *)(param_1 + 0x38));
    return;
  case 0xd:
    QString::operator=(this,(QString *)(param_1 + 0x3c));
    return;
  case 0xe:
    QString::operator=(this,(QString *)(param_1 + 0x40));
    return;
  case 0xf:
    QString::operator=(this,(QString *)(param_1 + 0x44));
    return;
  case 0x10:
    QString::operator=(this,(QString *)(param_1 + 0x48));
    return;
  case 0x11:
    QString::operator=(this,(QString *)(param_1 + 0x4c));
    return;
  case 0x12:
    QString::operator=(this,(QString *)(param_1 + 0x50));
    return;
  case 0x13:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
    break;
  case 0x14:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
    break;
  case 0x15:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
    break;
  case 0x16:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
    break;
  case 0x17:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
    break;
  case 0x18:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
    break;
  case 0x19:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
    break;
  case 0x1a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
    break;
  case 0x1b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    break;
  case 0x1c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x66);
    break;
  case 0x1d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x68);
    break;
  case 0x1e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6a);
    break;
  case 0x1f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6c);
    break;
  case 0x20:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6e);
    break;
  case 0x21:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x70);
    break;
  case 0x22:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x72);
    break;
  case 0x23:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x74);
    break;
  case 0x24:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x76);
    break;
  case 0x25:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x78);
    break;
  case 0x26:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7a);
    break;
  case 0x27:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7c);
    break;
  case 0x28:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7e);
    break;
  case 0x29:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x80);
    break;
  case 0x2a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x82);
    break;
  case 0x2b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x84);
    break;
  case 0x2c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x86);
    break;
  case 0x2d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x88);
    break;
  case 0x2e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8a);
    break;
  case 0x2f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8c);
    break;
  case 0x30:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8e);
    break;
  case 0x31:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x90);
    break;
  case 0x32:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x92);
    break;
  case 0x33:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x94);
    break;
  case 0x34:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x96);
    break;
  case 0x35:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x98);
    break;
  case 0x36:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9a);
    break;
  case 0x37:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9c);
    break;
  case 0x38:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9e);
    break;
  case 0x39:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa0);
    break;
  case 0x3a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa2);
    break;
  case 0x3b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa4);
    break;
  case 0x3c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa6);
    break;
  case 0x3d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa8);
    break;
  case 0x3e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xaa);
    break;
  case 0x3f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xac);
    break;
  case 0x40:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xae);
    break;
  case 0x41:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb0);
    break;
  case 0x42:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb2);
    break;
  case 0x43:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb4);
    break;
  case 0x44:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb6);
    break;
  case 0x45:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb8);
    break;
  case 0x46:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xba);
    break;
  case 0x47:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbc);
    break;
  case 0x48:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbe);
    break;
  case 0x49:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc0);
    break;
  case 0x4a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc2);
    break;
  case 0x4b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc4);
    break;
  case 0x4c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc6);
    break;
  case 0x4d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 200);
    break;
  case 0x4e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xca);
    break;
  case 0x4f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xcc);
    break;
  case 0x50:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xce);
    break;
  case 0x51:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd0);
    break;
  case 0x52:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd2);
    break;
  case 0x53:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd4);
    break;
  case 0x54:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd6);
    break;
  case 0x55:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd8);
    break;
  case 0x56:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xda);
    break;
  case 0x57:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xdc);
    break;
  case 0x58:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xde);
    break;
  case 0x59:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe0);
    break;
  case 0x5a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe2);
    break;
  case 0x5b:
    pQVar2 = (QColor *)(param_1 + 0xe4);
    goto LAB_0001bbfc;
  case 0x5c:
    pQVar2 = (QColor *)(param_1 + 0xf4);
    goto LAB_0001bbfc;
  case 0x5d:
    pQVar2 = (QColor *)(param_1 + 0x104);
    goto LAB_0001bbfc;
  case 0x5e:
    pQVar2 = (QColor *)(param_1 + 0x114);
    goto LAB_0001bbfc;
  case 0x5f:
    pQVar2 = (QColor *)(param_1 + 0x124);
    goto LAB_0001bbfc;
  case 0x60:
    pQVar2 = (QColor *)(param_1 + 0x134);
    goto LAB_0001bbfc;
  case 0x61:
    pQVar2 = (QColor *)(param_1 + 0x144);
    goto LAB_0001bbfc;
  case 0x62:
    pQVar2 = (QColor *)(param_1 + 0x154);
    goto LAB_0001bbfc;
  case 99:
    pQVar2 = (QColor *)(param_1 + 0x164);
    goto LAB_0001bbfc;
  case 100:
    pQVar2 = (QColor *)(param_1 + 0x174);
    goto LAB_0001bbfc;
  case 0x65:
    pQVar2 = (QColor *)(param_1 + 0x184);
    goto LAB_0001bbfc;
  case 0x66:
    pQVar2 = (QColor *)(param_1 + 0x194);
    goto LAB_0001bbfc;
  case 0x67:
    pQVar2 = (QColor *)(param_1 + 0x1a4);
    goto LAB_0001bbfc;
  case 0x68:
    pQVar2 = (QColor *)(param_1 + 0x1b4);
    goto LAB_0001bbfc;
  case 0x69:
    pQVar2 = (QColor *)(param_1 + 0x1c4);
    goto LAB_0001bbfc;
  case 0x6a:
    pQVar2 = (QColor *)(param_1 + 0x1d4);
    goto LAB_0001bbfc;
  case 0x6b:
    pQVar2 = (QColor *)(param_1 + 0x1e4);
    goto LAB_0001bbfc;
  case 0x6c:
    pQVar2 = (QColor *)(param_1 + 500);
    goto LAB_0001bbfc;
  case 0x6d:
    pQVar2 = (QColor *)(param_1 + 0x204);
    goto LAB_0001bbfc;
  case 0x6e:
    pQVar2 = (QColor *)(param_1 + 0x214);
    goto LAB_0001bbfc;
  case 0x6f:
    pQVar2 = (QColor *)(param_1 + 0x224);
    goto LAB_0001bbfc;
  case 0x70:
    pQVar2 = (QColor *)(param_1 + 0x234);
    goto LAB_0001bbfc;
  case 0x71:
    pQVar2 = (QColor *)(param_1 + 0x244);
    goto LAB_0001bbfc;
  case 0x72:
    pQVar2 = (QColor *)(param_1 + 0x254);
    goto LAB_0001bbfc;
  case 0x73:
    pQVar2 = (QColor *)(param_1 + 0x264);
    goto LAB_0001bbfc;
  case 0x74:
    pQVar2 = (QColor *)(param_1 + 0x274);
    goto LAB_0001bbfc;
  case 0x75:
    pQVar2 = (QColor *)(param_1 + 0x284);
    goto LAB_0001bbfc;
  case 0x76:
    pQVar2 = (QColor *)(param_1 + 0x294);
    goto LAB_0001bbfc;
  case 0x77:
    pQVar2 = (QColor *)(param_1 + 0x2a4);
    goto LAB_0001bbfc;
  case 0x78:
    pQVar2 = (QColor *)(param_1 + 0x2b4);
    goto LAB_0001bbfc;
  case 0x79:
    pQVar2 = (QColor *)(param_1 + 0x2c4);
    goto LAB_0001bbfc;
  case 0x7a:
    pQVar2 = (QColor *)(param_1 + 0x2d4);
    goto LAB_0001bbfc;
  case 0x7b:
    pQVar2 = (QColor *)(param_1 + 0x2e4);
    goto LAB_0001bbfc;
  case 0x7c:
    pQVar2 = (QColor *)(param_1 + 0x2f4);
    goto LAB_0001bbfc;
  case 0x7d:
    pQVar2 = (QColor *)(param_1 + 0x304);
    goto LAB_0001bbfc;
  case 0x7e:
    pQVar2 = (QColor *)(param_1 + 0x314);
    goto LAB_0001bbfc;
  case 0x7f:
    pQVar2 = (QColor *)(param_1 + 0x324);
    goto LAB_0001bbfc;
  case 0x80:
    pQVar2 = (QColor *)(param_1 + 0x334);
    goto LAB_0001bbfc;
  case 0x81:
    pQVar2 = (QColor *)(param_1 + 0x344);
    goto LAB_0001bbfc;
  case 0x82:
    pQVar2 = (QColor *)(param_1 + 0x354);
    goto LAB_0001bbfc;
  case 0x83:
    pQVar2 = (QColor *)(param_1 + 0x364);
    goto LAB_0001bbfc;
  case 0x84:
    pQVar2 = (QColor *)(param_1 + 0x374);
    goto LAB_0001bbfc;
  case 0x85:
    pQVar2 = (QColor *)(param_1 + 900);
    goto LAB_0001bbfc;
  case 0x86:
    pQVar2 = (QColor *)(param_1 + 0x394);
    goto LAB_0001bbfc;
  case 0x87:
    pQVar2 = (QColor *)(param_1 + 0x3a4);
    goto LAB_0001bbfc;
  case 0x88:
    pQVar2 = (QColor *)(param_1 + 0x3b4);
    goto LAB_0001bbfc;
  case 0x89:
    pQVar2 = (QColor *)(param_1 + 0x3c4);
    goto LAB_0001bbfc;
  case 0x8a:
    pQVar2 = (QColor *)(param_1 + 0x3d4);
    goto LAB_0001bbfc;
  case 0x8b:
    pQVar2 = (QColor *)(param_1 + 0x3e4);
    goto LAB_0001bbfc;
  case 0x8c:
    pQVar2 = (QColor *)(param_1 + 0x3f4);
    goto LAB_0001bbfc;
  case 0x8d:
    pQVar2 = (QColor *)(param_1 + 0x404);
    goto LAB_0001bbfc;
  case 0x8e:
    pQVar2 = (QColor *)(param_1 + 0x414);
    goto LAB_0001bbfc;
  case 0x8f:
    pQVar2 = (QColor *)(param_1 + 0x424);
    goto LAB_0001bbfc;
  case 0x90:
    pQVar2 = (QColor *)(param_1 + 0x434);
    goto LAB_0001bbfc;
  case 0x91:
    pQVar2 = (QColor *)(param_1 + 0x444);
    goto LAB_0001bbfc;
  case 0x92:
    pQVar2 = (QColor *)(param_1 + 0x454);
    goto LAB_0001bbfc;
  case 0x93:
    pQVar2 = (QColor *)(param_1 + 0x464);
    goto LAB_0001bbfc;
  case 0x94:
    pQVar2 = (QColor *)(param_1 + 0x474);
    goto LAB_0001bbfc;
  case 0x95:
    pQVar2 = (QColor *)(param_1 + 0x484);
    goto LAB_0001bbfc;
  case 0x96:
    pQVar2 = (QColor *)(param_1 + 0x494);
    goto LAB_0001bbfc;
  case 0x97:
    pQVar2 = (QColor *)(param_1 + 0x4a4);
    goto LAB_0001bbfc;
  case 0x98:
    pQVar2 = (QColor *)(param_1 + 0x4b4);
    goto LAB_0001bbfc;
  case 0x99:
    pQVar2 = (QColor *)(param_1 + 0x4c4);
    goto LAB_0001bbfc;
  case 0x9a:
    pQVar2 = (QColor *)(param_1 + 0x4d4);
    goto LAB_0001bbfc;
  case 0x9b:
    pQVar2 = (QColor *)(param_1 + 0x4e4);
    goto LAB_0001bbfc;
  case 0x9c:
    pQVar2 = (QColor *)(param_1 + 0x4f4);
    goto LAB_0001bbfc;
  case 0x9d:
    pQVar2 = (QColor *)(param_1 + 0x504);
LAB_0001bbfc:
    QColor::operator=((QColor *)this,pQVar2);
    return;
  }
switchD_00046750_default:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00047998 size=148

/* settings_2571_Label_SkinName_Pixel_ambiance_5::qt_metacast(char const*) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_5::qt_metacast
          (settings_2571_Label_SkinName_Pixel_ambiance_5 *this,char *param_1)

{
  int iVar1;
  settings_2571_Label_SkinName_Pixel_ambiance_5 *psVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (settings_2571_Label_SkinName_Pixel_ambiance_5 *)0x0;
  }
  else {
    psVar2 = (settings_2571_Label_SkinName_Pixel_ambiance_5 *)
             strcmp(param_1,"settings_2571_Label_SkinName_Pixel_ambiance_5");
    if (psVar2 != (settings_2571_Label_SkinName_Pixel_ambiance_5 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00047a28;
    }
  }
  psVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00047a28:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(psVar2);
}



//==== qt_metacall @ 00047a38 size=180

/* settings_2571_Label_SkinName_Pixel_ambiance_5::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_5::qt_metacall
          (settings_2571_Label_SkinName_Pixel_ambiance_5 *this,uint param_2,undefined4 param_3,
          undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x9e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x9e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_5 @ 00047af4 size=1460

/* settings_2571_Label_SkinName_Pixel_ambiance_5::~settings_2571_Label_SkinName_Pixel_ambiance_5()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_5::~settings_2571_Label_SkinName_Pixel_ambiance_5
          (settings_2571_Label_SkinName_Pixel_ambiance_5 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x50);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e74c8;
  if (iVar4 == 0) {
LAB_00047b38:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x50);
      goto LAB_00047b38;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x4c);
  if (*(int *)pQVar3 == 0) {
LAB_00047b54:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x4c);
      goto LAB_00047b54;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x48);
  if (*(int *)pQVar3 == 0) {
LAB_00047b70:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x48);
      goto LAB_00047b70;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x44);
  if (*(int *)pQVar3 == 0) {
LAB_00047b8c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x44);
      goto LAB_00047b8c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x40);
  if (*(int *)pQVar3 == 0) {
LAB_00047ba8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x40);
      goto LAB_00047ba8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x3c);
  if (*(int *)pQVar3 == 0) {
LAB_00047bc4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x3c);
      goto LAB_00047bc4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x38);
  if (*(int *)pQVar3 == 0) {
LAB_00047be0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x38);
      goto LAB_00047be0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x34);
  if (*(int *)pQVar3 == 0) {
LAB_00047bfc:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x34);
      goto LAB_00047bfc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x30);
  if (*(int *)pQVar3 == 0) {
LAB_00047c18:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x30);
      goto LAB_00047c18;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x2c);
  if (*(int *)pQVar3 == 0) {
LAB_00047c34:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x2c);
      goto LAB_00047c34;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x28);
  if (*(int *)pQVar3 == 0) {
LAB_00047c50:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x28);
      goto LAB_00047c50;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x24);
  if (*(int *)pQVar3 == 0) {
LAB_00047c6c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x24);
      goto LAB_00047c6c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x20);
  if (*(int *)pQVar3 == 0) {
LAB_00047c88:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x20);
      goto LAB_00047c88;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x1c);
  if (*(int *)pQVar3 == 0) {
LAB_00047ca4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x1c);
      goto LAB_00047ca4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x18);
  if (*(int *)pQVar3 == 0) {
LAB_00047cc0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x18);
      goto LAB_00047cc0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x14);
  if (*(int *)pQVar3 == 0) {
LAB_00047cdc:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_00047cdc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar3 == 0) {
LAB_00047cf8:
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
      goto LAB_00047cf8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_00047d14:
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
      goto LAB_00047d14;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_00047d3c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00047d3c;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00047d3c:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_5 @ 00048198 size=80

/* settings_2571_Label_SkinName_Pixel_ambiance_5::~settings_2571_Label_SkinName_Pixel_ambiance_5()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_5::~settings_2571_Label_SkinName_Pixel_ambiance_5
          (settings_2571_Label_SkinName_Pixel_ambiance_5 *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~settings_2571_Label_SkinName_Pixel_ambiance_5(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 000481f0 size=112

/* WARNING: Removing unreachable block (ram,0x0004825c) */
/* settings_2571_Label_SkinName_Pixel_ambiance_6::metaObject() const */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_6::metaObject
          (settings_2571_Label_SkinName_Pixel_ambiance_6 *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0004826c size=4748

/* WARNING: Removing unreachable block (ram,0x000493b8) */
/* WARNING: Removing unreachable block (ram,0x000493b4) */
/* WARNING: Removing unreachable block (ram,0x000493d0) */
/* WARNING: Removing unreachable block (ram,0x000493d8) */
/* WARNING: Removing unreachable block (ram,0x000493c8) */
/* WARNING: Removing unreachable block (ram,0x000493c4) */
/* WARNING: Removing unreachable block (ram,0x000493e4) */
/* WARNING: Removing unreachable block (ram,0x000493a8) */
/* WARNING: Removing unreachable block (ram,0x000493e0) */
/* WARNING: Removing unreachable block (ram,0x000493ac) */
/* WARNING: Removing unreachable block (ram,0x00049480) */
/* WARNING: Removing unreachable block (ram,0x00049488) */
/* WARNING: Removing unreachable block (ram,0x00049490) */
/* WARNING: Removing unreachable block (ram,0x00049498) */
/* WARNING: Removing unreachable block (ram,0x000494a0) */
/* WARNING: Removing unreachable block (ram,0x000494a8) */
/* WARNING: Removing unreachable block (ram,0x000494b0) */
/* WARNING: Removing unreachable block (ram,0x000494b8) */
/* WARNING: Removing unreachable block (ram,0x000494c0) */
/* WARNING: Removing unreachable block (ram,0x000494c8) */
/* WARNING: Removing unreachable block (ram,0x000494d0) */
/* WARNING: Removing unreachable block (ram,0x000494d8) */
/* WARNING: Removing unreachable block (ram,0x000494e0) */
/* WARNING: Removing unreachable block (ram,0x000494e8) */
/* WARNING: Removing unreachable block (ram,0x000494f0) */
/* WARNING: Removing unreachable block (ram,0x000494f8) */
/* WARNING: Removing unreachable block (ram,0x00049440) */
/* WARNING: Removing unreachable block (ram,0x00049448) */
/* WARNING: Removing unreachable block (ram,0x00049450) */
/* WARNING: Removing unreachable block (ram,0x00049458) */
/* WARNING: Removing unreachable block (ram,0x00049460) */
/* WARNING: Removing unreachable block (ram,0x00049468) */
/* WARNING: Removing unreachable block (ram,0x00049470) */
/* WARNING: Removing unreachable block (ram,0x00049478) */
/* WARNING: Removing unreachable block (ram,0x00049420) */
/* WARNING: Removing unreachable block (ram,0x00049428) */
/* WARNING: Removing unreachable block (ram,0x00049430) */
/* WARNING: Removing unreachable block (ram,0x00049438) */
/* WARNING: Removing unreachable block (ram,0x00049410) */
/* WARNING: Removing unreachable block (ram,0x00049418) */
/* WARNING: Removing unreachable block (ram,0x00049408) */
/* WARNING: Removing unreachable block (ram,0x00049404) */
/* WARNING: Removing unreachable block (ram,0x000493fc) */
/* WARNING: Removing unreachable block (ram,0x0004940c) */
/* WARNING: Removing unreachable block (ram,0x0004941c) */
/* WARNING: Removing unreachable block (ram,0x00049414) */
/* WARNING: Removing unreachable block (ram,0x0004943c) */
/* WARNING: Removing unreachable block (ram,0x00049434) */
/* WARNING: Removing unreachable block (ram,0x0004942c) */
/* WARNING: Removing unreachable block (ram,0x00049424) */
/* WARNING: Removing unreachable block (ram,0x0004947c) */
/* WARNING: Removing unreachable block (ram,0x00049474) */
/* WARNING: Removing unreachable block (ram,0x0004946c) */
/* WARNING: Removing unreachable block (ram,0x00049464) */
/* WARNING: Removing unreachable block (ram,0x0004945c) */
/* WARNING: Removing unreachable block (ram,0x00049454) */
/* WARNING: Removing unreachable block (ram,0x0004944c) */
/* WARNING: Removing unreachable block (ram,0x00049444) */
/* WARNING: Removing unreachable block (ram,0x000494fc) */
/* WARNING: Removing unreachable block (ram,0x000494f4) */
/* WARNING: Removing unreachable block (ram,0x000494ec) */
/* WARNING: Removing unreachable block (ram,0x000494e4) */
/* WARNING: Removing unreachable block (ram,0x000494dc) */
/* WARNING: Removing unreachable block (ram,0x000494d4) */
/* WARNING: Removing unreachable block (ram,0x000494cc) */
/* WARNING: Removing unreachable block (ram,0x000494c4) */
/* WARNING: Removing unreachable block (ram,0x000494bc) */
/* WARNING: Removing unreachable block (ram,0x000494b4) */
/* WARNING: Removing unreachable block (ram,0x000494ac) */
/* WARNING: Removing unreachable block (ram,0x000494a4) */
/* WARNING: Removing unreachable block (ram,0x0004949c) */
/* WARNING: Removing unreachable block (ram,0x00049494) */
/* WARNING: Removing unreachable block (ram,0x0004948c) */
/* WARNING: Removing unreachable block (ram,0x00049484) */
/* WARNING: Removing unreachable block (ram,0x00049400) */
/* WARNING: Removing unreachable block (ram,0x000493f0) */
/* WARNING: Removing unreachable block (ram,0x000493ec) */
/* WARNING: Removing unreachable block (ram,0x000493f4) */
/* WARNING: Removing unreachable block (ram,0x000493e8) */
/* WARNING: Removing unreachable block (ram,0x000493cc) */
/* WARNING: Removing unreachable block (ram,0x000493dc) */
/* WARNING: Removing unreachable block (ram,0x000493d4) */
/* WARNING: Removing unreachable block (ram,0x000493c0) */
/* WARNING: Removing unreachable block (ram,0x000493bc) */
/* WARNING: Removing unreachable block (ram,0x000493b0) */
/* WARNING: Removing unreachable block (ram,0x000493f8) */
/* settings_2571_Label_SkinName_Pixel_ambiance_6::qt_static_metacall(QObject*, QMetaObject::Call,
   int, void**) */

void settings_2571_Label_SkinName_Pixel_ambiance_6::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  QColor *pQVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_2 != 1) goto switchD_000482b8_default;
  this = (QString *)*param_4;
  switch(param_3) {
  case 0:
    QString::operator=(this,(QString *)(param_1 + 8));
    return;
  case 1:
    QString::operator=(this,(QString *)(param_1 + 0xc));
    return;
  case 2:
    QString::operator=(this,(QString *)(param_1 + 0x10));
    return;
  case 3:
    QString::operator=(this,(QString *)(param_1 + 0x14));
    return;
  case 4:
    QString::operator=(this,(QString *)(param_1 + 0x18));
    return;
  case 5:
    QString::operator=(this,(QString *)(param_1 + 0x1c));
    return;
  case 6:
    QString::operator=(this,(QString *)(param_1 + 0x20));
    return;
  case 7:
    QString::operator=(this,(QString *)(param_1 + 0x24));
    return;
  case 8:
    QString::operator=(this,(QString *)(param_1 + 0x28));
    return;
  case 9:
    QString::operator=(this,(QString *)(param_1 + 0x2c));
    return;
  case 10:
    QString::operator=(this,(QString *)(param_1 + 0x30));
    return;
  case 0xb:
    QString::operator=(this,(QString *)(param_1 + 0x34));
    return;
  case 0xc:
    QString::operator=(this,(QString *)(param_1 + 0x38));
    return;
  case 0xd:
    QString::operator=(this,(QString *)(param_1 + 0x3c));
    return;
  case 0xe:
    QString::operator=(this,(QString *)(param_1 + 0x40));
    return;
  case 0xf:
    QString::operator=(this,(QString *)(param_1 + 0x44));
    return;
  case 0x10:
    QString::operator=(this,(QString *)(param_1 + 0x48));
    return;
  case 0x11:
    QString::operator=(this,(QString *)(param_1 + 0x4c));
    return;
  case 0x12:
    QString::operator=(this,(QString *)(param_1 + 0x50));
    return;
  case 0x13:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x54);
    break;
  case 0x14:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x56);
    break;
  case 0x15:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x58);
    break;
  case 0x16:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5a);
    break;
  case 0x17:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5c);
    break;
  case 0x18:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x5e);
    break;
  case 0x19:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x60);
    break;
  case 0x1a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x62);
    break;
  case 0x1b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 100);
    break;
  case 0x1c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x66);
    break;
  case 0x1d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x68);
    break;
  case 0x1e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6a);
    break;
  case 0x1f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6c);
    break;
  case 0x20:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x6e);
    break;
  case 0x21:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x70);
    break;
  case 0x22:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x72);
    break;
  case 0x23:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x74);
    break;
  case 0x24:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x76);
    break;
  case 0x25:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x78);
    break;
  case 0x26:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7a);
    break;
  case 0x27:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7c);
    break;
  case 0x28:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x7e);
    break;
  case 0x29:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x80);
    break;
  case 0x2a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x82);
    break;
  case 0x2b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x84);
    break;
  case 0x2c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x86);
    break;
  case 0x2d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x88);
    break;
  case 0x2e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8a);
    break;
  case 0x2f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8c);
    break;
  case 0x30:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x8e);
    break;
  case 0x31:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x90);
    break;
  case 0x32:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x92);
    break;
  case 0x33:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x94);
    break;
  case 0x34:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x96);
    break;
  case 0x35:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x98);
    break;
  case 0x36:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9a);
    break;
  case 0x37:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9c);
    break;
  case 0x38:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0x9e);
    break;
  case 0x39:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa0);
    break;
  case 0x3a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa2);
    break;
  case 0x3b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa4);
    break;
  case 0x3c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa6);
    break;
  case 0x3d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xa8);
    break;
  case 0x3e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xaa);
    break;
  case 0x3f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xac);
    break;
  case 0x40:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xae);
    break;
  case 0x41:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb0);
    break;
  case 0x42:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb2);
    break;
  case 0x43:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb4);
    break;
  case 0x44:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb6);
    break;
  case 0x45:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xb8);
    break;
  case 0x46:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xba);
    break;
  case 0x47:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbc);
    break;
  case 0x48:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xbe);
    break;
  case 0x49:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc0);
    break;
  case 0x4a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc2);
    break;
  case 0x4b:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc4);
    break;
  case 0x4c:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc6);
    break;
  case 0x4d:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 200);
    break;
  case 0x4e:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xca);
    break;
  case 0x4f:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xcc);
    break;
  case 0x50:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xce);
    break;
  case 0x51:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd0);
    break;
  case 0x52:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd2);
    break;
  case 0x53:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd4);
    break;
  case 0x54:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd6);
    break;
  case 0x55:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xd8);
    break;
  case 0x56:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xda);
    break;
  case 0x57:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xdc);
    break;
  case 0x58:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xde);
    break;
  case 0x59:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe0);
    break;
  case 0x5a:
    *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe2);
    break;
  case 0x5b:
    pQVar2 = (QColor *)(param_1 + 0xe4);
    goto LAB_0001bbfc;
  case 0x5c:
    pQVar2 = (QColor *)(param_1 + 0xf4);
    goto LAB_0001bbfc;
  case 0x5d:
    pQVar2 = (QColor *)(param_1 + 0x104);
    goto LAB_0001bbfc;
  case 0x5e:
    pQVar2 = (QColor *)(param_1 + 0x114);
    goto LAB_0001bbfc;
  case 0x5f:
    pQVar2 = (QColor *)(param_1 + 0x124);
    goto LAB_0001bbfc;
  case 0x60:
    pQVar2 = (QColor *)(param_1 + 0x134);
    goto LAB_0001bbfc;
  case 0x61:
    pQVar2 = (QColor *)(param_1 + 0x144);
    goto LAB_0001bbfc;
  case 0x62:
    pQVar2 = (QColor *)(param_1 + 0x154);
    goto LAB_0001bbfc;
  case 99:
    pQVar2 = (QColor *)(param_1 + 0x164);
    goto LAB_0001bbfc;
  case 100:
    pQVar2 = (QColor *)(param_1 + 0x174);
    goto LAB_0001bbfc;
  case 0x65:
    pQVar2 = (QColor *)(param_1 + 0x184);
    goto LAB_0001bbfc;
  case 0x66:
    pQVar2 = (QColor *)(param_1 + 0x194);
    goto LAB_0001bbfc;
  case 0x67:
    pQVar2 = (QColor *)(param_1 + 0x1a4);
    goto LAB_0001bbfc;
  case 0x68:
    pQVar2 = (QColor *)(param_1 + 0x1b4);
    goto LAB_0001bbfc;
  case 0x69:
    pQVar2 = (QColor *)(param_1 + 0x1c4);
    goto LAB_0001bbfc;
  case 0x6a:
    pQVar2 = (QColor *)(param_1 + 0x1d4);
    goto LAB_0001bbfc;
  case 0x6b:
    pQVar2 = (QColor *)(param_1 + 0x1e4);
    goto LAB_0001bbfc;
  case 0x6c:
    pQVar2 = (QColor *)(param_1 + 500);
    goto LAB_0001bbfc;
  case 0x6d:
    pQVar2 = (QColor *)(param_1 + 0x204);
    goto LAB_0001bbfc;
  case 0x6e:
    pQVar2 = (QColor *)(param_1 + 0x214);
    goto LAB_0001bbfc;
  case 0x6f:
    pQVar2 = (QColor *)(param_1 + 0x224);
    goto LAB_0001bbfc;
  case 0x70:
    pQVar2 = (QColor *)(param_1 + 0x234);
    goto LAB_0001bbfc;
  case 0x71:
    pQVar2 = (QColor *)(param_1 + 0x244);
    goto LAB_0001bbfc;
  case 0x72:
    pQVar2 = (QColor *)(param_1 + 0x254);
    goto LAB_0001bbfc;
  case 0x73:
    pQVar2 = (QColor *)(param_1 + 0x264);
    goto LAB_0001bbfc;
  case 0x74:
    pQVar2 = (QColor *)(param_1 + 0x274);
    goto LAB_0001bbfc;
  case 0x75:
    pQVar2 = (QColor *)(param_1 + 0x284);
    goto LAB_0001bbfc;
  case 0x76:
    pQVar2 = (QColor *)(param_1 + 0x294);
    goto LAB_0001bbfc;
  case 0x77:
    pQVar2 = (QColor *)(param_1 + 0x2a4);
    goto LAB_0001bbfc;
  case 0x78:
    pQVar2 = (QColor *)(param_1 + 0x2b4);
    goto LAB_0001bbfc;
  case 0x79:
    pQVar2 = (QColor *)(param_1 + 0x2c4);
    goto LAB_0001bbfc;
  case 0x7a:
    pQVar2 = (QColor *)(param_1 + 0x2d4);
    goto LAB_0001bbfc;
  case 0x7b:
    pQVar2 = (QColor *)(param_1 + 0x2e4);
    goto LAB_0001bbfc;
  case 0x7c:
    pQVar2 = (QColor *)(param_1 + 0x2f4);
    goto LAB_0001bbfc;
  case 0x7d:
    pQVar2 = (QColor *)(param_1 + 0x304);
    goto LAB_0001bbfc;
  case 0x7e:
    pQVar2 = (QColor *)(param_1 + 0x314);
    goto LAB_0001bbfc;
  case 0x7f:
    pQVar2 = (QColor *)(param_1 + 0x324);
    goto LAB_0001bbfc;
  case 0x80:
    pQVar2 = (QColor *)(param_1 + 0x334);
    goto LAB_0001bbfc;
  case 0x81:
    pQVar2 = (QColor *)(param_1 + 0x344);
    goto LAB_0001bbfc;
  case 0x82:
    pQVar2 = (QColor *)(param_1 + 0x354);
    goto LAB_0001bbfc;
  case 0x83:
    pQVar2 = (QColor *)(param_1 + 0x364);
    goto LAB_0001bbfc;
  case 0x84:
    pQVar2 = (QColor *)(param_1 + 0x374);
    goto LAB_0001bbfc;
  case 0x85:
    pQVar2 = (QColor *)(param_1 + 900);
    goto LAB_0001bbfc;
  case 0x86:
    pQVar2 = (QColor *)(param_1 + 0x394);
    goto LAB_0001bbfc;
  case 0x87:
    pQVar2 = (QColor *)(param_1 + 0x3a4);
    goto LAB_0001bbfc;
  case 0x88:
    pQVar2 = (QColor *)(param_1 + 0x3b4);
    goto LAB_0001bbfc;
  case 0x89:
    pQVar2 = (QColor *)(param_1 + 0x3c4);
    goto LAB_0001bbfc;
  case 0x8a:
    pQVar2 = (QColor *)(param_1 + 0x3d4);
    goto LAB_0001bbfc;
  case 0x8b:
    pQVar2 = (QColor *)(param_1 + 0x3e4);
    goto LAB_0001bbfc;
  case 0x8c:
    pQVar2 = (QColor *)(param_1 + 0x3f4);
    goto LAB_0001bbfc;
  case 0x8d:
    pQVar2 = (QColor *)(param_1 + 0x404);
    goto LAB_0001bbfc;
  case 0x8e:
    pQVar2 = (QColor *)(param_1 + 0x414);
    goto LAB_0001bbfc;
  case 0x8f:
    pQVar2 = (QColor *)(param_1 + 0x424);
    goto LAB_0001bbfc;
  case 0x90:
    pQVar2 = (QColor *)(param_1 + 0x434);
    goto LAB_0001bbfc;
  case 0x91:
    pQVar2 = (QColor *)(param_1 + 0x444);
    goto LAB_0001bbfc;
  case 0x92:
    pQVar2 = (QColor *)(param_1 + 0x454);
    goto LAB_0001bbfc;
  case 0x93:
    pQVar2 = (QColor *)(param_1 + 0x464);
    goto LAB_0001bbfc;
  case 0x94:
    pQVar2 = (QColor *)(param_1 + 0x474);
    goto LAB_0001bbfc;
  case 0x95:
    pQVar2 = (QColor *)(param_1 + 0x484);
    goto LAB_0001bbfc;
  case 0x96:
    pQVar2 = (QColor *)(param_1 + 0x494);
    goto LAB_0001bbfc;
  case 0x97:
    pQVar2 = (QColor *)(param_1 + 0x4a4);
    goto LAB_0001bbfc;
  case 0x98:
    pQVar2 = (QColor *)(param_1 + 0x4b4);
    goto LAB_0001bbfc;
  case 0x99:
    pQVar2 = (QColor *)(param_1 + 0x4c4);
    goto LAB_0001bbfc;
  case 0x9a:
    pQVar2 = (QColor *)(param_1 + 0x4d4);
    goto LAB_0001bbfc;
  case 0x9b:
    pQVar2 = (QColor *)(param_1 + 0x4e4);
    goto LAB_0001bbfc;
  case 0x9c:
    pQVar2 = (QColor *)(param_1 + 0x4f4);
    goto LAB_0001bbfc;
  case 0x9d:
    pQVar2 = (QColor *)(param_1 + 0x504);
LAB_0001bbfc:
    QColor::operator=((QColor *)this,pQVar2);
    return;
  }
switchD_000482b8_default:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00049500 size=148

/* settings_2571_Label_SkinName_Pixel_ambiance_6::qt_metacast(char const*) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_6::qt_metacast
          (settings_2571_Label_SkinName_Pixel_ambiance_6 *this,char *param_1)

{
  int iVar1;
  settings_2571_Label_SkinName_Pixel_ambiance_6 *psVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (settings_2571_Label_SkinName_Pixel_ambiance_6 *)0x0;
  }
  else {
    psVar2 = (settings_2571_Label_SkinName_Pixel_ambiance_6 *)
             strcmp(param_1,"settings_2571_Label_SkinName_Pixel_ambiance_6");
    if (psVar2 != (settings_2571_Label_SkinName_Pixel_ambiance_6 *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00049590;
    }
  }
  psVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00049590:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(psVar2);
}



//==== qt_metacall @ 000495a0 size=180

/* settings_2571_Label_SkinName_Pixel_ambiance_6::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_6::qt_metacall
          (settings_2571_Label_SkinName_Pixel_ambiance_6 *this,uint param_2,undefined4 param_3,
          undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x9e;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x9e;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_6 @ 0004965c size=1460

/* settings_2571_Label_SkinName_Pixel_ambiance_6::~settings_2571_Label_SkinName_Pixel_ambiance_6()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_6::~settings_2571_Label_SkinName_Pixel_ambiance_6
          (settings_2571_Label_SkinName_Pixel_ambiance_6 *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x50);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7528;
  if (iVar4 == 0) {
LAB_000496a0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x50);
      goto LAB_000496a0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x4c);
  if (*(int *)pQVar3 == 0) {
LAB_000496bc:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x4c);
      goto LAB_000496bc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x48);
  if (*(int *)pQVar3 == 0) {
LAB_000496d8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x48);
      goto LAB_000496d8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x44);
  if (*(int *)pQVar3 == 0) {
LAB_000496f4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x44);
      goto LAB_000496f4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x40);
  if (*(int *)pQVar3 == 0) {
LAB_00049710:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x40);
      goto LAB_00049710;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x3c);
  if (*(int *)pQVar3 == 0) {
LAB_0004972c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x3c);
      goto LAB_0004972c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x38);
  if (*(int *)pQVar3 == 0) {
LAB_00049748:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x38);
      goto LAB_00049748;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x34);
  if (*(int *)pQVar3 == 0) {
LAB_00049764:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x34);
      goto LAB_00049764;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x30);
  if (*(int *)pQVar3 == 0) {
LAB_00049780:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x30);
      goto LAB_00049780;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x2c);
  if (*(int *)pQVar3 == 0) {
LAB_0004979c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x2c);
      goto LAB_0004979c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x28);
  if (*(int *)pQVar3 == 0) {
LAB_000497b8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x28);
      goto LAB_000497b8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x24);
  if (*(int *)pQVar3 == 0) {
LAB_000497d4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x24);
      goto LAB_000497d4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x20);
  if (*(int *)pQVar3 == 0) {
LAB_000497f0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x20);
      goto LAB_000497f0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x1c);
  if (*(int *)pQVar3 == 0) {
LAB_0004980c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x1c);
      goto LAB_0004980c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x18);
  if (*(int *)pQVar3 == 0) {
LAB_00049828:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x18);
      goto LAB_00049828;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x14);
  if (*(int *)pQVar3 == 0) {
LAB_00049844:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_00049844;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar3 == 0) {
LAB_00049860:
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
      goto LAB_00049860;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_0004987c:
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
      goto LAB_0004987c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_000498a4;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000498a4;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000498a4:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~settings_2571_Label_SkinName_Pixel_ambiance_6 @ 00049d00 size=80

/* settings_2571_Label_SkinName_Pixel_ambiance_6::~settings_2571_Label_SkinName_Pixel_ambiance_6()
    */

void __thiscall
settings_2571_Label_SkinName_Pixel_ambiance_6::~settings_2571_Label_SkinName_Pixel_ambiance_6
          (settings_2571_Label_SkinName_Pixel_ambiance_6 *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~settings_2571_Label_SkinName_Pixel_ambiance_6(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00049d58 size=112

/* WARNING: Removing unreachable block (ram,0x00049dc4) */
/* T91_MV_Prolongation::metaObject() const */

void __thiscall T91_MV_Prolongation::metaObject(T91_MV_Prolongation *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00049dd4 size=428

/* T91_MV_Prolongation::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void T91_MV_Prolongation::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00049f88 size=148

/* T91_MV_Prolongation::qt_metacast(char const*) */

void __thiscall T91_MV_Prolongation::qt_metacast(T91_MV_Prolongation *this,char *param_1)

{
  int iVar1;
  T91_MV_Prolongation *pTVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (T91_MV_Prolongation *)0x0;
  }
  else {
    pTVar2 = (T91_MV_Prolongation *)strcmp(param_1,"T91_MV_Prolongation");
    if (pTVar2 != (T91_MV_Prolongation *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0004a018;
    }
  }
  pTVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0004a018:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pTVar2);
}



//==== qt_metacall @ 0004a028 size=180

/* T91_MV_Prolongation::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
T91_MV_Prolongation::qt_metacall
          (T91_MV_Prolongation *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~T91_MV_Prolongation @ 0004a0e4 size=168

/* T91_MV_Prolongation::~T91_MV_Prolongation() */

void __thiscall T91_MV_Prolongation::~T91_MV_Prolongation(T91_MV_Prolongation *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7588;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0004a138;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0004a138;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0004a138:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~T91_MV_Prolongation @ 0004a1a4 size=172

/* T91_MV_Prolongation::~T91_MV_Prolongation() */

void __thiscall T91_MV_Prolongation::~T91_MV_Prolongation(T91_MV_Prolongation *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e7588;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0004a1f4;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0004a1f4;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0004a1f4:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0004a268 size=112

/* WARNING: Removing unreachable block (ram,0x0004a2d4) */
/* T92_MV_Prolongation::metaObject() const */

void __thiscall T92_MV_Prolongation::metaObject(T92_MV_Prolongation *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 0004a2e4 size=428

/* T92_MV_Prolongation::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void T92_MV_Prolongation::qt_static_metacall
               (int param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  QString *this;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 1) {
    this = (QString *)*param_4;
    switch(param_3) {
    case 0:
      QString::operator=(this,(QString *)(param_1 + 8));
      return;
    case 1:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xc);
      break;
    case 2:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0xe);
      break;
    case 3:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x10);
      break;
    case 4:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x12);
      break;
    case 5:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x14);
      break;
    case 6:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x16);
      break;
    case 7:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x18);
      break;
    case 8:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1a);
      break;
    case 9:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1c);
      break;
    case 10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x1e);
      break;
    case 0xb:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x20);
      break;
    case 0xc:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x22);
      break;
    case 0xd:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x24);
      break;
    case 0xe:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x26);
      break;
    case 0xf:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x28);
      break;
    case 0x10:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2a);
      break;
    case 0x11:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2c);
      break;
    case 0x12:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x2e);
      break;
    case 0x13:
      *(undefined2 *)this = *(undefined2 *)(param_1 + 0x30);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0004a498 size=148

/* T92_MV_Prolongation::qt_metacast(char const*) */

void __thiscall T92_MV_Prolongation::qt_metacast(T92_MV_Prolongation *this,char *param_1)

{
  int iVar1;
  T92_MV_Prolongation *pTVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (T92_MV_Prolongation *)0x0;
  }
  else {
    pTVar2 = (T92_MV_Prolongation *)strcmp(param_1,"T92_MV_Prolongation");
    if (pTVar2 != (T92_MV_Prolongation *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0004a528;
    }
  }
  pTVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0004a528:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pTVar2);
}



//==== qt_metacall @ 0004a538 size=180

/* T92_MV_Prolongation::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
T92_MV_Prolongation::qt_metacall
          (T92_MV_Prolongation *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    bVar3 = 10 < param_2;
    if (param_2 != 0xb) {
      bVar3 = 1 < param_2 - 1;
    }
    if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
      qt_static_metacall(this,param_2,iVar2,param_4);
      iVar2 = iVar2 + -0x14;
    }
    else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
            ((param_2 == 7 || (param_2 == 8)))) {
      iVar2 = iVar2 + -0x14;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~T92_MV_Prolongation @ 0004a5f4 size=168

/* T92_MV_Prolongation::~T92_MV_Prolongation() */

void __thiscall T92_MV_Prolongation::~T92_MV_Prolongation(T92_MV_Prolongation *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e75e8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0004a648;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0004a648;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0004a648:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~T92_MV_Prolongation @ 0004a6b4 size=172

/* T92_MV_Prolongation::~T92_MV_Prolongation() */

void __thiscall T92_MV_Prolongation::~T92_MV_Prolongation(T92_MV_Prolongation *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_003e75e8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0004a704;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0004a704;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0004a704:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== _fini @ 0004a778 size=8

void _fini(void)

{
  return;
}



