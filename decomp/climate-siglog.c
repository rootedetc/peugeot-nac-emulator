//==== FUN_0003eb44 @ 0003eb44 size=1704 (refs string at 000a4a20)

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0003eb44(CMonozoneModeDisplayLogic *param_1,int *param_2)

{
  bool bVar1;
  QTextStream *pQVar2;
  int *piVar3;
  uint uVar4;
  int *piVar5;
  int iVar6;
  uint uVar7;
  int iVar8;
  QTextStream *local_4c;
  QArrayData *local_48;
  QArrayData *local_44;
  undefined4 local_40;
  undefined4 local_3c;
  char *local_38;
  char *local_34;
  undefined4 local_30;
  int local_2c;
  
  iVar8 = *(int *)(param_1 + 0x14);
  iVar6 = *(int *)(iVar8 + 8);
  local_2c = _DAT_350711b4;
  if (*(int *)(iVar8 + 0xc) - iVar6 < 1) {
LAB_0003ebb0:
    iVar6 = -1;
  }
  else {
    piVar3 = (int *)(iVar8 + iVar6 * 4 + 0x10);
    do {
      piVar5 = piVar3;
      if ((int *)(iVar8 + (*(int *)(iVar8 + 0xc) + 4) * 4) == piVar5) goto LAB_0003ebb0;
      piVar3 = piVar5 + 1;
    } while (*piVar5 != 0x284);
    iVar6 = (int)piVar5 - (iVar8 + (iVar6 + 4) * 4) >> 2;
  }
  iVar6 = *(int *)(*(int *)(*param_2 + (iVar6 + *(int *)(*param_2 + 8) + 4) * 4) + 8);
  uVar7 = (uint)*(byte *)(iVar6 + (*(int *)(iVar6 + 8) + 4) * 4);
  local_30 = Context::operator()((Context *)&climateContext);
  local_34 = 
  "void CMonozoneModeDisplayLogic::processDatLiMonozoneModeDisplay(com::contiautomotive::sensor::TSignalList)"
  ;
  local_38 = "Src/MonozoneModeDisplayLogic.cpp";
  local_40 = 2;
  local_3c = 0xffffff85;
  QMessageLogger::debug();
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_48,0xa47dc);
  QTextStream::operator<<(pQVar2,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_0003ec60:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar6 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_0003ec60;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_44,0xa4a20);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_0003ecb0:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar6 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_0003ecb0;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QTextStream::operator<<(local_4c,uVar7);
  if (local_4c[0x14] == (QTextStream)0x0) {
    QDebug::~QDebug((QDebug *)&local_4c);
    if (1 < uVar7) goto LAB_0003ecf4;
LAB_0003eea0:
    uVar4 = FUN_0004007c(*(undefined4 *)(param_1 + 8));
    if (uVar7 != uVar4) {
      FUN_000402c4(*(undefined4 *)(param_1 + 8),uVar7);
      local_30 = Context::operator()((Context *)&climateContext);
      local_40 = 2;
      local_34 = 
      "void CMonozoneModeDisplayLogic::processDatLiMonozoneModeDisplay(com::contiautomotive::sensor::TSignalList)"
      ;
      local_38 = "Src/MonozoneModeDisplayLogic.cpp";
      local_3c = 0xffffff85;
      QMessageLogger::debug();
      pQVar2 = local_4c;
      QString::fromUtf8_helper((char *)&local_48,0xa47dc);
      QTextStream::operator<<(pQVar2,(QString *)&local_48);
      if (*(int *)local_48 == 0) {
LAB_0003ef30:
        QArrayData::deallocate(local_48,2,4);
      }
      else if (*(int *)local_48 != -1) {
        do {
          iVar6 = *(int *)local_48;
          bVar1 = (bool)hasExclusiveAccess(local_48);
        } while (!bVar1);
        *(int *)local_48 = iVar6 + -1;
        if (iVar6 + -1 == 0) goto LAB_0003ef30;
      }
      if (local_4c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_4c,' ');
      }
      pQVar2 = local_4c;
      QString::fromUtf8_helper((char *)&local_44,0xa4a50);
      QTextStream::operator<<(pQVar2,(QString *)&local_44);
      if (*(int *)local_44 == 0) {
LAB_0003ef7c:
        QArrayData::deallocate(local_44,2,4);
      }
      else if (*(int *)local_44 != -1) {
        do {
          iVar6 = *(int *)local_44;
          bVar1 = (bool)hasExclusiveAccess(local_44);
        } while (!bVar1);
        *(int *)local_44 = iVar6 + -1;
        if (iVar6 + -1 == 0) goto LAB_0003ef7c;
      }
      if (local_4c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_4c,' ');
      }
      QDebug::~QDebug((QDebug *)&local_4c);
      CMonozoneModeDisplayLogic::sgnMonozoneStateChangeNotification(param_1);
      goto LAB_0003edd8;
    }
    local_30 = Context::operator()((Context *)&climateContext);
    local_34 = 
    "void CMonozoneModeDisplayLogic::processDatLiMonozoneModeDisplay(com::contiautomotive::sensor::TSignalList)"
    ;
    local_38 = "Src/MonozoneModeDisplayLogic.cpp";
    local_40 = 2;
    local_3c = 0x80;
    QMessageLogger::debug();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa47dc);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0003f198:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar6 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0003f198;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa4a78);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0003f0f4:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar6 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0003f0f4;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
  }
  else {
    QTextStream::operator<<(local_4c,' ');
    QDebug::~QDebug((QDebug *)&local_4c);
    if (uVar7 < 2) goto LAB_0003eea0;
LAB_0003ecf4:
    local_30 = Context::operator()((Context *)&climateContext);
    local_40 = 2;
    local_34 = 
    "void CMonozoneModeDisplayLogic::processDatLiMonozoneModeDisplay(com::contiautomotive::sensor::TSignalList)"
    ;
    local_38 = "Src/MonozoneModeDisplayLogic.cpp";
    local_3c = 0x85;
    QMessageLogger::warning();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa47dc);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0003ed68:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar6 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0003ed68;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa4a9c);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0003edb4:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar6 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0003edb4;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
  }
  QDebug::~QDebug((QDebug *)&local_4c);
LAB_0003edd8:
  if (local_2c != _DAT_350711b4) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0004e2ac @ 0004e2ac size=1928 (refs string at 000a6704)

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0004e2ac(CTypingModesDisplayLogic *param_1,int *param_2)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *pQVar3;
  int *piVar4;
  uint uVar5;
  int *piVar6;
  int iVar7;
  uint uVar8;
  int iVar9;
  QTextStream *local_4c;
  QTextStream *local_48;
  QArrayData *local_44;
  undefined4 local_40;
  undefined4 local_3c;
  char *local_38;
  char *local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = _DAT_350711b4;
  local_30 = Context::operator()((Context *)&climateContext);
  local_38 = "Src/TypingModesDisplayLogic.cpp";
  local_40 = 2;
  local_34 = 
  "void CTypingModesDisplayLogic::processDatLiTypingModesDisplay(com::contiautomotive::sensor::TSignalList)"
  ;
  local_3c = 0x73;
  QMessageLogger::debug();
  pQVar3 = local_48;
  QString::fromUtf8_helper((char *)&local_44,0xa6494);
  QTextStream::operator<<(pQVar3,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_0004e360:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar7 = *(int *)local_44;
      bVar2 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar2);
    *(int *)local_44 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_0004e360;
  }
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  iVar9 = *(int *)(param_1 + 0x14);
  iVar7 = *(int *)(iVar9 + 8);
  if (*(int *)(iVar9 + 0xc) - iVar7 < 1) {
LAB_0004e3d0:
    iVar7 = -1;
  }
  else {
    piVar4 = (int *)(iVar9 + iVar7 * 4 + 0x10);
    do {
      piVar6 = piVar4;
      if ((int *)(iVar9 + (*(int *)(iVar9 + 0xc) + 4) * 4) == piVar6) goto LAB_0004e3d0;
      piVar4 = piVar6 + 1;
    } while (*piVar6 != 0x282);
    iVar7 = (int)piVar6 - (iVar9 + (iVar7 + 4) * 4) >> 2;
  }
  iVar7 = *(int *)(*(int *)(*param_2 + (iVar7 + *(int *)(*param_2 + 8) + 4) * 4) + 8);
  uVar8 = (uint)*(byte *)(iVar7 + (*(int *)(iVar7 + 8) + 4) * 4);
  local_30 = Context::operator()((Context *)&climateContext);
  local_34 = 
  "void CTypingModesDisplayLogic::processDatLiTypingModesDisplay(com::contiautomotive::sensor::TSignalList)"
  ;
  local_38 = "Src/TypingModesDisplayLogic.cpp";
  local_40 = 2;
  local_3c = 0xffffff85;
  QMessageLogger::debug();
  pQVar3 = local_4c;
  QString::fromUtf8_helper((char *)&local_48,0xa6494);
  QTextStream::operator<<(pQVar3,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_0004e470:
    QArrayData::deallocate((QArrayData *)local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar7 = *(int *)local_48;
      bVar2 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar2);
    *(int *)local_48 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_0004e470;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar3 = local_4c;
  QString::fromUtf8_helper((char *)&local_44,0xa6704);
  QTextStream::operator<<(pQVar3,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_0004e4bc:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar7 = *(int *)local_44;
      bVar2 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar2);
    *(int *)local_44 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_0004e4bc;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QTextStream::operator<<(local_4c,uVar8);
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_4c);
  if (uVar8 < 4) {
    uVar5 = FUN_0004fa10(*(undefined4 *)(param_1 + 8));
    if (uVar8 != uVar5) {
      FUN_0004fc58(*(undefined4 *)(param_1 + 8),uVar8);
      local_30 = Context::operator()((Context *)&climateContext);
      local_3c = 0xffffff85;
      local_34 = 
      "void CTypingModesDisplayLogic::processDatLiTypingModesDisplay(com::contiautomotive::sensor::TSignalList)"
      ;
      local_38 = "Src/TypingModesDisplayLogic.cpp";
      local_40 = 2;
      QMessageLogger::debug();
      pQVar3 = local_4c;
      QString::fromUtf8_helper((char *)&local_48,0xa6494);
      QTextStream::operator<<(pQVar3,(QString *)&local_48);
      if (*(int *)local_48 == 0) {
LAB_0004e854:
        QArrayData::deallocate((QArrayData *)local_48,2,4);
        QVar1 = local_4c[0x14];
      }
      else {
        if (*(int *)local_48 != -1) {
          do {
            iVar7 = *(int *)local_48;
            bVar2 = (bool)hasExclusiveAccess(local_48);
          } while (!bVar2);
          *(int *)local_48 = iVar7 + -1;
          if (iVar7 + -1 == 0) goto LAB_0004e854;
        }
        QVar1 = local_4c[0x14];
      }
      if (QVar1 != (QTextStream)0x0) {
        QTextStream::operator<<(local_4c,' ');
      }
      pQVar3 = local_4c;
      QString::fromUtf8_helper((char *)&local_44,0xa6730);
      QTextStream::operator<<(pQVar3,(QString *)&local_44);
      if (*(int *)local_44 == 0) {
LAB_0004e5f4:
        QArrayData::deallocate(local_44,2,4);
      }
      else if (*(int *)local_44 != -1) {
        do {
          iVar7 = *(int *)local_44;
          bVar2 = (bool)hasExclusiveAccess(local_44);
        } while (!bVar2);
        *(int *)local_44 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_0004e5f4;
      }
      if (local_4c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_4c,' ');
      }
      QDebug::~QDebug((QDebug *)&local_4c);
      CTypingModesDisplayLogic::sgnClimTypingModesDisplayNotification(param_1);
      goto LAB_0004e734;
    }
    local_30 = Context::operator()((Context *)&climateContext);
    local_34 = 
    "void CTypingModesDisplayLogic::processDatLiTypingModesDisplay(com::contiautomotive::sensor::TSignalList)"
    ;
    local_38 = "Src/TypingModesDisplayLogic.cpp";
    local_40 = 2;
    local_3c = 0x89;
    QMessageLogger::debug();
    pQVar3 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa6494);
    QTextStream::operator<<(pQVar3,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0004e8f8:
      QArrayData::deallocate((QArrayData *)local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar7 = *(int *)local_48;
        bVar2 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar2);
      *(int *)local_48 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0004e8f8;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar3 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa6764);
    QTextStream::operator<<(pQVar3,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0004e944:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar7 = *(int *)local_44;
        bVar2 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar2);
      *(int *)local_44 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0004e944;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
  }
  else {
    local_30 = Context::operator()((Context *)&climateContext);
    local_40 = 2;
    local_34 = 
    "void CTypingModesDisplayLogic::processDatLiTypingModesDisplay(com::contiautomotive::sensor::TSignalList)"
    ;
    local_38 = "Src/TypingModesDisplayLogic.cpp";
    local_3c = 0x8e;
    QMessageLogger::warning();
    pQVar3 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa6494);
    QTextStream::operator<<(pQVar3,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0004e6c4:
      QArrayData::deallocate((QArrayData *)local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar7 = *(int *)local_48;
        bVar2 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar2);
      *(int *)local_48 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0004e6c4;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar3 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa677c);
    QTextStream::operator<<(pQVar3,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0004e710:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar7 = *(int *)local_44;
        bVar2 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar2);
      *(int *)local_44 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0004e710;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
  }
  QDebug::~QDebug((QDebug *)&local_4c);
LAB_0004e734:
  if (local_2c != _DAT_350711b4) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_00052abc @ 00052abc size=1540 (refs string at 000a7218)

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00052abc(int param_1,int *param_2)

{
  bool bVar1;
  QTextStream *pQVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  uint local_50;
  QTextStream *local_4c;
  QTextStream *local_48;
  QArrayData *local_44;
  undefined4 local_40;
  undefined4 local_3c;
  char *local_38;
  char *local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = _DAT_350711b4;
  local_30 = Context::operator()((Context *)&climateContext);
  local_34 = 
  "void CClimateFunctionLogic::processDatLiClimHeatWindscreenInfo(com::contiautomotive::sensor::TSignalList&)"
  ;
  local_40 = 2;
  local_38 = "Src/ClimateFunctionLogic.cpp";
  local_3c = 0x1a1;
  QMessageLogger::debug();
  pQVar2 = local_48;
  QString::fromUtf8_helper((char *)&local_44,0xa6d60);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_00052b6c:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar5 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00052b6c;
  }
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  local_50 = 2;
  if (*(int *)(param_1 + 0x24) != 1) {
    local_30 = Context::operator()((Context *)&climateContext);
    local_40 = 2;
    local_34 = 
    "void CClimateFunctionLogic::processDatLiClimHeatWindscreenInfo(com::contiautomotive::sensor::TSignalList&)"
    ;
    local_38 = "Src/ClimateFunctionLogic.cpp";
    local_3c = 0x1c3;
    QMessageLogger::debug();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa6d60);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_00052c18:
      QArrayData::deallocate((QArrayData *)local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar5 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_00052c18;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa7260);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_00052c64:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar5 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_00052c64;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    QDebug::~QDebug((QDebug *)&local_4c);
    goto LAB_00052c88;
  }
  local_40 = 0x2e5;
  iVar5 = FUN_0003cd78(param_1 + 0x14,&local_40,0);
  iVar3 = *param_2;
  if ((iVar5 < *(int *)(iVar3 + 0xc) - *(int *)(iVar3 + 8)) && (-1 < iVar5)) {
    iVar5 = *(int *)(*(int *)(iVar3 + (iVar5 + *(int *)(iVar3 + 8) + 4) * 4) + 8);
    uVar4 = 2;
    if (*(int *)(iVar5 + 0xc) - *(int *)(iVar5 + 8) == 1) {
      local_50 = (uint)*(byte *)(iVar5 + (*(int *)(iVar5 + 8) + 4) * 4);
      local_30 = Context::operator()((Context *)&climateContext);
      local_40 = 2;
      local_38 = "Src/ClimateFunctionLogic.cpp";
      local_34 = 
      "void CClimateFunctionLogic::processDatLiClimHeatWindscreenInfo(com::contiautomotive::sensor::TSignalList&)"
      ;
      local_3c = 0xffffff85;
      QMessageLogger::debug();
      pQVar2 = local_4c;
      QString::fromUtf8_helper((char *)&local_48,0xa6d60);
      QTextStream::operator<<(pQVar2,(QString *)&local_48);
      if (*(int *)local_48 == 0) {
LAB_00052fb4:
        QArrayData::deallocate((QArrayData *)local_48,2,4);
      }
      else if (*(int *)local_48 != -1) {
        do {
          iVar5 = *(int *)local_48;
          bVar1 = (bool)hasExclusiveAccess(local_48);
        } while (!bVar1);
        *(int *)local_48 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_00052fb4;
      }
      if (local_4c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_4c,' ');
      }
      pQVar2 = local_4c;
      QString::fromUtf8_helper((char *)&local_44,0xa7218);
      QTextStream::operator<<(pQVar2,(QString *)&local_44);
      if (*(int *)local_44 == 0) {
LAB_00053000:
        QArrayData::deallocate(local_44,2,4);
      }
      else if (*(int *)local_44 != -1) {
        do {
          iVar5 = *(int *)local_44;
          bVar1 = (bool)hasExclusiveAccess(local_44);
        } while (!bVar1);
        *(int *)local_44 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_00053000;
      }
      if (local_4c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_4c,' ');
      }
      QTextStream::operator<<(local_4c,local_50);
      if (local_4c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_4c,' ');
      }
      goto LAB_00052ec4;
    }
  }
  else {
    local_30 = Context::operator()((Context *)&climateContext);
    local_40 = 2;
    local_34 = 
    "void CClimateFunctionLogic::processDatLiClimHeatWindscreenInfo(com::contiautomotive::sensor::TSignalList&)"
    ;
    local_38 = "Src/ClimateFunctionLogic.cpp";
    local_3c = 0x1b4;
    QMessageLogger::debug();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa6d60);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_00052ed8:
      QArrayData::deallocate((QArrayData *)local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar5 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_00052ed8;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa724c);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_00052ea8:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar5 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_00052ea8;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
LAB_00052ec4:
    QDebug::~QDebug((QDebug *)&local_4c);
    uVar4 = local_50;
  }
  if (*(uint *)(*(int *)(param_1 + 8) + 0x10) != uVar4) {
    FUN_00052540(param_1,&local_50);
  }
LAB_00052c88:
  if (local_2c != _DAT_350711b4) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0005339c @ 0005339c size=3308 (refs string at 000a7308)

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0005339c(CClimateFunctionLogic *param_1,int *param_2)

{
  bool bVar1;
  QTextStream *pQVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  QTextStream *local_50;
  QTextStream *local_4c;
  QArrayData *local_48;
  QArrayData *local_44;
  int local_40 [2];
  char *local_38;
  char *local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = _DAT_350711b4;
  local_30 = Context::operator()((Context *)&climateContext);
  local_38 = "Src/ClimateFunctionLogic.cpp";
  local_34 = 
  "void CClimateFunctionLogic::getSignalsForEnergySaverScreen(com::contiautomotive::sensor::TSignalList&)"
  ;
  local_40[0] = 2;
  local_40[1] = 0xffffff85;
  QMessageLogger::debug();
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_48,0xa6e30);
  QTextStream::operator<<(pQVar2,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_00053454:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar6 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00053454;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_44,0xa72bc);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_000534a4:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar6 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_000534a4;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_4c);
  SensorFwkServiceProxy::getSignals((QList *)local_40);
  iVar6 = *param_2;
  *param_2 = local_40[0];
  local_40[0] = iVar6;
  QList<com::contiautomotive::sensor::SSignal>::~QList
            ((QList<com::contiautomotive::sensor::SSignal> *)local_40);
  if (*(int *)(*param_2 + 0xc) - *(int *)(*param_2 + 8) !=
      *(int *)(*(int *)(param_1 + 0x18) + 0xc) - *(int *)(*(int *)(param_1 + 0x18) + 8))
  goto LAB_0005351c;
  local_40[0] = 0x28a;
  iVar6 = FUN_0003cd78(param_1 + 0x18,(QList *)local_40,0);
  local_30 = Context::operator()((Context *)&climateContext);
  local_40[0] = 2;
  local_34 = 
  "void CClimateFunctionLogic::getSignalsForEnergySaverScreen(com::contiautomotive::sensor::TSignalList&)"
  ;
  local_38 = "Src/ClimateFunctionLogic.cpp";
  local_40[1] = 0xffffff85;
  QMessageLogger::debug();
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_48,0xa6e30);
  QTextStream::operator<<(pQVar2,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_00053640:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00053640;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_44,0xa72dc);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_0005368c:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0005368c;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QTextStream::operator<<(local_4c,iVar6);
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_4c);
  iVar3 = *param_2;
  iVar4 = *(int *)(iVar3 + 8);
  iVar7 = *(int *)(iVar3 + 0xc) - iVar4;
  if ((iVar6 < iVar7) && (-1 < iVar6)) {
    iVar6 = *(int *)(*(int *)(iVar3 + (iVar6 + iVar4 + 4) * 4) + 8);
    if (*(int *)(iVar6 + 0xc) - *(int *)(iVar6 + 8) == 1) {
      uVar5 = (uint)*(byte *)(iVar6 + (*(int *)(iVar6 + 8) + 4) * 4);
      local_30 = Context::operator()((Context *)&climateContext);
      local_34 = 
      "void CClimateFunctionLogic::getSignalsForEnergySaverScreen(com::contiautomotive::sensor::TSignalList&)"
      ;
      local_38 = "Src/ClimateFunctionLogic.cpp";
      local_40[0] = 2;
      local_40[1] = 0xffffff85;
      QMessageLogger::debug();
      pQVar2 = local_50;
      QString::fromUtf8_helper((char *)&local_4c,0xa6e30);
      QTextStream::operator<<(pQVar2,(QString *)&local_4c);
      if (*(int *)local_4c == 0) {
LAB_00053d88:
        QArrayData::deallocate((QArrayData *)local_4c,2,4);
      }
      else if (*(int *)local_4c != -1) {
        do {
          iVar6 = *(int *)local_4c;
          bVar1 = (bool)hasExclusiveAccess(local_4c);
        } while (!bVar1);
        *(int *)local_4c = iVar6 + -1;
        if (iVar6 + -1 == 0) goto LAB_00053d88;
      }
      if (local_50[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_50,' ');
      }
      pQVar2 = local_50;
      QString::fromUtf8_helper((char *)&local_48,0xa72f8);
      QTextStream::operator<<(pQVar2,(QString *)&local_48);
      if (*(int *)local_48 == 0) {
LAB_00053dd4:
        QArrayData::deallocate(local_48,2,4);
      }
      else if (*(int *)local_48 != -1) {
        do {
          iVar6 = *(int *)local_48;
          bVar1 = (bool)hasExclusiveAccess(local_48);
        } while (!bVar1);
        *(int *)local_48 = iVar6 + -1;
        if (iVar6 + -1 == 0) goto LAB_00053dd4;
      }
      if (local_50[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_50,' ');
      }
      QTextStream::operator<<(local_50,0x28a);
      if (local_50[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_50,' ');
      }
      pQVar2 = local_50;
      QString::fromUtf8_helper((char *)&local_44,0xa5dcc);
      QTextStream::operator<<(pQVar2,(QString *)&local_44);
      if (*(int *)local_44 == 0) {
LAB_00053e38:
        QArrayData::deallocate(local_44,2,4);
      }
      else if (*(int *)local_44 != -1) {
        do {
          iVar6 = *(int *)local_44;
          bVar1 = (bool)hasExclusiveAccess(local_44);
        } while (!bVar1);
        *(int *)local_44 = iVar6 + -1;
        if (iVar6 + -1 == 0) goto LAB_00053e38;
      }
      if (local_50[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_50,' ');
      }
      QTextStream::operator<<(local_50,uVar5);
      if (local_50[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_50,' ');
      }
      QDebug::~QDebug((QDebug *)&local_50);
      if (uVar5 == *(uint *)(*(int *)(param_1 + 8) + 0x20)) {
        iVar3 = *param_2;
        iVar4 = *(int *)(iVar3 + 8);
        iVar7 = *(int *)(iVar3 + 0xc) - iVar4;
      }
      else {
        iVar3 = *param_2;
        iVar7 = *(int *)(iVar3 + 0xc);
        *(uint *)(*(int *)(param_1 + 8) + 0x20) = uVar5;
        iVar4 = *(int *)(iVar3 + 8);
        iVar7 = iVar7 - iVar4;
      }
    }
  }
  local_40[0] = 0x28d;
  iVar6 = FUN_0003cd78(param_1 + 0x18,(QList *)local_40,0);
  if ((iVar6 < iVar7) && (-1 < iVar6)) {
    iVar6 = *(int *)(*(int *)(iVar3 + (iVar6 + iVar4 + 4) * 4) + 8);
    if (*(int *)(iVar6 + 0xc) - *(int *)(iVar6 + 8) == 1) {
      uVar5 = (uint)*(byte *)(iVar6 + (*(int *)(iVar6 + 8) + 4) * 4);
      local_30 = Context::operator()((Context *)&climateContext);
      local_40[0] = 2;
      local_34 = 
      "void CClimateFunctionLogic::getSignalsForEnergySaverScreen(com::contiautomotive::sensor::TSignalList&)"
      ;
      local_38 = "Src/ClimateFunctionLogic.cpp";
      local_40[1] = 0xffffff85;
      QMessageLogger::debug();
      pQVar2 = local_4c;
      QString::fromUtf8_helper((char *)&local_48,0xa6e30);
      QTextStream::operator<<(pQVar2,(QString *)&local_48);
      if (*(int *)local_48 == 0) {
LAB_00053c74:
        QArrayData::deallocate(local_48,2,4);
      }
      else if (*(int *)local_48 != -1) {
        do {
          iVar6 = *(int *)local_48;
          bVar1 = (bool)hasExclusiveAccess(local_48);
        } while (!bVar1);
        *(int *)local_48 = iVar6 + -1;
        if (iVar6 + -1 == 0) goto LAB_00053c74;
      }
      if (local_4c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_4c,' ');
      }
      pQVar2 = local_4c;
      QString::fromUtf8_helper((char *)&local_44,0xa7308);
      QTextStream::operator<<(pQVar2,(QString *)&local_44);
      if (*(int *)local_44 == 0) {
LAB_00053cc0:
        QArrayData::deallocate(local_44,2,4);
      }
      else if (*(int *)local_44 != -1) {
        do {
          iVar6 = *(int *)local_44;
          bVar1 = (bool)hasExclusiveAccess(local_44);
        } while (!bVar1);
        *(int *)local_44 = iVar6 + -1;
        if (iVar6 + -1 == 0) goto LAB_00053cc0;
      }
      if (local_4c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_4c,' ');
      }
      QTextStream::operator<<(local_4c,uVar5);
      if (local_4c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_4c,' ');
      }
      QDebug::~QDebug((QDebug *)&local_4c);
    }
    else {
      uVar5 = 0;
    }
  }
  else {
    local_30 = Context::operator()((Context *)&climateContext);
    local_34 = 
    "void CClimateFunctionLogic::getSignalsForEnergySaverScreen(com::contiautomotive::sensor::TSignalList&)"
    ;
    local_38 = "Src/ClimateFunctionLogic.cpp";
    local_40[0] = 2;
    local_40[1] = 0x16d;
    QMessageLogger::debug();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa6e30);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_00053a58:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar6 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00053a58;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa724c);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0005398c:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar6 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0005398c;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    uVar5 = 0;
    QDebug::~QDebug((QDebug *)&local_4c);
  }
  iVar6 = *(int *)(param_1 + 8);
  if (*(int *)(iVar6 + 0x20) == 1) {
    *(undefined4 *)(iVar6 + 0x14) = 0;
    *(undefined4 *)(iVar6 + 0xc) = 0;
    local_30 = Context::operator()((Context *)&climateContext);
    local_40[0] = 2;
    local_38 = "Src/ClimateFunctionLogic.cpp";
    local_40[1] = 0xffffff85;
    local_34 = 
    "void CClimateFunctionLogic::getSignalsForEnergySaverScreen(com::contiautomotive::sensor::TSignalList&)"
    ;
    QMessageLogger::debug();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa6e30);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_00053b80:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar6 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00053b80;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa7360);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_00053bcc:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar6 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00053bcc;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
  }
  else {
    if (uVar5 == *(uint *)(iVar6 + 0x14)) goto LAB_0005351c;
    *(uint *)(iVar6 + 0x14) = uVar5;
    if ((uVar5 == 0) || (uVar5 == 1)) {
      *(uint *)(iVar6 + 0xc) = uVar5;
    }
    local_30 = Context::operator()((Context *)&climateContext);
    local_34 = 
    "void CClimateFunctionLogic::getSignalsForEnergySaverScreen(com::contiautomotive::sensor::TSignalList&)"
    ;
    local_38 = "Src/ClimateFunctionLogic.cpp";
    local_40[0] = 2;
    local_40[1] = 0xffffff85;
    QMessageLogger::debug();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa6e30);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_00053a44:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar6 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00053a44;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa7340);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0005387c:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar6 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0005387c;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
  }
  QDebug::~QDebug((QDebug *)&local_4c);
  CClimateFunctionLogic::sgnEnergySaverState(param_1);
LAB_0005351c:
  if (local_2c != _DAT_350711b4) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0005ef04 @ 0005ef04 size=1604 (refs string at 000a8880)

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0005ef04(int param_1,int *param_2)

{
  bool bVar1;
  QTextStream *pQVar2;
  int *piVar3;
  uint uVar4;
  int *piVar5;
  int iVar6;
  int iVar7;
  uint uVar8;
  int iVar9;
  QTextStream *local_4c;
  QTextStream *local_48;
  QArrayData *local_44;
  undefined4 local_40;
  undefined4 local_3c;
  char *local_38;
  char *local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = _DAT_350711b4;
  local_30 = Context::operator()((Context *)&climateContext);
  local_38 = "Src/ClimateRearFunctionLogic.cpp";
  local_40 = 2;
  local_34 = 
  "void CClimateRearFunctionLogic::processRearFunctionNotifications(com::contiautomotive::sensor::TSignalList)"
  ;
  local_3c = 0x94;
  QMessageLogger::debug();
  pQVar2 = local_48;
  QString::fromUtf8_helper((char *)&local_44,0xa8474);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_0005efb8:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar6 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_0005efb8;
  }
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  iVar9 = *(int *)(param_1 + 0x14);
  iVar6 = *(int *)(iVar9 + 8);
  if (*(int *)(iVar9 + 0xc) - iVar6 < 1) {
LAB_0005f028:
    local_30 = Context::operator()((Context *)&climateContext);
    local_3c = 0xb1;
    local_34 = 
    "void CClimateRearFunctionLogic::processRearFunctionNotifications(com::contiautomotive::sensor::TSignalList)"
    ;
    local_38 = "Src/ClimateRearFunctionLogic.cpp";
    local_40 = 2;
    QMessageLogger::warning();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa8474);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0005f0a0:
      QArrayData::deallocate((QArrayData *)local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar6 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0005f0a0;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa88d4);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0005f0ec:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar6 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0005f0ec;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
  }
  else {
    piVar3 = (int *)(iVar9 + iVar6 * 4 + 0x10);
    do {
      piVar5 = piVar3;
      if ((int *)(iVar9 + (*(int *)(iVar9 + 0xc) + 4) * 4) == piVar5) goto LAB_0005f028;
      piVar3 = piVar5 + 1;
    } while (*piVar5 != 0x293);
    iVar7 = *param_2;
    iVar6 = (int)piVar5 - (iVar9 + (iVar6 + 4) * 4) >> 2;
    if ((*(int *)(iVar7 + 0xc) - *(int *)(iVar7 + 8) <= iVar6) || (iVar6 < 0)) goto LAB_0005f028;
    iVar6 = *(int *)(*(int *)(iVar7 + (iVar6 + *(int *)(iVar7 + 8) + 4) * 4) + 8);
    uVar8 = (uint)*(byte *)(iVar6 + (*(int *)(iVar6 + 8) + 4) * 4);
    local_30 = Context::operator()((Context *)&climateContext);
    local_40 = 2;
    local_34 = 
    "void CClimateRearFunctionLogic::processRearFunctionNotifications(com::contiautomotive::sensor::TSignalList)"
    ;
    local_38 = "Src/ClimateRearFunctionLogic.cpp";
    local_3c = 0xffffff85;
    QMessageLogger::debug();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa8474);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0005f248:
      QArrayData::deallocate((QArrayData *)local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar6 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0005f248;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa8880);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0005f294:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar6 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0005f294;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    QTextStream::operator<<(local_4c,uVar8);
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    QDebug::~QDebug((QDebug *)&local_4c);
    uVar4 = FUN_00061b40(*(undefined4 *)(param_1 + 8),0x151);
    if (uVar8 != uVar4) {
      FUN_00061f44(*(undefined4 *)(param_1 + 8),0x151,uVar8);
      FUN_0005e440(param_1,uVar8);
      FUN_0005e99c(param_1,uVar8);
      goto LAB_0005f110;
    }
    local_30 = Context::operator()((Context *)&climateContext);
    local_3c = 0xac;
    local_34 = 
    "void CClimateRearFunctionLogic::processRearFunctionNotifications(com::contiautomotive::sensor::TSignalList)"
    ;
    local_38 = "Src/ClimateRearFunctionLogic.cpp";
    local_40 = 2;
    QMessageLogger::debug();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0xa8474);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0005f464:
      QArrayData::deallocate((QArrayData *)local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar6 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0005f464;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0xa88ac);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0005f4b0:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar6 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0005f4b0;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
  }
  QDebug::~QDebug((QDebug *)&local_4c);
LAB_0005f110:
  if (local_2c != _DAT_350711b4) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



