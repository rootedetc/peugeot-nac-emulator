//==== pclInitLibrary @ 35623d1c size=1600

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclInitLibrary(char *param_1,int param_2)

{
  int iVar1;
  int iVar2;
  char *__nptr;
  char *pcVar3;
  undefined1 auStack_840 [2076];
  
  if (param_1 == (char *)0x0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"pclInitLibrary: Invalid argument.");
      dlt_user_log_write_finish(auStack_840);
    }
    return -0x3eb;
  }
  iVar1 = pclLockOpMutex();
  if (iVar1 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar1;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar1;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (iVar2 < 1) {
      return iVar1;
    }
    dlt_user_log_write_string(auStack_840,"pclInitLibrary: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_840);
    return iVar1;
  }
  if (_DAT_6ac9a598 == 0) {
    dlt_register_context
              ((undefined *)0x6ac9b1f8,&DAT_35638324,
               "Context for persistence client library logging");
    strncpy((undefined *)0x6ac9a5a0,param_1,0x40);
    DAT_6ac9a5df = 0;
    iVar2 = check_if_rct_exists_for_app(param_1);
    if (iVar2 == 0) {
LAB_35623df0:
      DAT_3564146c = param_2;
      if (_DAT_6ac9b200 != (char *)0x0) {
LAB_35623e04:
        DAT_3564146c = param_2;
        if ('\x03' < *_DAT_6ac9b200) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"pclInitLibrary => Application:");
            dlt_user_log_write_string(auStack_840,param_1);
            dlt_user_log_write_string(auStack_840,"Shutdown Mode:");
            dlt_user_log_write_int(auStack_840,param_2);
            dlt_user_log_write_string(auStack_840,"Init Counter:");
            dlt_user_log_write_int(auStack_840,_DAT_6ac9a598);
            dlt_user_log_write_string(auStack_840,"PCL Library Version:");
            dlt_user_log_write_string(auStack_840,"7.3.10");
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
    }
    else {
      if (_DAT_6ac9b200 != (char *)0x0) {
        if ('\x02' < *_DAT_6ac9b200) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"The RCT is NOT available for application: ");
            dlt_user_log_write_string(auStack_840,param_1);
            dlt_user_log_write_finish(auStack_840);
          }
          goto LAB_35623df0;
        }
        goto LAB_35623e04;
      }
      DAT_3564146c = param_2;
    }
    __nptr = getenv("PERS_MAX_KEY_VAL_DATA_SIZE");
    pcVar3 = getenv("PERS_BLACKLIST_PATH");
    if (__nptr != (char *)0x0) {
      _DAT_6ac82868 = strtol(__nptr,(char **)0x0,10);
    }
    if (pcVar3 == (char *)0x0) {
      pcVar3 = "/etc/pclBackupBlacklist.txt";
    }
    iVar2 = readBlacklistConfigFile(pcVar3);
    if (((iVar2 == -1) && (_DAT_6ac9b200 != (char *)0x0)) &&
       (('\x02' < *_DAT_6ac9b200 &&
        (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3), 0 < iVar2)))) {
      dlt_user_log_write_string(auStack_840,"pclInitLibrary -> failed to access blacklist:");
      dlt_user_log_write_string(auStack_840,pcVar3);
      dlt_user_log_write_finish(auStack_840);
    }
    iVar2 = pers_admin_service_init_ipc();
    if (iVar2 == 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4), 0 < iVar2)) {
        dlt_user_log_write_string
                  (auStack_840,"pclInitLibrary => Successfully established IPC protocol for PCL.");
        dlt_user_log_write_finish(auStack_840);
      }
      if (param_2 == 0) goto LAB_35623ec8;
      iVar2 = pthread_create(&DAT_35641470,(pthread_attr_t *)0x0,(__start_routine *)&DAT_35623bd8,
                             (void *)0x0);
      if (iVar2 != 0) {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
           (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar1)) {
          dlt_user_log_write_string
                    (auStack_840,
                     "pclInitLibrary => Failed to create thread to register as shutdown client.");
          dlt_user_log_write_finish(auStack_840);
        }
        pers_admin_service_deinit_ipc();
        iVar1 = -0x23;
        goto LAB_35623d84;
      }
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4), 0 < iVar2)) {
        dlt_user_log_write_string
                  (auStack_840,"pclInitLibrary => NSM registration thread started...");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    else {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_840,"pclInitLibrary => Failed to establish IPC protocol for PCL.");
        dlt_user_log_write_finish(auStack_840);
      }
      iVar1 = -0x24;
LAB_35623ec8:
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3), 0 < iVar2)) {
        dlt_user_log_write_string
                  (auStack_840,"pclInitLibrary => PCL not registered as shutdown client.");
        dlt_user_log_write_finish(auStack_840);
      }
      if (iVar1 < 0) goto LAB_35623d84;
    }
    _DAT_6ac9a598 = _DAT_6ac9a598 + 1;
    iVar2 = pclUnlockOpMutex();
  }
  else {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_840,"pclInitLibrary => PCL already initialized! Application:");
      dlt_user_log_write_string(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"Shutdown Mode:");
      dlt_user_log_write_int(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"Init Counter:");
      dlt_user_log_write_int(auStack_840,_DAT_6ac9a598);
      dlt_user_log_write_string(auStack_840,"PCL Library Version:");
      dlt_user_log_write_string(auStack_840,"7.3.10");
      dlt_user_log_write_finish(auStack_840);
    }
    _DAT_6ac9a598 = _DAT_6ac9a598 + 1;
LAB_35623d84:
    iVar2 = pclUnlockOpMutex();
  }
  if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
     (('\x02' < *_DAT_6ac9b200 &&
      (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3), 0 < iVar2)))) {
    dlt_user_log_write_string(auStack_840,"pclInitLibrary: Failed to unlock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_840);
  }
  return iVar1;
}



//==== get_resource_cfg_table_by_idx @ 356355b8 size=24

undefined4 get_resource_cfg_table_by_idx(int param_1)

{
  return *(undefined4 *)((undefined *)0x6ac80868 + param_1 * 4);
}



//==== get_resource_cfg_table @ 35635618 size=588

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int get_resource_cfg_table(int param_1,int param_2)

{
  char *pcVar1;
  int iVar2;
  int iVar3;
  bool bVar4;
  char acStack_938 [256];
  undefined1 auStack_838 [2076];
  
  iVar3 = param_2 + param_1;
  if ((0x3ff < iVar3) || (*(int *)((undefined *)0x6ac98550 + iVar3 * 4) != 0)) {
    return *(int *)((undefined *)0x6ac80868 + iVar3 * 4);
  }
  memset(acStack_938,0,0xff);
  if (param_1 == 1) {
    iVar2 = 600;
  }
  else {
    if (param_1 != 0) {
      if (param_1 == 2) {
        snprintf(acStack_938,0xff,_DAT_6ac828a0,(undefined *)0x6ac9a5a0,param_2,_DAT_6adc6c94);
      }
      else if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_838,"get_resource_cfg_table - error: no valid PersistenceRCT_e");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      goto LAB_356356b4;
    }
    iVar2 = 0x268;
  }
  snprintf(acStack_938,0xff,(char *)**(undefined4 **)((int)&__DT_PLTGOT + iVar2),
           (undefined *)0x6ac9a5a0,_DAT_6adc6c94);
LAB_356356b4:
  iVar2 = persComRctOpen(acStack_938,0);
  pcVar1 = _DAT_6ac9b200;
  bVar4 = _DAT_6ac9b200 != (char *)0x0;
  *(int *)((undefined *)0x6ac80868 + iVar3 * 4) = iVar2;
  if ((bVar4) && ('\x03' < *pcVar1)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_838,"get_resource_cfg_table => filename: ");
      dlt_user_log_write_string(auStack_838,acStack_938);
      dlt_user_log_write_int(auStack_838,iVar3);
      dlt_user_log_write_finish(auStack_838);
    }
    iVar2 = *(int *)((undefined *)0x6ac80868 + iVar3 * 4);
  }
  pcVar1 = _DAT_6ac9b200;
  if (iVar2 < 0) {
    *(undefined4 *)((undefined *)0x6ac98550 + iVar3 * 4) = 0xffffffff;
    if ((pcVar1 != (char *)0x0) && ('\x01' < *pcVar1)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"get_resource_cfg_table => RCT problem");
        dlt_user_log_write_int(auStack_838,*(undefined4 *)((undefined *)0x6ac80868 + iVar3 * 4));
        dlt_user_log_write_finish(auStack_838);
      }
      iVar2 = *(int *)((undefined *)0x6ac80868 + iVar3 * 4);
    }
  }
  else {
    *(undefined4 *)((undefined *)0x6ac98550 + iVar3 * 4) = 1;
  }
  return iVar2;
}



//==== get_db_context @ 35635d04 size=728

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint get_db_context(int *param_1,char *param_2,int param_3,char *param_4,char *param_5)

{
  undefined4 uVar1;
  int iVar2;
  uint uVar3;
  size_t sVar4;
  undefined4 local_910;
  undefined1 auStack_90c [212];
  undefined1 auStack_838 [2072];
  
  local_910 = 0;
  uVar1 = get_table_id(*param_1,&local_910);
  iVar2 = get_resource_cfg_table(uVar1,local_910);
  if (iVar2 < 0) {
    if ((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) goto LAB_35635d84;
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
    if (iVar2 < 1) goto LAB_35635d84;
    dlt_user_log_write_string(auStack_838,"get_db_context =>error resource table");
    dlt_user_log_write_finish(auStack_838);
    iVar2 = *param_1;
  }
  else {
    iVar2 = persComRctRead(iVar2,param_2,auStack_90c);
    if (iVar2 == 0xd4) {
      memcpy(param_1 + 3,auStack_90c,0xd4);
      if ((param_1[4] != 0) && (param_1[3] = 1, param_1[4] == 2)) {
        sVar4 = strlen((char *)(param_1 + 0x18));
        strncpy(param_5,(char *)(param_1 + 0x18),sVar4);
        sVar4 = strlen(param_2);
        strncpy(param_4,param_2,sVar4);
        return 0;
      }
      goto LAB_35635ecc;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_838,
                   "get_db_context => persComRctRead => resource_table: no value for key:");
        dlt_user_log_write_string(auStack_838,param_2);
        dlt_user_log_write_finish(auStack_838);
      }
    }
LAB_35635d84:
    iVar2 = *param_1;
  }
  if (iVar2 != 0xff) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_838,
                   "get_db_context => resource not in PRCT - not allowed to create shared resource :"
                  );
        dlt_user_log_write_string(auStack_838,param_2);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    return 0xfffffc17;
  }
  param_1[3] = 0;
  param_1[4] = 0;
  param_1[6] = 0;
  param_1[7] = 0x4000;
  param_1[5] = (uint)(param_3 == 1);
  memcpy(param_1 + 0x28,"A_CUSTOM_ID",0xb);
  memcpy(param_1 + 8,"default",7);
  memcpy(param_1 + 0x18,"default",7);
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_838,"get_db_context => create resource not in PRCT :");
      dlt_user_log_write_string(auStack_838,param_2);
      dlt_user_log_write_finish(auStack_838);
    }
  }
LAB_35635ecc:
  uVar3 = get_db_path_and_key(param_1,param_2,param_4,param_5);
  return uVar3 & (int)uVar3 >> 0x1f;
}



//==== check_if_rct_exists_for_app @ 35635ffc size=632

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 check_if_rct_exists_for_app(int param_1)

{
  int iVar1;
  int *piVar2;
  char *pcVar3;
  stat sStack_990;
  char acStack_938 [256];
  undefined1 auStack_838 [2072];
  
  if (DAT_3564c2a4 == 1) {
    return 0;
  }
  if (param_1 == 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"check_if_rct_exists_for_app => Invalid parameter.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else {
    snprintf(acStack_938,0xff,_DAT_6adc6b9c,param_1,_DAT_6adc6c94);
    iVar1 = __xstat(3,acStack_938,&sStack_990);
    if (iVar1 == 0) {
      if ((sStack_990.st_mode & 0xf000) != 0x4000) {
        DAT_3564c2a4 = 1;
        return 0;
      }
    }
    else {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x05' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,6);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_838,"check_if_rct_exists_for_app => stat call failed for path :");
          dlt_user_log_write_string(auStack_838,acStack_938);
          dlt_user_log_write_string(auStack_838,"Error :");
          piVar2 = __errno_location();
          pcVar3 = strerror(*piVar2);
          dlt_user_log_write_string(auStack_838,pcVar3);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      snprintf(acStack_938,0xff,_DAT_6ac828c8,param_1,_DAT_6adc6c94);
      iVar1 = __xstat(3,acStack_938,&sStack_990);
      if (iVar1 == 0) {
        if ((sStack_990.st_mode & 0xf000) != 0x4000) {
          DAT_3564c2a4 = 1;
          return 0;
        }
      }
      else if ((_DAT_6ac9b200 != (char *)0x0) && ('\x05' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,6);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_838,"check_if_rct_exists_for_app => stat call failed for path :");
          dlt_user_log_write_string(auStack_838,acStack_938);
          dlt_user_log_write_string(auStack_838,"Error :");
          piVar2 = __errno_location();
          pcVar3 = strerror(*piVar2);
          dlt_user_log_write_string(auStack_838,pcVar3);
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
  }
  return 0xffffffff;
}



//==== pclCheckDataAccess @ 35636540 size=364

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 pclCheckDataAccess(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_828 [2076];
  
  if (_DAT_6ac9a598 == 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"pclCheckDataAccess: PCL not initialized.");
      dlt_user_log_write_finish(auStack_828);
    }
    uVar2 = 0xffffffe0;
  }
  else {
    iVar1 = check_if_rct_exists_for_app((undefined *)0x6ac9a5a0);
    if (iVar1 != 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,"pclCheckDataAccess: Not RCT available for application");
        dlt_user_log_write_string(auStack_828,(undefined *)0x6ac9a5a0);
        dlt_user_log_write_finish(auStack_828);
      }
      return 0xfffffffa;
    }
    iVar1 = isAccessLocked();
    uVar2 = 0;
    if (iVar1 != 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,"pclCheckDataAccess: Access to persistence data locked.");
        dlt_user_log_write_finish(auStack_828);
      }
      return 0xfffffffe;
    }
  }
  return uVar2;
}



