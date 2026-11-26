// decompiled from: libpersistence_client_library.so.7.3.10 arch=ARM/little/32/v8
//==== _init @ 356233d4 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = entry();
  return iVar1;
}



//==== entry @ 35623a54 size=40

/* WARNING: Removing unreachable block (ram,0x35623a68) */

void processEntry entry(void)

{
  __gmon_start__();
  return;
}



//==== FUN_35623a78 @ 35623a78 size=68

/* WARNING: Removing unreachable block (ram,0x35623aa4) */
/* WARNING: Removing unreachable block (ram,0x35623ab0) */
/* WARNING: Removing unreachable block (ram,0x35623ab4) */

void FUN_35623a78(void)

{
  return;
}



//==== _FINI_0 @ 35623b28 size=84

void _FINI_0(void)

{
  if (__bss_start__ == '\0') {
    __cxa_finalize(DAT_3564042c);
    FUN_35623a78();
    __bss_start__ = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 35623b90 size=136

/* WARNING: Removing unreachable block (ram,0x35623afc) */
/* WARNING: Removing unreachable block (ram,0x35623b08) */
/* WARNING: Removing unreachable block (ram,0x35623b0c) */

void _INIT_0(void)

{
  if (DAT_35640008 != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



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



//==== pclDeinitLibrary @ 356243e8 size=1056

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclDeinitLibrary(void)

{
  int iVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  undefined1 auStack_838 [2076];
  
  iVar1 = pclLockOpMutex();
  if (iVar1 < 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"pclDeinitLibrary: Failed to lock PCL operation mutex.")
      ;
      dlt_user_log_write_finish(auStack_838);
    }
  }
  else {
    if (_DAT_6ac9a598 == 1) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_838,"pclDeinitLibrary => Application:");
        dlt_user_log_write_string(auStack_838,(undefined *)0x6ac9a5a0);
        dlt_user_log_write_string(auStack_838,"Init Counter:");
        dlt_user_log_write_int(auStack_838,0);
        dlt_user_log_write_finish(auStack_838);
      }
      if (DAT_3564146c != 0) {
        uVar4 = DAT_3564146c & 1;
        if ((DAT_3564146c & 2) != 0) {
          uVar4 = uVar4 | 2;
        }
        if (DAT_35641470 != 0) {
          pthread_join(DAT_35641470,(void **)0x0);
          DAT_35641470 = 0;
          iVar2 = persIpcUnRegisterShutdownClient(uVar4);
          if (((iVar2 != 1) && (_DAT_6ac9b200 != (char *)0x0)) &&
             (('\x01' < *_DAT_6ac9b200 &&
              (iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar3)))
             ) {
            dlt_user_log_write_string
                      (auStack_838,
                       "pclDeinitLibrary => Failed to unregister from NSM as shutdown client. NSM error:"
                      );
            dlt_user_log_write_int(auStack_838,iVar2);
            dlt_user_log_write_finish(auStack_838);
          }
        }
      }
      iVar2 = pers_admin_service_deinit_ipc();
      if (iVar2 == 0) {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
           (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4), 0 < iVar2)) {
          dlt_user_log_write_string
                    (auStack_838,
                     "pclDeinitLibrary => Successfully de-initialized IPC protocol for PCL.");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      else if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
              (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar2))
      {
        dlt_user_log_write_string
                  (auStack_838,"pclDeinitLibrary => Failed to de-initialize IPC protocol for PCL.");
        dlt_user_log_write_finish(auStack_838);
      }
      process_prepare_shutdown(1);
      if (_DAT_6ac9a590 == 1) {
        iVar2 = pcocache_deinit();
        if (iVar2 == 0) {
          if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
             (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4), 0 < iVar2)) {
            dlt_user_log_write_string
                      (auStack_838,
                       "pclDeinitLibrary => Successfully de-initialized PersComCache component for PCL."
                      );
            dlt_user_log_write_finish(auStack_838);
          }
        }
        else if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
                (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar2)
                ) {
          dlt_user_log_write_string
                    (auStack_838,
                     "pclDeinitLibrary => Failed to de-initialize PersComCache component for PCL.");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      _DAT_6ac9a598 = 0;
      dlt_unregister_context((undefined *)0x6ac9b1f8);
      iVar2 = pclUnlockOpMutex();
    }
    else {
      if (_DAT_6ac9a598 < 2) {
        iVar1 = -0x20;
      }
      else {
        _DAT_6ac9a598 = _DAT_6ac9a598 - 1;
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
           (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_838,"pclDeinitLibrary => Application:");
          dlt_user_log_write_string(auStack_838,(undefined *)0x6ac9a5a0);
          dlt_user_log_write_string(auStack_838,"Only decrement Init Counter:");
          dlt_user_log_write_int(auStack_838,_DAT_6ac9a598);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      iVar2 = pclUnlockOpMutex();
    }
    if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
       (('\x02' < *_DAT_6ac9b200 &&
        (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar2)))) {
      dlt_user_log_write_string
                (auStack_838,"pclDeinitLibrary: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  return iVar1;
}



//==== pclLifecycleSet @ 35624850 size=748

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclLifecycleSet(int param_1)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_830 [2076];
  
  iVar1 = pclLockOpMutex();
  if (iVar1 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar1;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar1;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
    if (iVar2 < 1) {
      return iVar1;
    }
    dlt_user_log_write_string(auStack_830,"pclLifecycleSet: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_830);
    return iVar1;
  }
  if (_DAT_6ac9a598 == 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"pclLifecycleSet => PCL not initialized.");
      dlt_user_log_write_finish(auStack_830);
    }
    iVar1 = -0x20;
  }
  else if (DAT_3564146c == 0) {
    if (param_1 == 1) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"pclLifecycleSet => PCL_SHUTDOWN -");
        dlt_user_log_write_string(auStack_830,(undefined *)0x6ac9a5a0);
        dlt_user_log_write_finish(auStack_830);
      }
      pers_lock_access(2);
      process_prepare_shutdown(0);
    }
    else if (param_1 == 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"pclLifecycleSet => PCL_SHUTDOWN_CANCEL -");
        dlt_user_log_write_string(auStack_830,(undefined *)0x6ac9a5a0);
        dlt_user_log_write_string(auStack_830," Cancel Counter - ");
        dlt_user_log_write_int(auStack_830,DAT_35641474);
        dlt_user_log_write_finish(auStack_830);
      }
      if (DAT_35641474 < 3) {
        pers_unlock_access(2);
        DAT_35641474 = DAT_35641474 + 1;
        iVar2 = pclUnlockOpMutex();
        goto joined_r0x35624968;
      }
      iVar1 = -0x28;
    }
    else {
      iVar1 = -1;
    }
  }
  else {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_830,
                 "pclLifecycleSet => Not allowed to call this function. PCL is already registered as shutdown client."
                );
      dlt_user_log_write_finish(auStack_830);
    }
    iVar1 = -0x2a;
  }
  iVar2 = pclUnlockOpMutex();
joined_r0x35624968:
  if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
     (('\x02' < *_DAT_6ac9b200 &&
      (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,3), 0 < iVar2)))) {
    dlt_user_log_write_string(auStack_830,"pclLifecycleSet: Failed to unlock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_830);
  }
  return iVar1;
}



//==== FUN_35624b70 @ 35624b70 size=740

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_35624b70(char *param_1)

{
  int iVar1;
  int iVar2;
  char *pcVar3;
  char acStack_938 [256];
  undefined1 auStack_838 [2076];
  
  if (_DAT_6ac9a590 == 0) {
    iVar2 = pcocache_init((undefined *)0x6ac9a5a0);
    if (iVar2 < 0) {
      if (_DAT_6ac9b200 == (char *)0x0) {
        return -0x3ec;
      }
      if (*_DAT_6ac9b200 < '\x02') {
        return -0x3ec;
      }
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (iVar1 < 1) {
        return -0x3ec;
      }
      pcVar3 = "pclKeyInitCacheContent: Failed to initialize PersComCache. Error code :";
      goto LAB_35624d44;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"pclKeyInitCacheContent: Initialized PersComCache.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    _DAT_6ac9a590 = 1;
  }
  if (_DAT_6ac9a588 != 0) {
    return 0;
  }
  snprintf(acStack_938,0xff,"%s",param_1);
  iVar1 = pclGetPathWtForCache(acStack_938);
  if (iVar1 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar1;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar1;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
    if (iVar2 < 1) {
      return iVar1;
    }
    dlt_user_log_write_string
              (auStack_838,
               "pclKeyInitCacheContent: Failed to get wt database path for cache path. Error code :"
              );
    dlt_user_log_write_int(auStack_838,iVar1);
    dlt_user_log_write_finish(auStack_838);
    return iVar1;
  }
  iVar2 = pcocache_copy_file_from_wt_to_cache(0,acStack_938,param_1);
  if (-1 < iVar2) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"pclKeyInitCacheContent: Copied file from wt (");
        dlt_user_log_write_string(auStack_838,acStack_938);
        dlt_user_log_write_string(auStack_838,")to cache (");
        dlt_user_log_write_string(auStack_838,param_1);
        dlt_user_log_write_string(auStack_838,")");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    _DAT_6ac9a588 = 1;
    return iVar1;
  }
  if (_DAT_6ac9b200 == (char *)0x0) {
    return -0x3ec;
  }
  if (*_DAT_6ac9b200 < '\x02') {
    return -0x3ec;
  }
  iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
  if (iVar1 < 1) {
    return -0x3ec;
  }
  dlt_user_log_write_string
            (auStack_838,"pclKeyInitCacheContent: Failed to copy cache database from wt (");
  dlt_user_log_write_string(auStack_838,acStack_938);
  dlt_user_log_write_string(auStack_838,")to cache (");
  dlt_user_log_write_string(auStack_838,param_1);
  pcVar3 = "). Error code :";
LAB_35624d44:
  dlt_user_log_write_string(auStack_838,pcVar3);
  dlt_user_log_write_int(auStack_838,iVar2);
  dlt_user_log_write_finish(auStack_838);
  return -0x3ec;
}



//==== FUN_35624e90 @ 35624e90 size=260

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_35624e90(uint *param_1,int param_2)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_828 [2076];
  
  if (param_2 == 0) {
    if (2 < *param_1) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"pclKeyIsValid: Invalid storage policy (");
        dlt_user_log_write_int(auStack_828,*param_1);
        dlt_user_log_write_string(auStack_828,")");
        dlt_user_log_write_finish(auStack_828);
      }
      return 0xfffffffd;
    }
    uVar2 = 0;
  }
  else {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"pclKeyIsValid: The resource is not a key.");
      dlt_user_log_write_finish(auStack_828);
    }
    uVar2 = 0xffffffe2;
  }
  return uVar2;
}



//==== FUN_35624fa8 @ 35624fa8 size=968

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_35624fa8(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  char *pcVar2;
  int local_ba8;
  undefined1 auStack_ba0 [128];
  undefined4 local_b20;
  undefined4 local_b1c;
  undefined4 local_b18;
  int local_b14;
  undefined1 auStack_b10 [4];
  undefined4 local_b0c;
  undefined1 auStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  local_ba8 = pclCheckDataAccess();
  if (local_ba8 < 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar1)) {
      pcVar2 = "pcl_internKeyGetSize: Check for preconditions failed. Error code :";
LAB_356250f0:
      dlt_user_log_write_string(auStack_840,pcVar2);
      dlt_user_log_write_int(auStack_840,local_ba8);
      dlt_user_log_write_finish(auStack_840);
      return local_ba8;
    }
  }
  else {
    memset(auStack_ba0,0,0x80);
    memset(auStack_a40,0,0xff);
    local_b20 = param_1;
    local_b1c = param_3;
    local_b18 = param_4;
    local_ba8 = get_db_context(&local_b20,param_2,0,auStack_ba0,auStack_a40);
    if (local_ba8 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_840,"pcl_internKeyGetSize: No database context for resource_id=");
          dlt_user_log_write_string(auStack_840,param_2);
          dlt_user_log_write_string(auStack_840,"ldbid=");
          dlt_user_log_write_uint(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"user_no=");
          dlt_user_log_write_uint(auStack_840,param_3);
          dlt_user_log_write_string(auStack_840,"seat_no=");
          dlt_user_log_write_uint(auStack_840,param_4);
          pcVar2 = " Error code :";
          goto LAB_356250f0;
        }
      }
    }
    else {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"pcl_internKeyGetSize: dbKey=");
          dlt_user_log_write_string(auStack_840,auStack_ba0);
          dlt_user_log_write_string(auStack_840,"dbPath=");
          dlt_user_log_write_string(auStack_840,auStack_a40);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      local_ba8 = FUN_35624e90(auStack_b10,local_b0c);
      if (local_ba8 < 0) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string
                      (auStack_840,"pcl_internKeyGetSize: Invalid key configuration.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      else {
        if (local_b14 == 0) {
          snprintf(acStack_940,0xff,"%s%s",auStack_a40,_DAT_6adc6bf8);
          local_ba8 = FUN_35624b70(acStack_940);
          if (local_ba8 < 0) {
            if (_DAT_6ac9b200 == (char *)0x0) {
              return local_ba8;
            }
            if (*_DAT_6ac9b200 < '\x02') {
              return local_ba8;
            }
            iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
            if (iVar1 < 1) {
              return local_ba8;
            }
            pcVar2 = "pcl_internKeyGetSize: Failed to init cache content. Error code :";
            goto LAB_356250f0;
          }
        }
        local_ba8 = persistence_get_data_size(auStack_a40,auStack_ba0,param_2,&local_b20);
        if ((((local_ba8 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x04' < *_DAT_6ac9b200)) &&
           (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5), 0 < iVar1)) {
          pcVar2 = "pcl_internKeyGetSize: Failed to get key data. Error code :";
          goto LAB_356250f0;
        }
      }
    }
  }
  return local_ba8;
}



//==== FUN_356253ac @ 356253ac size=1072

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_356253ac(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                undefined4 param_5,int param_6)

{
  int iVar1;
  char *pcVar2;
  int local_ba8;
  undefined1 auStack_ba0 [128];
  undefined4 local_b20;
  undefined4 local_b1c;
  undefined4 local_b18;
  int local_b14;
  undefined1 auStack_b10 [4];
  undefined4 local_b0c;
  undefined1 auStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  local_ba8 = pclCheckDataAccess();
  if (local_ba8 < 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar1)) {
      pcVar2 = "pcl_internKeyReadData: Check for preconditions failed. Error code :";
      goto LAB_35625528;
    }
  }
  else {
    memset(auStack_ba0,0,0x80);
    memset(auStack_a40,0,0xff);
    local_b20 = param_1;
    local_b1c = param_3;
    local_b18 = param_4;
    local_ba8 = get_db_context(&local_b20,param_2,0,auStack_ba0,auStack_a40);
    if (local_ba8 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_840,"pcl_internKeyReadData: No database context for resource_id=");
          dlt_user_log_write_string(auStack_840,param_2);
          dlt_user_log_write_string(auStack_840,"ldbid=");
          dlt_user_log_write_uint(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"user_no=");
          dlt_user_log_write_uint(auStack_840,param_3);
          dlt_user_log_write_string(auStack_840,"seat_no=");
          dlt_user_log_write_uint(auStack_840,param_4);
          pcVar2 = " Error code :";
          goto LAB_35625528;
        }
      }
    }
    else {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"pcl_internKeyReadData: dbKey=");
          dlt_user_log_write_string(auStack_840,auStack_ba0);
          dlt_user_log_write_string(auStack_840,"dbPath=");
          dlt_user_log_write_string(auStack_840,auStack_a40);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      local_ba8 = FUN_35624e90(auStack_b10,local_b0c);
      if (local_ba8 < 0) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string
                      (auStack_840,"pcl_internKeyReadData: Invalid key configuration.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      else {
        if (local_b14 == 0) {
          snprintf(acStack_940,0xff,"%s%s",auStack_a40,_DAT_6adc6bf8);
          local_ba8 = FUN_35624b70(acStack_940);
          if (local_ba8 < 0) {
            if (_DAT_6ac9b200 == (char *)0x0) {
              return local_ba8;
            }
            if (*_DAT_6ac9b200 < '\x02') {
              return local_ba8;
            }
            iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
            if (iVar1 < 1) {
              return local_ba8;
            }
            pcVar2 = "pcl_internKeyReadData: Failed to init cache content. Error code :";
            goto LAB_35625528;
          }
        }
        local_ba8 = persistence_get_data(auStack_a40,auStack_ba0,param_2,&local_b20,param_5,param_6)
        ;
        if (local_ba8 < 0) {
          if (((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) &&
             (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5), 0 < iVar1)) {
            pcVar2 = "pcl_internKeyReadData: Failed to get key data. Error code :";
            goto LAB_35625528;
          }
        }
        else if (((local_ba8 != param_6) && (_DAT_6ac9b200 != (char *)0x0)) &&
                (('\x04' < *_DAT_6ac9b200 &&
                 (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5), 0 < iVar1
                 )))) {
          pcVar2 = "pcl_internKeyReadData: Different number of bytes read :";
LAB_35625528:
          dlt_user_log_write_string(auStack_840,pcVar2);
          dlt_user_log_write_int(auStack_840,local_ba8);
          dlt_user_log_write_finish(auStack_840);
          return local_ba8;
        }
      }
    }
  }
  return local_ba8;
}



//==== FUN_3562581c @ 3562581c size=1276

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_3562581c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                undefined4 param_5,int param_6)

{
  int iVar1;
  int iVar2;
  char *pcVar3;
  undefined1 auStack_ba0 [128];
  undefined4 local_b20;
  undefined4 local_b1c;
  undefined4 local_b18;
  int local_b14;
  undefined1 auStack_b10 [4];
  undefined4 local_b0c;
  int local_b08;
  undefined1 auStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  iVar1 = pclCheckDataAccess();
  if (iVar1 < 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar2)) {
      pcVar3 = "pcl_internKeyWriteData: Check for preconditions failed. Error code :";
      goto LAB_35625a58;
    }
  }
  else if (_DAT_6ac82868 < param_6) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_840,"pcl_internKeyWriteData: Buffer_size too big. The limit is ");
        dlt_user_log_write_int(auStack_840,_DAT_6ac82868);
        dlt_user_log_write_string(auStack_840,"bytes.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar1 = -5;
  }
  else {
    memset(auStack_ba0,0,0x80);
    memset(auStack_a40,0,0xff);
    local_b20 = param_1;
    local_b1c = param_3;
    local_b18 = param_4;
    iVar1 = get_db_context(&local_b20,param_2,0,auStack_ba0,auStack_a40);
    if (iVar1 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_840,"pcl_internKeyWriteData: No database context for resource_id=");
          dlt_user_log_write_string(auStack_840,param_2);
          dlt_user_log_write_string(auStack_840,"ldbid=");
          dlt_user_log_write_uint(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"user_no=");
          dlt_user_log_write_uint(auStack_840,param_3);
          dlt_user_log_write_string(auStack_840,"seat_no=");
          dlt_user_log_write_uint(auStack_840,param_4);
          pcVar3 = " Error code :";
          goto LAB_35625a58;
        }
      }
    }
    else {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"pcl_internKeyWriteData: dbKey=");
          dlt_user_log_write_string(auStack_840,auStack_ba0);
          dlt_user_log_write_string(auStack_840,"dbPath=");
          dlt_user_log_write_string(auStack_840,auStack_a40);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar1 = FUN_35624e90(auStack_b10,local_b0c);
      if (-1 < iVar1) {
        if (local_b08 == 1) {
          if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"pcl_internKeyWriteData: Read-only resource.");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          return -0x27;
        }
        if (local_b14 == 0) {
          snprintf(acStack_940,0xff,"%s%s",auStack_a40,_DAT_6adc6bf8);
          iVar1 = FUN_35624b70(acStack_940);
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
            pcVar3 = "pcl_internKeyWriteData: Failed to init cache content. Error code :";
            goto LAB_35625a58;
          }
        }
        iVar1 = persistence_set_data(auStack_a40,auStack_ba0,param_2,&local_b20,param_5,param_6);
        if (iVar1 < 0) {
          if (_DAT_6ac9b200 == (char *)0x0) {
            return iVar1;
          }
          if (*_DAT_6ac9b200 < '\x05') {
            return iVar1;
          }
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
          if (iVar2 < 1) {
            return iVar1;
          }
          pcVar3 = "pcl_internKeyWriteData: Failed to set key data. Error code :";
        }
        else {
          if (iVar1 == param_6) {
            return iVar1;
          }
          if (_DAT_6ac9b200 == (char *)0x0) {
            return iVar1;
          }
          if (*_DAT_6ac9b200 < '\x03') {
            return iVar1;
          }
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
          if (iVar2 < 1) {
            return iVar1;
          }
          pcVar3 = "pcl_internKeyWriteData: Different number of bytes written :";
        }
LAB_35625a58:
        dlt_user_log_write_string(auStack_840,pcVar3);
        dlt_user_log_write_int(auStack_840,iVar1);
        dlt_user_log_write_finish(auStack_840);
        return iVar1;
      }
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_840,"pcl_internKeyWriteData: Invalid key configuration.");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
  }
  return iVar1;
}



//==== FUN_35625d68 @ 35625d68 size=936

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_35625d68(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                undefined4 param_5,undefined4 param_6)

{
  int iVar1;
  int iVar2;
  char *pcVar3;
  undefined1 auStack_aa0 [128];
  undefined4 local_a20;
  undefined4 local_a1c;
  undefined4 local_a18;
  int local_a10;
  undefined4 local_a0c;
  undefined1 auStack_940 [256];
  undefined1 auStack_840 [2076];
  
  iVar1 = pclCheckDataAccess();
  if (iVar1 < 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar2)) {
      pcVar3 = "regNotifyOnChange: Check for preconditions failed. Error code :";
LAB_35625f08:
      dlt_user_log_write_string(auStack_840,pcVar3);
      dlt_user_log_write_int(auStack_840,iVar1);
      dlt_user_log_write_finish(auStack_840);
      return iVar1;
    }
  }
  else {
    memset(auStack_aa0,0,0x80);
    memset(auStack_940,0,0xff);
    local_a20 = param_1;
    local_a1c = param_3;
    local_a18 = param_4;
    iVar1 = get_db_context(&local_a20,param_2,0,auStack_aa0,auStack_940);
    if (iVar1 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_840,"regNotifyOnChange: No database context for resource_id=");
          dlt_user_log_write_string(auStack_840,param_2);
          dlt_user_log_write_string(auStack_840,"ldbid=");
          dlt_user_log_write_uint(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"user_no=");
          dlt_user_log_write_uint(auStack_840,param_3);
          dlt_user_log_write_string(auStack_840,"seat_no=");
          dlt_user_log_write_uint(auStack_840,param_4);
          pcVar3 = " Error code :";
          goto LAB_35625f08;
        }
      }
    }
    else {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"regNotifyOnChange: dbKey=");
          dlt_user_log_write_string(auStack_840,auStack_aa0);
          dlt_user_log_write_string(auStack_840,"dbPath=");
          dlt_user_log_write_string(auStack_840,auStack_940);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar1 = FUN_35624e90(&local_a10,local_a0c);
      if (iVar1 < 0) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"regNotifyOnChange: Invalid key configuration.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      else if (local_a10 == 0) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string
                      (auStack_840,
                       "regNotifyOnChange: Not possible to register for a local resource.");
            dlt_user_log_write_string(auStack_840,param_2);
            dlt_user_log_write_string(auStack_840,"LDBID:");
            dlt_user_log_write_uint(auStack_840,param_1);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar1 = -0x25;
      }
      else {
        iVar1 = persistence_notify_on_change(param_2,param_1,param_3,param_4,param_5,param_6);
        if (iVar1 < 0) {
          if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
             (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar2)) {
            pcVar3 = "regNotifyOnChange: Failed to register for change notifications. Error :";
            goto LAB_35625f08;
          }
        }
      }
    }
  }
  return iVar1;
}



//==== FUN_35626148 @ 35626148 size=288

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_35626148(int param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_828 [2072];
  
  param_1 = param_1 * 0x8c;
  if (((undefined *)0x6ac9b228)[param_1] == '\0') {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_828,"handleRegNotifyOnChange: Invalid resourceId associated with handle."
                  );
        dlt_user_log_write_finish(auStack_828);
      }
    }
    iVar1 = -1000;
  }
  else {
    iVar1 = FUN_35625d68(*(undefined4 *)(param_1 + 0x6ac9b2a8),(undefined *)0x6ac9b228 + param_1,
                         *(undefined4 *)(param_1 + 0x6ac9b2ac),*(undefined4 *)(param_1 + 0x6ac9b2b0)
                         ,param_2,param_3);
    if (iVar1 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_828,
                     "handleRegNotifyOnChange: Failed to register for change notifications. Error code :"
                    );
          dlt_user_log_write_int(auStack_828,iVar1);
          dlt_user_log_write_finish(auStack_828);
        }
      }
    }
  }
  return iVar1;
}



//==== pclKeyHandleOpen @ 3562627c size=1488

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyHandleOpen(uint param_1,char *param_2,int param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  char *pcVar5;
  int unaff_r5;
  undefined1 auStack_ba0 [128];
  uint local_b20;
  int local_b1c;
  undefined4 local_b18;
  int local_b14;
  undefined1 auStack_b10 [4];
  undefined4 local_b0c;
  undefined1 auStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  uVar4 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    uVar4 = 0;
  }
  if (0xff < param_1) {
    uVar4 = uVar4 | 1;
  }
  if ((uVar4 != 0) || (param_3 + 0x10000000U < 0xffffffe || param_3 == -2)) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"pclKeyHandleOpen: Invalid argument.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return -0x3eb;
  }
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"pclKeyHandleOpen: resource_id=");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"ldbid=");
      dlt_user_log_write_uint(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"user_no=");
      dlt_user_log_write_uint(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,"seat_no=");
      dlt_user_log_write_uint(auStack_840,param_4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar1 = pclLockOpMutex();
  if (iVar1 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar1;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar1;
    }
    iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (iVar3 < 1) {
      return iVar1;
    }
    dlt_user_log_write_string(auStack_840,"pclKeyHandleOpen: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_840);
    return iVar1;
  }
  iVar1 = pclCheckDataAccess();
  if (iVar1 < 0) {
    iVar3 = iVar1;
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar2 < 1))
    goto LAB_35626420;
    pcVar5 = "pclKeyHandleOpen: Check for preconditions failed. Error code :";
  }
  else {
    memset(auStack_ba0,0,0x80);
    memset(auStack_a40,0,0xff);
    local_b20 = param_1;
    local_b1c = param_3;
    local_b18 = param_4;
    iVar1 = get_db_context(&local_b20,param_2,0,auStack_ba0,auStack_a40);
    if (-1 < iVar1) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"pclKeyHandleOpen: dbKey=");
          dlt_user_log_write_string(auStack_840,auStack_ba0);
          dlt_user_log_write_string(auStack_840,"dbPath=");
          dlt_user_log_write_string(auStack_840,auStack_a40);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar1 = FUN_35624e90(auStack_b10,local_b0c);
      if (iVar1 < 0) {
        iVar3 = iVar1;
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"pclKeyHandleOpen: Invalid key configuration.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_35626420;
      }
      if (local_b14 == 0) {
        snprintf(acStack_940,0xff,"%s%s",auStack_a40,_DAT_6adc6bf8);
        iVar1 = FUN_35624b70(acStack_940);
        if (iVar1 < 0) {
          iVar3 = iVar1;
          if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
             (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar2 < 1))
          goto LAB_35626420;
          pcVar5 = "pclKeyHandleOpen: Failed to init cache content. Error code :";
          goto LAB_35626730;
        }
      }
      unaff_r5 = get_persistence_handle_idx();
      iVar3 = unaff_r5;
      if (unaff_r5 - 1U < 0xff) {
        iVar3 = unaff_r5 * 0x8c;
        snprintf((undefined *)0x6ac9b228 + iVar3,0x80,"%s",param_2);
        pcVar5 = _DAT_6ac9b200;
        *(uint *)(iVar3 + 0x6ac9b2a8) = param_1;
        *(int *)(iVar3 + 0x6ac9b2ac) = param_3;
        *(undefined4 *)(iVar3 + 0x6ac9b2b0) = param_4;
        iVar3 = iVar1;
        if ((pcVar5 != (char *)0x0) && ('\x03' < *pcVar5)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"pclKeyHandleOpen: handleId = ");
            dlt_user_log_write_int(auStack_840,unaff_r5);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      goto LAB_35626420;
    }
    iVar3 = iVar1;
    if ((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) goto LAB_35626420;
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (iVar2 < 1) goto LAB_35626420;
    dlt_user_log_write_string(auStack_840,"pclKeyHandleOpen: No database context for resource_id=");
    dlt_user_log_write_string(auStack_840,param_2);
    dlt_user_log_write_string(auStack_840,"ldbid=");
    dlt_user_log_write_uint(auStack_840,param_1);
    dlt_user_log_write_string(auStack_840,"user_no=");
    dlt_user_log_write_uint(auStack_840,param_3);
    dlt_user_log_write_string(auStack_840,"seat_no=");
    dlt_user_log_write_uint(auStack_840,param_4);
    pcVar5 = " Error code :";
  }
LAB_35626730:
  dlt_user_log_write_string(auStack_840,pcVar5);
  dlt_user_log_write_int(auStack_840,iVar1);
  dlt_user_log_write_finish(auStack_840);
  iVar3 = iVar1;
LAB_35626420:
  iVar1 = pclUnlockOpMutex();
  if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_840,"pclKeyHandleOpen: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (iVar3 < 0) {
    return iVar3;
  }
  return unaff_r5;
}



//==== pclKeyHandleClose @ 356268ac size=644

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyHandleClose(int param_1)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_830 [2072];
  
  if (param_1 - 1U < 0xff) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,5), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"pclKeyHandleClose: key_handle=");
      dlt_user_log_write_int(auStack_830,param_1);
      dlt_user_log_write_finish(auStack_830);
    }
    iVar1 = pclLockOpMutex();
    if (iVar1 < 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar2)) {
        dlt_user_log_write_string
                  (auStack_830,"pclKeyHandleClose: Failed to lock PCL operation mutex.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    else {
      iVar1 = pclCheckDataAccess();
      if (iVar1 < 0) {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
           (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar2)) {
          dlt_user_log_write_string
                    (auStack_830,"pclKeyHandleClose: Check for preconditions failed. Error code :");
          dlt_user_log_write_int(auStack_830,iVar1);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      else if (((undefined *)0x6ac9b228)[param_1 * 0x8c] == '\0') {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
           (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
          dlt_user_log_write_string
                    (auStack_830,"pclKeyHandleClose: Invalid resourceId associated with handle.");
          dlt_user_log_write_finish(auStack_830);
        }
        iVar1 = -1000;
      }
      else {
        set_persistence_handle_close_idx(param_1);
        memset((undefined *)0x6ac9b228 + param_1 * 0x8c,0,0x8c);
      }
      iVar2 = pclUnlockOpMutex();
      if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,3), 0 < iVar2)))) {
        dlt_user_log_write_string
                  (auStack_830,"pclKeyHandleClose: Failed to unlock PCL operation mutex.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"pclKeyHandleClose: Invalid handle.");
      dlt_user_log_write_finish(auStack_830);
    }
    iVar1 = -1000;
  }
  return iVar1;
}



//==== pclKeyHandleGetSize @ 35626b54 size=632

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyHandleGetSize(int param_1)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_830 [2076];
  
  if (param_1 - 1U < 0xff) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,5), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"pclKeyHandleGetSize: key_handle=");
      dlt_user_log_write_int(auStack_830,param_1);
      dlt_user_log_write_finish(auStack_830);
    }
    iVar1 = pclLockOpMutex();
    if (iVar1 < 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar2)) {
        dlt_user_log_write_string
                  (auStack_830,"pclKeyHandleGetSize: Failed to lock PCL operation mutex.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    else {
      param_1 = param_1 * 0x8c;
      if (((undefined *)0x6ac9b228)[param_1] == '\0') {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
           (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
          dlt_user_log_write_string
                    (auStack_830,"pclKeyHandleGetSize: Invalid resourceId associated with handle.");
          dlt_user_log_write_finish(auStack_830);
        }
        iVar1 = -1000;
      }
      else {
        iVar1 = FUN_35624fa8(*(undefined4 *)(param_1 + 0x6ac9b2a8),(undefined *)0x6ac9b228 + param_1
                             ,*(undefined4 *)(param_1 + 0x6ac9b2ac),
                             *(undefined4 *)(param_1 + 0x6ac9b2b0));
        if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
           (('\x01' < *_DAT_6ac9b200 &&
            (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar2))))
        {
          dlt_user_log_write_string
                    (auStack_830,"pclKeyHandleGetSize: Failed to get data size. Error code :");
          dlt_user_log_write_int(auStack_830,iVar1);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      iVar2 = pclUnlockOpMutex();
      if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,3), 0 < iVar2)))) {
        dlt_user_log_write_string
                  (auStack_830,"pclKeyHandleGetSize: Failed to unlock PCL operation mutex.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"pclKeyHandleGetSize: Invalid handle.");
      dlt_user_log_write_finish(auStack_830);
    }
    iVar1 = -1000;
  }
  return iVar1;
}



//==== pclKeyHandleReadData @ 35626df0 size=784

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyHandleReadData(int param_1,uint param_2,int param_3)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_838 [2076];
  
  iVar2 = 1 - param_2;
  if (1 < param_2) {
    iVar2 = 0;
  }
  if (iVar2 == 0 && -1 < param_3) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,5);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"pclKeyHandleReadData: key_handle=");
        dlt_user_log_write_int(auStack_838,param_1);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    if (0xfe < param_1 - 1U) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_838,"pclKeyHandleReadData: Invalid handle.");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      return -1000;
    }
    iVar2 = pclLockOpMutex();
    if (iVar2 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_838,"pclKeyHandleReadData: Failed to lock PCL operation mutex.");
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
    else {
      param_1 = param_1 * 0x8c;
      if (((undefined *)0x6ac9b228)[param_1] == '\0') {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_838,
                       "pclKeyHandleReadData: Invalid resourceId associated with handle.");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        iVar2 = -1000;
      }
      else {
        iVar2 = FUN_356253ac(*(undefined4 *)(param_1 + 0x6ac9b2a8),(undefined *)0x6ac9b228 + param_1
                             ,*(undefined4 *)(param_1 + 0x6ac9b2ac),
                             *(undefined4 *)(param_1 + 0x6ac9b2b0),param_2,param_3);
        if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x01' < *_DAT_6ac9b200)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
          if (0 < iVar1) {
            dlt_user_log_write_string
                      (auStack_838,"pclKeyHandleReadData: Failed to read data. Error code :");
            dlt_user_log_write_int(auStack_838,iVar2);
            dlt_user_log_write_finish(auStack_838);
          }
        }
      }
      iVar1 = pclUnlockOpMutex();
      if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_838,"pclKeyHandleReadData: Failed to unlock PCL operation mutex.");
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
  }
  else {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"pclKeyHandleReadData: Invalid argument.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    iVar2 = -0x3eb;
  }
  return iVar2;
}



//==== pclKeyHandleRegisterNotifyOnChange @ 35627128 size=460

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyHandleRegisterNotifyOnChange(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_830 [2076];
  
  if (param_2 == 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"pclKeyHandleRegisterNotifyOnChange: Invalid argument.")
      ;
      dlt_user_log_write_finish(auStack_830);
    }
    return -0x3eb;
  }
  if (((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) &&
     (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,5), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"pclKeyHandleRegisterNotifyOnChange: key_handle=");
    dlt_user_log_write_int(auStack_830,param_1);
    dlt_user_log_write_finish(auStack_830);
  }
  if (0xfe < param_1 - 1U) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"pclKeyHandleRegisterNotifyOnChange: Invalid handle.");
      dlt_user_log_write_finish(auStack_830);
    }
    return -1000;
  }
  iVar1 = FUN_35626148(param_1,param_2,0);
  if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
     (('\x01' < *_DAT_6ac9b200 &&
      (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar2)))) {
    dlt_user_log_write_string
              (auStack_830,
               "pclKeyHandleRegisterNotifyOnChange: Failed to register for change notifications. Error code :"
              );
    dlt_user_log_write_int(auStack_830,iVar1);
    dlt_user_log_write_finish(auStack_830);
  }
  return iVar1;
}



//==== pclKeyHandleUnRegisterNotifyOnChange @ 3562730c size=460

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyHandleUnRegisterNotifyOnChange(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_830 [2076];
  
  if (param_2 == 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_830,"pclKeyHandleUnRegisterNotifyOnChange: Invalid argument.");
      dlt_user_log_write_finish(auStack_830);
    }
    return -0x3eb;
  }
  if (((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) &&
     (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,5), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"pclKeyHandleUnRegisterNotifyOnChange: key_handle=");
    dlt_user_log_write_int(auStack_830,param_1);
    dlt_user_log_write_finish(auStack_830);
  }
  if (0xfe < param_1 - 1U) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"pclKeyHandleUnRegisterNotifyOnChange: Invalid handle.")
      ;
      dlt_user_log_write_finish(auStack_830);
    }
    return -1000;
  }
  iVar1 = FUN_35626148(param_1,param_2,1);
  if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
     (('\x01' < *_DAT_6ac9b200 &&
      (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar2)))) {
    dlt_user_log_write_string
              (auStack_830,
               "pclKeyHandleUnRegisterNotifyOnChange: Failed to register for change notifications. Error code :"
              );
    dlt_user_log_write_int(auStack_830,iVar1);
    dlt_user_log_write_finish(auStack_830);
  }
  return iVar1;
}



//==== pclKeyHandleWriteData @ 356274f0 size=812

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyHandleWriteData(int param_1,int param_2,int param_3)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_838 [2076];
  
  iVar1 = 0;
  if (param_2 != 0) {
    iVar1 = param_3;
  }
  if ((param_2 != 0 && param_3 != 0) && -1 < iVar1) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,5);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"pclKeyHandleWriteData: key_handle=");
        dlt_user_log_write_int(auStack_838,param_1);
        dlt_user_log_write_string(auStack_838,"buffer_size=");
        dlt_user_log_write_int(auStack_838,param_3);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    if (0xfe < param_1 - 1U) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"pclKeyHandleWriteData: Invalid handle.");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      return -1000;
    }
    iVar1 = pclLockOpMutex();
    if (iVar1 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_838,"pclKeyHandleWriteData: Failed to lock PCL operation mutex.");
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
    else {
      param_1 = param_1 * 0x8c;
      if (((undefined *)0x6ac9b228)[param_1] == '\0') {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
          if (0 < iVar1) {
            dlt_user_log_write_string
                      (auStack_838,
                       "pclKeyHandleWriteData: Invalid resourceId associated with handle.");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        iVar1 = -1000;
      }
      else {
        iVar1 = FUN_3562581c(*(undefined4 *)(param_1 + 0x6ac9b2a8),(undefined *)0x6ac9b228 + param_1
                             ,*(undefined4 *)(param_1 + 0x6ac9b2ac),
                             *(undefined4 *)(param_1 + 0x6ac9b2b0),param_2,param_3);
        if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x01' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_838,"pclKeyHandleWriteData: Failed to read data. Error code :");
            dlt_user_log_write_int(auStack_838,iVar1);
            dlt_user_log_write_finish(auStack_838);
          }
        }
      }
      iVar2 = pclUnlockOpMutex();
      if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_838,"pclKeyHandleWriteData: Failed to unlock PCL operation mutex.");
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
  }
  else {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"pclKeyHandleWriteData: Invalid argument.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    iVar1 = -0x3eb;
  }
  return iVar1;
}



//==== pclKeyDelete @ 35627848 size=1404

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyDelete(uint param_1,uint param_2,int param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  char *pcVar4;
  undefined1 auStack_ba0 [128];
  uint local_b20;
  int local_b1c;
  undefined4 local_b18;
  int local_b14;
  undefined1 auStack_b10 [4];
  undefined4 local_b0c;
  undefined1 auStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  uVar3 = 1 - param_2;
  if (1 < param_2) {
    uVar3 = 0;
  }
  if (0xff < param_1) {
    uVar3 = uVar3 | 1;
  }
  if ((uVar3 != 0) || (param_3 + 0x10000000U < 0xffffffe || param_3 == -2)) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"pclKeyDelete: Invalid argument.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return -0x3eb;
  }
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"pclKeyDelete: resource_id=");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"ldbid=");
      dlt_user_log_write_uint(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"user_no=");
      dlt_user_log_write_uint(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,"seat_no=");
      dlt_user_log_write_uint(auStack_840,param_4);
      dlt_user_log_write_finish(auStack_840);
    }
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
    dlt_user_log_write_string(auStack_840,"pclKeyDelete: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_840);
    return iVar1;
  }
  iVar1 = pclCheckDataAccess();
  if (iVar1 < 0) {
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar2 < 1))
    goto LAB_356279f0;
    pcVar4 = "pclKeyDelete: Check for preconditions failed. Error code :";
  }
  else {
    memset(auStack_ba0,0,0x80);
    memset(auStack_a40,0,0xff);
    local_b20 = param_1;
    local_b1c = param_3;
    local_b18 = param_4;
    iVar1 = get_db_context(&local_b20,param_2,0,auStack_ba0,auStack_a40);
    if (iVar1 < 0) {
      if ((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) goto LAB_356279f0;
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (iVar2 < 1) goto LAB_356279f0;
      dlt_user_log_write_string(auStack_840,"pclKeyDelete: No database context for resource_id=");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"ldbid=");
      dlt_user_log_write_uint(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"user_no=");
      dlt_user_log_write_uint(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,"seat_no=");
      dlt_user_log_write_uint(auStack_840,param_4);
      pcVar4 = " Error code :";
    }
    else {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"pclKeyDelete: dbKey=");
          dlt_user_log_write_string(auStack_840,auStack_ba0);
          dlt_user_log_write_string(auStack_840,"dbPath=");
          dlt_user_log_write_string(auStack_840,auStack_a40);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar1 = FUN_35624e90(auStack_b10,local_b0c);
      if (iVar1 < 0) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"pclKeyDelete: Invalid key configuration.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_356279f0;
      }
      if (local_b14 == 0) {
        snprintf(acStack_940,0xff,"%s%s",auStack_a40,_DAT_6adc6bf8);
        iVar1 = FUN_35624b70(acStack_940);
        if (iVar1 < 0) {
          if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
             (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar2 < 1))
          goto LAB_356279f0;
          pcVar4 = "pclKeyDelete: Failed to init cache content. Error code :";
          goto LAB_35627ca8;
        }
      }
      iVar1 = persistence_delete_data(auStack_a40,auStack_ba0,param_2,&local_b20);
      if (((-1 < iVar1) || (_DAT_6ac9b200 == (char *)0x0)) ||
         ((*_DAT_6ac9b200 < '\x05' ||
          (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5), iVar2 < 1))))
      goto LAB_356279f0;
      pcVar4 = "pclKeyDelete: Failed to get key data. Error code :";
    }
  }
LAB_35627ca8:
  dlt_user_log_write_string(auStack_840,pcVar4);
  dlt_user_log_write_int(auStack_840,iVar1);
  dlt_user_log_write_finish(auStack_840);
LAB_356279f0:
  iVar2 = pclUnlockOpMutex();
  if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"pclKeyDelete: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return iVar1;
}



//==== pclKeyGetSize @ 35627e1c size=644

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyGetSize(uint param_1,uint param_2,int param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  undefined1 auStack_838 [2076];
  
  uVar3 = 1 - param_2;
  if (1 < param_2) {
    uVar3 = 0;
  }
  if (0xff < param_1) {
    uVar3 = uVar3 | 1;
  }
  if ((uVar3 == 0) && (0xffffffd < param_3 + 0x10000000U && param_3 != -2)) {
    if ((_DAT_6ac9b200 != (char *)0x0) &&
       (('\x04' < *_DAT_6ac9b200 &&
        (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,5), 0 < iVar1)))) {
      dlt_user_log_write_string(auStack_838,"pclKeyGetSize: resource_id=");
      dlt_user_log_write_string(auStack_838,param_2);
      dlt_user_log_write_string(auStack_838,"ldbid=");
      dlt_user_log_write_uint(auStack_838,param_1);
      dlt_user_log_write_string(auStack_838,"user_no=");
      dlt_user_log_write_uint(auStack_838,param_3);
      dlt_user_log_write_string(auStack_838,"seat_no=");
      dlt_user_log_write_uint(auStack_838,param_4);
      dlt_user_log_write_finish(auStack_838);
    }
    iVar1 = pclLockOpMutex();
    if (iVar1 < 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_838,"pclKeyGetSize: Failed to lock PCL operation mutex.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    else {
      iVar1 = FUN_35624fa8(param_1,param_2,param_3,param_4);
      if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x01' < *_DAT_6ac9b200 &&
          (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar2)))) {
        dlt_user_log_write_string
                  (auStack_838,"pclKeyGetSize: Failed to get data size. Error code :");
        dlt_user_log_write_int(auStack_838,iVar1);
        dlt_user_log_write_finish(auStack_838);
      }
      iVar2 = pclUnlockOpMutex();
      if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar2)))) {
        dlt_user_log_write_string
                  (auStack_838,"pclKeyGetSize: Failed to unlock PCL operation mutex.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"pclKeyGetSize: Invalid argument.");
      dlt_user_log_write_finish(auStack_838);
    }
    iVar1 = -0x3eb;
  }
  return iVar1;
}



//==== pclKeyReadData @ 356280c8 size=716

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyReadData(uint param_1,uint param_2,int param_3,undefined4 param_4,int param_5,int param_6)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  undefined1 auStack_830 [2072];
  
  uVar3 = 1 - param_2;
  if (1 < param_2) {
    uVar3 = 0;
  }
  if (0xff < param_1) {
    uVar3 = uVar3 | 1;
  }
  if (uVar3 == 0) {
    iVar1 = 0;
    if (param_5 != 0) {
      iVar1 = param_6;
    }
    if (((param_5 != 0 && param_6 != 0) && -1 < iVar1) &&
       (0xffffffd < param_3 + 0x10000000U && param_3 != -2)) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"pclKeyReadData: resource_id=");
          dlt_user_log_write_string(auStack_830,param_2);
          dlt_user_log_write_string(auStack_830,"ldbid=");
          dlt_user_log_write_uint(auStack_830,param_1);
          dlt_user_log_write_string(auStack_830,"user_no=");
          dlt_user_log_write_uint(auStack_830,param_3);
          dlt_user_log_write_string(auStack_830,"seat_no=");
          dlt_user_log_write_uint(auStack_830,param_4);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      iVar1 = pclLockOpMutex();
      if (iVar1 < 0) {
        if (_DAT_6ac9b200 == (char *)0x0) {
          return iVar1;
        }
        if (*_DAT_6ac9b200 < '\x02') {
          return iVar1;
        }
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
        if (iVar2 < 1) {
          return iVar1;
        }
        dlt_user_log_write_string(auStack_830,"pclKeyReadData: Failed to lock PCL operation mutex.")
        ;
        dlt_user_log_write_finish(auStack_830);
        return iVar1;
      }
      iVar1 = FUN_356253ac(param_1,param_2,param_3,param_4,param_5,param_6);
      if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_830,"pclKeyReadData: Failed to read data. Error code :")
          ;
          dlt_user_log_write_int(auStack_830,iVar1);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      iVar2 = pclUnlockOpMutex();
      if (-1 < iVar2) {
        return iVar1;
      }
      if (_DAT_6ac9b200 == (char *)0x0) {
        return iVar1;
      }
      if (*_DAT_6ac9b200 < '\x03') {
        return iVar1;
      }
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,3);
      if (iVar2 < 1) {
        return iVar1;
      }
      dlt_user_log_write_string(auStack_830,"pclKeyReadData: Failed to unlock PCL operation mutex.")
      ;
      dlt_user_log_write_finish(auStack_830);
      return iVar1;
    }
  }
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"pclKeyReadData: Invalid argument.");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return -0x3eb;
}



//==== pclKeyWriteData @ 356283bc size=716

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyWriteData(uint param_1,uint param_2,int param_3,undefined4 param_4,int param_5,int param_6
                   )

{
  int iVar1;
  int iVar2;
  uint uVar3;
  undefined1 auStack_830 [2072];
  
  uVar3 = 1 - param_2;
  if (1 < param_2) {
    uVar3 = 0;
  }
  if (0xff < param_1) {
    uVar3 = uVar3 | 1;
  }
  if (uVar3 == 0) {
    iVar1 = 0;
    if (param_5 != 0) {
      iVar1 = param_6;
    }
    if (((param_5 != 0 && param_6 != 0) && -1 < iVar1) &&
       (0xffffffd < param_3 + 0x10000000U && param_3 != -2)) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"pclKeyWriteData: resource_id=");
          dlt_user_log_write_string(auStack_830,param_2);
          dlt_user_log_write_string(auStack_830,"ldbid=");
          dlt_user_log_write_uint(auStack_830,param_1);
          dlt_user_log_write_string(auStack_830,"user_no=");
          dlt_user_log_write_uint(auStack_830,param_3);
          dlt_user_log_write_string(auStack_830,"seat_no=");
          dlt_user_log_write_uint(auStack_830,param_4);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      iVar1 = pclLockOpMutex();
      if (iVar1 < 0) {
        if (_DAT_6ac9b200 == (char *)0x0) {
          return iVar1;
        }
        if (*_DAT_6ac9b200 < '\x02') {
          return iVar1;
        }
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
        if (iVar2 < 1) {
          return iVar1;
        }
        dlt_user_log_write_string
                  (auStack_830,"pclKeyWriteData: Failed to lock PCL operation mutex.");
        dlt_user_log_write_finish(auStack_830);
        return iVar1;
      }
      iVar1 = FUN_3562581c(param_1,param_2,param_3,param_4,param_5,param_6);
      if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_830,"pclKeyWriteData: Failed to write data. Error code :");
          dlt_user_log_write_int(auStack_830,iVar1);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      iVar2 = pclUnlockOpMutex();
      if (-1 < iVar2) {
        return iVar1;
      }
      if (_DAT_6ac9b200 == (char *)0x0) {
        return iVar1;
      }
      if (*_DAT_6ac9b200 < '\x03') {
        return iVar1;
      }
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,3);
      if (iVar2 < 1) {
        return iVar1;
      }
      dlt_user_log_write_string
                (auStack_830,"pclKeyWriteData: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_830);
      return iVar1;
    }
  }
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"pclKeyWriteData: Invalid argument.");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return -0x3eb;
}



//==== pclKeyUnRegisterNotifyOnChange @ 356286b0 size=524

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyUnRegisterNotifyOnChange
              (uint param_1,uint param_2,uint param_3,undefined4 param_4,int param_5)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  undefined1 auStack_830 [2072];
  
  uVar3 = 1 - param_2;
  if (1 < param_2) {
    uVar3 = 0;
  }
  if (0xff < param_1) {
    uVar3 = uVar3 | 1;
  }
  if ((uVar3 == 0) && (param_5 != 0 && param_3 < 0xf0000000)) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,5);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"pclKeyUnRegisterNotifyOnChange: resource_id=");
        dlt_user_log_write_string(auStack_830,param_2);
        dlt_user_log_write_string(auStack_830,"ldbid=");
        dlt_user_log_write_uint(auStack_830,param_1);
        dlt_user_log_write_string(auStack_830,"user_no=");
        dlt_user_log_write_uint(auStack_830,param_3);
        dlt_user_log_write_string(auStack_830,"seat_no=");
        dlt_user_log_write_uint(auStack_830,param_4);
        dlt_user_log_write_finish(auStack_830);
      }
    }
    iVar1 = FUN_35625d68(param_1,param_2,param_3,param_4,param_5,1);
    if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x01' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_830,
                   "pclKeyUnRegisterNotifyOnChange: Failed to un-register from change notifications. Error code :"
                  );
        dlt_user_log_write_int(auStack_830,iVar1);
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"pclKeyUnRegisterNotifyOnChange: Invalid argument.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    iVar1 = -0x3eb;
  }
  return iVar1;
}



//==== pclKeyRegisterNotifyOnChange @ 356288dc size=524

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclKeyRegisterNotifyOnChange
              (uint param_1,uint param_2,uint param_3,undefined4 param_4,int param_5)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  undefined1 auStack_830 [2072];
  
  uVar3 = 1 - param_2;
  if (1 < param_2) {
    uVar3 = 0;
  }
  if (0xff < param_1) {
    uVar3 = uVar3 | 1;
  }
  if ((uVar3 == 0) && (param_5 != 0 && param_3 < 0xf0000000)) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,5);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"pclKeyRegisterNotifyOnChange: resource_id=");
        dlt_user_log_write_string(auStack_830,param_2);
        dlt_user_log_write_string(auStack_830,"ldbid=");
        dlt_user_log_write_uint(auStack_830,param_1);
        dlt_user_log_write_string(auStack_830,"user_no=");
        dlt_user_log_write_uint(auStack_830,param_3);
        dlt_user_log_write_string(auStack_830,"seat_no=");
        dlt_user_log_write_uint(auStack_830,param_4);
        dlt_user_log_write_finish(auStack_830);
      }
    }
    iVar1 = FUN_35625d68(param_1,param_2,param_3,param_4,param_5,0);
    if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x01' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_830,
                   "pclKeyRegisterNotifyOnChange: Failed to register for change notifications. Error code :"
                  );
        dlt_user_log_write_int(auStack_830,iVar1);
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"pclKeyRegisterNotifyOnChange: Invalid argument.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    iVar1 = -0x3eb;
  }
  return iVar1;
}



//==== FUN_35628b08 @ 35628b08 size=364

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_35628b08(char *param_1)

{
  char *pcVar1;
  int iVar2;
  int *piVar3;
  char acStack_928 [256];
  undefined1 auStack_828 [2072];
  
  snprintf(acStack_928,0xff,"%s",param_1);
  pcVar1 = strrchr(acStack_928,0x2f);
  if (pcVar1 == (char *)0x0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,3);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_828,
                   "pclFlushParentFolder: Failed to flush parent folder changes for file:");
        dlt_user_log_write_string(auStack_828,param_1);
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  else {
    *pcVar1 = '\0';
    iVar2 = open(acStack_928,0);
    if (iVar2 != -1) {
      fsync(iVar2);
      close(iVar2);
      return;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,3);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_828,"pclFlushParentFolder: Failed to open for sync folder");
        dlt_user_log_write_string(auStack_828,acStack_928);
        dlt_user_log_write_string(auStack_828,"Error :");
        piVar3 = __errno_location();
        pcVar1 = strerror(*piVar3);
        dlt_user_log_write_string(auStack_828,pcVar1);
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  return;
}



//==== FUN_35628c8c @ 35628c8c size=544

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_35628c8c(char *param_1)

{
  char *pcVar1;
  size_t sVar2;
  int iVar3;
  int *piVar4;
  int iVar5;
  int iVar6;
  undefined4 *puVar7;
  char **ppcVar8;
  undefined4 uStack_a9c;
  char *local_a98 [24];
  char acStack_a38 [256];
  char acStack_938 [256];
  undefined1 auStack_838 [2072];
  
  snprintf(acStack_a38,0xff,"%s",param_1);
  local_a98[0] = strtok(acStack_a38,"/\n");
  iVar5 = 1;
  ppcVar8 = local_a98;
  if (local_a98[0] != (char *)0x0) {
    while( true ) {
      pcVar1 = strtok((char *)0x0,"/\n");
      ppcVar8 = ppcVar8 + 1;
      *ppcVar8 = pcVar1;
      if (pcVar1 == (char *)0x0) break;
      iVar5 = iVar5 + 1;
      if (iVar5 == 0x18) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar5 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
          if (0 < iVar5) {
            dlt_user_log_write_string(auStack_838,"pclCreateInnerPath: Invalid file path (");
            dlt_user_log_write_string(auStack_838,param_1);
            dlt_user_log_write_string(auStack_838,")");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        return 0xffffffff;
      }
    }
  }
  memset(acStack_938,0,0xff);
  if (iVar5 != 1) {
    puVar7 = &uStack_a9c;
    iVar6 = 0;
    do {
      iVar6 = iVar6 + 1;
      sVar2 = strlen(acStack_938);
      memcpy(acStack_938 + sVar2,"/",2);
      puVar7 = puVar7 + 1;
      strncat(acStack_938,(char *)*puVar7,0xfe);
      iVar3 = mkdir(acStack_938,0x1e4);
      if (iVar3 < 0) {
        piVar4 = __errno_location();
        iVar3 = *piVar4;
        if (iVar3 != 0x11) {
          if (_DAT_6ac9b200 == (char *)0x0) {
            return 0xffffffff;
          }
          if (*_DAT_6ac9b200 < '\x02') {
            return 0xffffffff;
          }
          iVar5 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
          if (iVar5 < 1) {
            return 0xffffffff;
          }
          dlt_user_log_write_string(auStack_838,"pclCreateInnerPath: Failed to create path (");
          dlt_user_log_write_string(auStack_838,acStack_938);
          dlt_user_log_write_string(auStack_838,"). Error :");
          pcVar1 = strerror(iVar3);
          dlt_user_log_write_string(auStack_838,pcVar1);
          dlt_user_log_write_finish(auStack_838);
          return 0xffffffff;
        }
      }
    } while (iVar5 + -1 != iVar6);
  }
  return 0;
}



//==== FUN_35628ed0 @ 35628ed0 size=1012

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_35628ed0(undefined4 param_1,char *param_2,char *param_3)

{
  int iVar1;
  int iVar2;
  int iVar3;
  ssize_t sVar4;
  int *piVar5;
  char *pcVar6;
  undefined4 uVar7;
  stat sStack_890;
  undefined1 auStack_838 [2072];
  
  iVar1 = pclCreateFile();
  if (iVar1 == -1) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"pclFileGetDefaultDataToWt: Failed to create file :");
        dlt_user_log_write_string(auStack_838,param_1);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    return 0xffffffff;
  }
  memset(&sStack_890,0,0x58);
  iVar2 = open(param_2,0);
  if (iVar2 == -1) {
    iVar2 = open(param_3,0);
    if (iVar2 == -1) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_838,"pclFileGetDefaultDataToWt: No default data available for file :");
          dlt_user_log_write_string(auStack_838,param_1);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      uVar7 = 0xfffffc13;
      goto LAB_35628f84;
    }
    iVar3 = __fxstat(3,iVar2,&sStack_890);
    if (iVar3 == -1) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_838,"pclFileGetDefaultDataToWt: Failed to call fstat for file :");
          dlt_user_log_write_string(auStack_838,param_3);
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
    else {
      sVar4 = sendfile(iVar1,iVar2,(off_t *)0x0,sStack_890.st_size);
      if (sVar4 == -1) {
        if ((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) goto LAB_3562924c;
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        goto joined_r0x356292b0;
      }
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4), 0 < iVar3)) {
        pcVar6 = "pclFileGetDefaultDataToWt: Loaded factory-default data for file:";
        goto LAB_356290f8;
      }
    }
LAB_35628f78:
    uVar7 = 0;
  }
  else {
    iVar3 = __fxstat(3,iVar2,&sStack_890);
    if (iVar3 == -1) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_838,"pclFileGetDefaultDataToWt: Failed to call fstat for file :");
          dlt_user_log_write_string(auStack_838,param_2);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      goto LAB_35628f78;
    }
    sVar4 = sendfile(iVar1,iVar2,(off_t *)0x0,sStack_890.st_size);
    if (sVar4 != -1) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4), 0 < iVar3)) {
        pcVar6 = "pclFileGetDefaultDataToWt: Loaded configurable-default data for file :";
LAB_356290f8:
        dlt_user_log_write_string(auStack_838,pcVar6);
        dlt_user_log_write_string(auStack_838,param_1);
        dlt_user_log_write_finish(auStack_838);
      }
      goto LAB_35628f78;
    }
    if ((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) {
LAB_3562924c:
      uVar7 = 0xffffffff;
    }
    else {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
joined_r0x356292b0:
      if (0 < iVar3) {
        dlt_user_log_write_string
                  (auStack_838,
                   "pclFileGetDefaultDataToWt: Failed to copy configurable-default data. Error :");
        piVar5 = __errno_location();
        pcVar6 = strerror(*piVar5);
        dlt_user_log_write_string(auStack_838,pcVar6);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar7 = 0xffffffff;
    }
  }
  close(iVar2);
LAB_35628f84:
  close(iVar1);
  return uVar7;
}



//==== FUN_356292ec @ 356292ec size=272

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

__off_t FUN_356292ec(int param_1)

{
  int iVar1;
  int *piVar2;
  char *pcVar3;
  stat sStack_878;
  undefined1 auStack_820 [2072];
  
  iVar1 = __fxstat(3,param_1,&sStack_878);
  if (iVar1 == -1) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return 0xffffffff;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return 0xffffffff;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_820,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_820,"pclFileGetSizeByPath: fstat call failed. Error :");
      piVar2 = __errno_location();
      pcVar3 = strerror(*piVar2);
      dlt_user_log_write_string(auStack_820,pcVar3);
      dlt_user_log_write_finish(auStack_820);
    }
  }
  else {
    if ((sStack_878.st_mode & 0xf000) != 0x4000) {
      return sStack_878.st_size;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_820,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_820,"pclFileGetSizeByPath: Not a file descriptor.");
        dlt_user_log_write_finish(auStack_820);
      }
    }
  }
  return 0xffffffff;
}



//==== FUN_3562940c @ 3562940c size=652

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_3562940c(undefined4 param_1,undefined4 param_2)

{
  uint uVar1;
  uint uVar2;
  int iVar3;
  bool bVar4;
  undefined1 auStack_8b8 [64];
  undefined1 auStack_878 [64];
  undefined1 auStack_838 [2076];
  
  memset(auStack_8b8,0,0x40);
  memset(auStack_878,0,0x40);
  uVar1 = FUN_356292ec(param_1);
  uVar2 = FUN_356292ec(param_2);
  bVar4 = uVar1 == 0;
  if (-1 < (int)uVar1) {
    bVar4 = uVar1 == uVar2;
  }
  if (bVar4) {
    if (uVar1 != 0) {
      iVar3 = pclCalcCrc32Csum(param_1,auStack_8b8);
      if (iVar3 == 0) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,5);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_838,"pclFilesHaveSameContent: Checksum for file1 :");
            dlt_user_log_write_raw(auStack_838,auStack_8b8,0x40);
            dlt_user_log_write_finish(auStack_838);
          }
        }
        iVar3 = pclCalcCrc32Csum(param_2,auStack_878);
        if (iVar3 == 0) {
          if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,5);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_838,"pclFilesHaveSameContent: Checksum for file2 :")
              ;
              dlt_user_log_write_raw(auStack_838,auStack_878,0x40);
              dlt_user_log_write_finish(auStack_838);
            }
          }
          uVar1 = memcmp(auStack_8b8,auStack_878,0x40);
          if (uVar1 < 2) {
            return 1 - uVar1;
          }
          return 0;
        }
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
          if (0 < iVar3) {
            dlt_user_log_write_string
                      (auStack_838,"pclFilesHaveSameContent: Failed to get checksum for file2.");
            dlt_user_log_write_finish(auStack_838);
          }
        }
      }
      else if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_838,"pclFilesHaveSameContent: Failed to get checksum for file1.");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      return -1;
    }
    iVar3 = 1;
  }
  else {
    iVar3 = 0;
    if ((int)(uVar1 | uVar2) < 0) {
      if (_DAT_6ac9b200 == (char *)0x0) {
        return -1;
      }
      if (*_DAT_6ac9b200 < '\x02') {
        return -1;
      }
      iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (iVar3 < 1) {
        return -1;
      }
      dlt_user_log_write_string(auStack_838,"pclFilesHaveSameContent: Failed to get file sizes.");
      dlt_user_log_write_finish(auStack_838);
      return -1;
    }
  }
  return iVar3;
}



//==== FUN_356296b4 @ 356296b4 size=408

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356296b4(char *param_1)

{
  int iVar1;
  stat sStack_880;
  undefined1 auStack_828 [2076];
  
  if (param_1 == (char *)0x0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"pclCheckIfFileExists: Invalid parameters.");
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  else if (*param_1 == '/') {
    iVar1 = __lxstat(3,param_1,&sStack_880);
    if (iVar1 == 0) {
      if ((sStack_880.st_mode & 0xf000) != 0x4000) {
        return 1;
      }
      if (_DAT_6ac9b200 != (char *)0x0) {
        if (*_DAT_6ac9b200 < '\x02') {
          return 0;
        }
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_828,"pclCheckIfFileExists: Path is not a file (");
          dlt_user_log_write_string(auStack_828,param_1);
          dlt_user_log_write_string(auStack_828,")");
          dlt_user_log_write_finish(auStack_828);
        }
      }
    }
  }
  else if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"pclCheckIfFileExists: Not an absolute path (");
      dlt_user_log_write_string(auStack_828,param_1);
      dlt_user_log_write_string(auStack_828,")");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  return 0;
}



//==== FUN_35629868 @ 35629868 size=968

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_35629868(char *param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  int *piVar2;
  char *pcVar3;
  int iVar4;
  undefined1 auStack_830 [2072];
  
  iVar1 = FUN_356296b4(param_2);
  if (iVar1 == 0) {
    iVar1 = FUN_356296b4(param_3);
    if (iVar1 == 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,4), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_830,"pclFileGetDefaultDataToCache: No default content for file :");
        dlt_user_log_write_string(auStack_830,param_1);
        dlt_user_log_write_finish(auStack_830);
      }
      return 0xfffffc13;
    }
    iVar1 = pcocache_copy_file_from_wt_to_cache(0,param_3,param_1);
    if (iVar1 < 0) {
      if (_DAT_6ac9b200 == (char *)0x0) {
        return 0xfffffc14;
      }
      if (*_DAT_6ac9b200 < '\x02') {
        return 0xfffffc14;
      }
      iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
      if (iVar4 < 1) {
        return 0xfffffc14;
      }
      dlt_user_log_write_string
                (auStack_830,"pclFileGetDefaultDataToCache: Failed to copy file from wt (");
      dlt_user_log_write_string(auStack_830,param_3);
      dlt_user_log_write_string(auStack_830,") to cache (");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_string(auStack_830,"). Error code :");
      dlt_user_log_write_int(auStack_830,iVar1);
      dlt_user_log_write_finish(auStack_830);
      return 0xfffffc14;
    }
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"pclFileGetDefaultDataToCache: Copied file from wt (");
      dlt_user_log_write_string(auStack_830,param_3);
      dlt_user_log_write_string(auStack_830,") to cache (");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_string(auStack_830,")");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    iVar1 = pcocache_copy_file_from_wt_to_cache(0,param_2,param_1);
    if (iVar1 < 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar4)) {
        dlt_user_log_write_string
                  (auStack_830,"pclFileGetDefaultDataToCache: Failed to copy file from wt (");
        dlt_user_log_write_string(auStack_830,param_2);
        dlt_user_log_write_string(auStack_830,")to cache (");
        dlt_user_log_write_string(auStack_830,param_1);
        dlt_user_log_write_string(auStack_830,"). Error code :");
        dlt_user_log_write_int(auStack_830,iVar1);
        dlt_user_log_write_finish(auStack_830);
      }
      return 0xfffffc14;
    }
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"pclFileGetDefaultDataToCache: Copied file from wt (");
      dlt_user_log_write_string(auStack_830,param_2);
      dlt_user_log_write_string(auStack_830,")to cache (");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_string(auStack_830,")");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  iVar1 = chmod(param_1,0x1e4);
  if (((iVar1 == -1) && (_DAT_6ac9b200 != (char *)0x0)) &&
     (('\x02' < *_DAT_6ac9b200 &&
      (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,3), 0 < iVar1)))) {
    dlt_user_log_write_string
              (auStack_830,"pclFileGetDefaultDataToCache: Failed to set file permissions for file ")
    ;
    dlt_user_log_write_string(auStack_830,param_1);
    dlt_user_log_write_string(auStack_830," Error :");
    piVar2 = __errno_location();
    pcVar3 = strerror(*piVar2);
    dlt_user_log_write_string(auStack_830,pcVar3);
    dlt_user_log_write_finish(auStack_830);
  }
  return 0;
}



//==== pclFileClose @ 35629c74 size=2660

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclFileClose(int param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int *piVar5;
  char *pcVar6;
  char *pcVar7;
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  iVar2 = pclLockOpMutex();
  if (iVar2 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar2;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar2;
    }
    iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (iVar3 < 1) {
      return iVar2;
    }
    dlt_user_log_write_string(auStack_840,"pclFileClose: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_840);
    return iVar2;
  }
  iVar2 = pclCheckDataAccess();
  if (iVar2 < 0) {
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar3 < 1))
    goto LAB_35629d28;
    pcVar6 = "pclFileClose: Check for preconditions failed. Error code :";
  }
  else {
    if ((0xfe < param_1 - 1U) || (*(int *)(&DAT_6ac97970 + param_1 * 4) != 1)) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"pclFileClose: Invalid handle (");
          dlt_user_log_write_int(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,")");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar2 = -1000;
      goto LAB_35629d28;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"pclFileClose: fd =");
        dlt_user_log_write_int(auStack_840,param_1);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    if ((((*(int *)((undefined *)0x6ad0e228 + param_1 * 0x30c) != 1) &&
         (iVar2 = fsync(param_1), iVar2 == -1)) && (_DAT_6ac9b200 != (char *)0x0)) &&
       ('\x02' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"pclFileClose: Flush failed on fd =");
        dlt_user_log_write_int(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840,". Error :");
        piVar5 = __errno_location();
        pcVar6 = strerror(*piVar5);
        dlt_user_log_write_string(auStack_840,pcVar6);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar3 = param_1 * 0x30c;
    if (*(int *)(iVar3 + 0x6ad0e22c) != 0) {
      iVar2 = close(param_1);
      if (iVar2 == -1) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"pclFileCloseWt: Failed to close file handle");
            dlt_user_log_write_int(auStack_840,param_1);
            dlt_user_log_write_string(auStack_840,"Error :");
            piVar5 = __errno_location();
            pcVar6 = strerror(*piVar5);
            dlt_user_log_write_string(auStack_840,pcVar6);
            dlt_user_log_write_finish(auStack_840);
          }
          if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
             (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar2)) {
            dlt_user_log_write_string
                      (auStack_840,"pclFileClose: Failed to close wt file. Error code :");
            dlt_user_log_write_int(auStack_840,0xffffffff);
            dlt_user_log_write_finish(auStack_840);
          }
        }
LAB_3562a254:
        iVar2 = -1;
        goto LAB_35629d28;
      }
      if (*(int *)(iVar3 + 0x6ad0e230) != 0) {
        pcVar6 = (char *)(iVar3 + 0x6ad0e234);
        iVar2 = remove(pcVar6);
        if (((iVar2 == -1) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"pclFileCloseWt: Failed to delete backup file (");
            dlt_user_log_write_string(auStack_840,pcVar6);
            dlt_user_log_write_string(auStack_840,"). Error :");
            piVar5 = __errno_location();
            pcVar7 = strerror(*piVar5);
            dlt_user_log_write_string(auStack_840,pcVar7);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        pcVar7 = (char *)(param_1 * 0x30c + 0x6ad0e333);
        iVar2 = remove(pcVar7);
        if (((iVar2 == -1) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_840,"pclFileCloseWt: Failed to delete checksum file (");
            dlt_user_log_write_string(auStack_840,pcVar7);
            dlt_user_log_write_string(auStack_840,"). Error :");
            piVar5 = __errno_location();
            pcVar7 = strerror(*piVar5);
            dlt_user_log_write_string(auStack_840,pcVar7);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        FUN_35628b08(pcVar6);
      }
      iVar2 = 0;
LAB_35629fb4:
      DataMemoryBarrier(0xf);
      piVar5 = (int *)(&DAT_6ac97970 + param_1 * 4);
      do {
        bVar1 = (bool)hasExclusiveAccess(piVar5);
      } while (!bVar1);
      *piVar5 = *piVar5 + -1;
      DataMemoryBarrier(0xf);
      goto LAB_35629d28;
    }
    pcVar6 = (char *)(iVar3 + 0x6ad0e432);
    snprintf(acStack_940,0xff,"%s",pcVar6);
    iVar2 = pclGetPathWtForCache(acStack_940);
    if (iVar2 < 0) {
      if (_DAT_6ac9b200 == (char *)0x0) goto LAB_35629d28;
      if (*_DAT_6ac9b200 < '\x02') goto LAB_35629e98;
      iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string
                  (auStack_840,
                   "pclFileCloseCached: Failed to get wt path for cache path. Error code :");
        dlt_user_log_write_int(auStack_840,iVar2);
        dlt_user_log_write_finish(auStack_840);
      }
LAB_35629e94:
    }
    else {
      bVar1 = false;
      if (*(int *)((undefined *)0x6ad0e228 + iVar3) == 1) {
LAB_35629e4c:
        iVar3 = close(param_1);
        if (iVar3 == -1) {
          iVar2 = -1;
          if (_DAT_6ac9b200 == (char *)0x0) goto LAB_35629d28;
          if (*_DAT_6ac9b200 < '\x03') {
            goto LAB_35629e98;
          }
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
          if (0 < iVar2) {
            pcVar6 = "pclFileCloseCached: Failed to close cache file. Error:";
            goto LAB_3562a400;
          }
          goto LAB_3562a424;
        }
        if (bVar1) {
          iVar3 = pcocache_copy_file_from_cache_to_wt(pcVar6,acStack_940);
          if (iVar3 < 0) {
            if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
              iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
              if (0 < iVar2) {
                dlt_user_log_write_string
                          (auStack_840,"pclFileCloseCached: Failed to copy file from cache (");
                dlt_user_log_write_string(auStack_840,pcVar6);
                dlt_user_log_write_string(auStack_840,")to wt (");
                dlt_user_log_write_string(auStack_840,acStack_940);
                dlt_user_log_write_string(auStack_840,"). Error code :");
                dlt_user_log_write_int(auStack_840,iVar3);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar2 = -0x3ec;
          }
          else if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"pclFileCloseCached: Copied file from cache (");
              dlt_user_log_write_string(auStack_840,pcVar6);
              dlt_user_log_write_string(auStack_840,")to wt (");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_string(auStack_840,")");
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        else if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
          if (0 < iVar3) {
            dlt_user_log_write_string
                      (auStack_840,"pclFileCloseCached: Cache file NOT moved to wt (");
            dlt_user_log_write_string(auStack_840,pcVar6);
            dlt_user_log_write_string(auStack_840,")");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar3 = remove(pcVar6);
        if (iVar3 == -1) {
          piVar5 = __errno_location();
          iVar3 = *piVar5;
          if (iVar3 != 2) {
            iVar2 = -1;
          }
          if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
            iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
            if (0 < iVar4) {
              dlt_user_log_write_string
                        (auStack_840,"pclFileCloseCached: Failed to delete cache file (");
              dlt_user_log_write_string(auStack_840,pcVar6);
              dlt_user_log_write_string(auStack_840,"). Error :");
              pcVar6 = strerror(iVar3);
              dlt_user_log_write_string(auStack_840,pcVar6);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        if (-1 < iVar2) goto LAB_35629fb4;
        goto LAB_35629e94;
      }
      iVar4 = pcocache_file_exists_in_wt(acStack_940);
      if (iVar4 < 1) {
        if (iVar4 == 0) {
          bVar1 = true;
          goto LAB_35629e4c;
        }
        if (_DAT_6ac9b200 == (char *)0x0) goto LAB_3562a254;
        if (*_DAT_6ac9b200 < '\x02') {
          iVar2 = -1;
          goto LAB_35629e98;
        }
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_840,
                     "pclFileCloseCached: Failed to check file availability in wt for file :");
          dlt_user_log_write_string(auStack_840,pcVar6);
          dlt_user_log_write_finish(auStack_840);
        }
LAB_3562a424:
        iVar2 = -1;
      }
      else {
        iVar3 = open(acStack_940,*(int *)((undefined *)0x6ad0e228 + iVar3));
        if (iVar3 == -1) {
          iVar2 = -1;
          if (_DAT_6ac9b200 == (char *)0x0) goto LAB_35629d28;
          if (*_DAT_6ac9b200 < '\x02') goto LAB_35629e98;
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (iVar2 < 1) goto LAB_3562a424;
          pcVar6 = "pclFileCloseCached: Failed to open wt file. Error :";
LAB_3562a400:
          dlt_user_log_write_string(auStack_840,pcVar6);
          piVar5 = __errno_location();
          pcVar6 = strerror(*piVar5);
          dlt_user_log_write_string(auStack_840,pcVar6);
          dlt_user_log_write_finish(auStack_840);
          goto LAB_3562a424;
        }
        iVar4 = FUN_3562940c(iVar3,param_1);
        if (iVar4 == 0) {
          bVar1 = true;
LAB_35629e44:
          close(iVar3);
          goto LAB_35629e4c;
        }
        if (-1 < iVar4) goto LAB_35629e44;
        close(iVar3);
        iVar2 = iVar4;
      }
    }
LAB_35629e98:
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar3 < 1))
    goto LAB_35629d28;
    pcVar6 = "pclFileClose: Failed to close cache file. Error code :";
  }
  dlt_user_log_write_string(auStack_840,pcVar6);
  dlt_user_log_write_int(auStack_840,iVar2);
  dlt_user_log_write_finish(auStack_840);
LAB_35629d28:
  iVar3 = pclUnlockOpMutex();
  if (((iVar3 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"pclFileClose: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return iVar2;
}



//==== pclFileGetSize @ 3562a764 size=688

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclFileGetSize(int param_1)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_828 [2072];
  
  iVar1 = pclLockOpMutex();
  if (iVar1 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar1;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar1;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
    if (iVar2 < 1) {
      return iVar1;
    }
    dlt_user_log_write_string(auStack_828,"pclFileGetSize: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_828);
    return iVar1;
  }
  iVar1 = pclCheckDataAccess();
  if (iVar1 < 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_828,"pclFileGetSize: Check for preconditions failed. Error code :");
      dlt_user_log_write_int(auStack_828,iVar1);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else if ((param_1 - 1U < 0xff) && (*(int *)(&DAT_6ac97970 + param_1 * 4) == 1)) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,5), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"pclFileGetSize: fd =");
      dlt_user_log_write_int(auStack_828,param_1);
      dlt_user_log_write_finish(auStack_828);
    }
    iVar1 = FUN_356292ec(param_1);
    if (iVar1 < 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar2)) {
        dlt_user_log_write_string
                  (auStack_828,"pclFileGetSize: pcl_internFileGetSize call failed. Error :");
        dlt_user_log_write_int(auStack_828,iVar1);
        dlt_user_log_write_finish(auStack_828);
      }
      iVar2 = pclUnlockOpMutex();
      iVar1 = -1;
      goto joined_r0x3562a8d4;
    }
  }
  else {
    if ((_DAT_6ac9b200 != (char *)0x0) &&
       (('\x01' < *_DAT_6ac9b200 &&
        (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar1)))) {
      dlt_user_log_write_string(auStack_828,"pclFileGetSize: Invalid handle (");
      dlt_user_log_write_int(auStack_828,param_1);
      dlt_user_log_write_string(auStack_828,")");
      dlt_user_log_write_finish(auStack_828);
    }
    iVar1 = -1000;
  }
  iVar2 = pclUnlockOpMutex();
joined_r0x3562a8d4:
  if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
     (('\x02' < *_DAT_6ac9b200 &&
      (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,3), 0 < iVar2)))) {
    dlt_user_log_write_string(auStack_828,"pclFileGetSize: Failed to unlock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_828);
  }
  return iVar1;
}



//==== pclFileMapData @ 3562aa3c size=744

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void * pclFileMapData(void *param_1,size_t param_2,__off_t param_3,int param_4)

{
  int iVar1;
  int *piVar2;
  char *pcVar3;
  int iVar4;
  void *pvVar5;
  undefined1 auStack_838 [2072];
  
  iVar1 = pclLockOpMutex();
  if (iVar1 < 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"pclFileMapData: Failed to lock PCL operation mutex.")
        ;
        dlt_user_log_write_finish(auStack_838);
      }
    }
    return (void *)0x0;
  }
  iVar1 = pclCheckDataAccess();
  if (iVar1 < 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar4) {
        dlt_user_log_write_string
                  (auStack_838,"pclFileMapData: Check for preconditions failed. Error code :");
        dlt_user_log_write_int(auStack_838,iVar1);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    if (iVar1 == -2) {
      pvVar5 = (void *)0xfffffffe;
    }
    else {
      pvVar5 = (void *)0x0;
    }
  }
  else if ((param_4 - 1U < 0xff) && (*(int *)(&DAT_6ac97970 + param_4 * 4) == 1)) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,5);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"pclFileMapData: fd =");
        dlt_user_log_write_int(auStack_838,param_4);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    pvVar5 = mmap(param_1,param_2,3,1,param_4,param_3);
    if (((pvVar5 == (void *)0xffffffff) && (_DAT_6ac9b200 != (char *)0x0)) &&
       ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"pclFileMapData: mmap call failed. Error :");
        piVar2 = __errno_location();
        pcVar3 = strerror(*piVar2);
        dlt_user_log_write_string(auStack_838,pcVar3);
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"pclFileMapData: Invalid handle fd =");
        dlt_user_log_write_int(auStack_838,param_4);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    pvVar5 = (void *)0x0;
  }
  iVar1 = pclUnlockOpMutex();
  if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"pclFileMapData: Failed to unlock PCL operation mutex.")
      ;
      dlt_user_log_write_finish(auStack_838);
    }
  }
  return pvVar5;
}



//==== pclFileOpen @ 3562ad48 size=5052

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclFileOpen(uint param_1,char *param_2,int param_3,undefined4 param_4)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  char *pcVar5;
  int *piVar6;
  int iVar7;
  undefined1 auStack_10a0 [128];
  uint local_1020;
  int local_101c;
  undefined4 local_1018;
  int local_1014;
  int local_100c;
  int local_1008;
  char acStack_f40 [256];
  char acStack_e40 [256];
  char acStack_d40 [256];
  char acStack_c40 [256];
  char acStack_b40 [256];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  uVar4 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    uVar4 = 0;
  }
  if (0xff < param_1) {
    uVar4 = uVar4 | 1;
  }
  if ((uVar4 != 0) || (param_3 + 0x10000000U < 0xffffffe || param_3 == -2)) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"pclFileOpen: Invalid argument.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return -0x3eb;
  }
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"pclFileOpen: resource_id=");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"ldbid=");
      dlt_user_log_write_uint(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"user_no=");
      dlt_user_log_write_uint(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,"seat_no=");
      dlt_user_log_write_uint(auStack_840,param_4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar2 = pclLockOpMutex();
  if (iVar2 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar2;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar2;
    }
    iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (iVar7 < 1) {
      return iVar2;
    }
    dlt_user_log_write_string(auStack_840,"pclFileOpen: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_840);
    return iVar2;
  }
  iVar2 = pclCheckDataAccess();
  if (iVar2 < 0) {
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar7 < 1))
    goto LAB_3562af04;
    pcVar5 = "pclFileOpen: Check for preconditions failed. Error code :";
LAB_3562b4b8:
    dlt_user_log_write_string(auStack_840,pcVar5);
    dlt_user_log_write_int(auStack_840,iVar2);
    dlt_user_log_write_finish(auStack_840);
  }
  else {
    memset(auStack_10a0,0,0x80);
    memset(acStack_f40,0,0xff);
    local_1020 = param_1;
    local_101c = param_3;
    local_1018 = param_4;
    iVar2 = get_db_context(&local_1020,param_2,1,auStack_10a0,acStack_f40);
    if (iVar2 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar7) {
          dlt_user_log_write_string(auStack_840,"pclFileOpen: No database context for resource_id=")
          ;
          dlt_user_log_write_string(auStack_840,param_2);
          dlt_user_log_write_string(auStack_840,"ldbid=");
          dlt_user_log_write_uint(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"user_no=");
          dlt_user_log_write_uint(auStack_840,param_3);
          dlt_user_log_write_string(auStack_840,"seat_no=");
          dlt_user_log_write_uint(auStack_840,param_4);
          pcVar5 = " Error code :";
          goto LAB_3562b4b8;
        }
      }
    }
    else {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"pclFileOpen: dbKey=");
          dlt_user_log_write_string(auStack_840,auStack_10a0);
          dlt_user_log_write_string(auStack_840,"dbPath=");
          dlt_user_log_write_string(auStack_840,acStack_f40);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      if (local_100c == 1) {
        snprintf(acStack_e40,0xff,_DAT_6adc6b9c,(undefined *)0x6ac9a5a0,"");
        snprintf(acStack_d40,0xff,"%s%s/%s",acStack_e40,"/configurableDefaultData",param_2);
        snprintf(acStack_c40,0xff,"%s%s/%s",acStack_e40,"/defaultData",param_2);
        if (local_1014 == 0) {
          if (_DAT_6ac9a590 == 0) {
            iVar2 = pcocache_init((undefined *)0x6ac9a5a0);
            if (-1 < iVar2) {
              if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                if (0 < iVar2) {
                  dlt_user_log_write_string
                            (auStack_840,"pclFileOpenCached: Initialized PersComCache.");
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              _DAT_6ac9a590 = 1;
              goto LAB_3562b1d8;
            }
            if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
              iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
              if (0 < iVar7) {
                dlt_user_log_write_string
                          (auStack_840,
                           "pclFileOpenCached: Failed to initialize PersComCache. Error code :");
                dlt_user_log_write_int(auStack_840,iVar2);
                dlt_user_log_write_finish(auStack_840);
              }
            }
LAB_3562baac:
            iVar2 = -0x3ec;
LAB_3562b314:
            if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
               (iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar7))
            {
              pcVar5 = "pclFileOpen: Failed to open cache file. Error code :";
              goto LAB_3562b4b8;
            }
          }
          else {
LAB_3562b1d8:
            iVar2 = FUN_35628c8c(acStack_f40);
            if (iVar2 < 0) {
              if (_DAT_6ac9b200 != (char *)0x0) {
                if (('\x01' < *_DAT_6ac9b200) &&
                   (iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2),
                   0 < iVar7)) {
                  pcVar5 = 
                  "pclFileOpenCached: Failed to create inner folders in cache. Error code :";
LAB_3562b634:
                  dlt_user_log_write_string(auStack_840,pcVar5);
                  dlt_user_log_write_int(auStack_840,iVar2);
                  dlt_user_log_write_finish(auStack_840);
                }
                goto LAB_3562b314;
              }
            }
            else {
              snprintf(acStack_940,0xff,"%s",acStack_f40);
              iVar2 = pclGetPathWtForCache(acStack_940);
              if (iVar2 < 0) {
                if (_DAT_6ac9b200 != (char *)0x0) {
                  if (('\x01' < *_DAT_6ac9b200) &&
                     (iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2),
                     0 < iVar7)) {
                    pcVar5 = "pclFileOpenCached: Failed to get wt path for cache path. Error code :"
                    ;
                    goto LAB_3562b634;
                  }
                  goto LAB_3562b314;
                }
              }
              else {
                iVar2 = FUN_35628c8c(acStack_940);
                if (iVar2 < 0) {
                  if (_DAT_6ac9b200 != (char *)0x0) {
                    if (('\x01' < *_DAT_6ac9b200) &&
                       (iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2),
                       0 < iVar7)) {
                      pcVar5 = 
                      "pclFileOpenCached: Failed to create inner folders in wt. Error code :";
                      goto LAB_3562b634;
                    }
                    goto LAB_3562b314;
                  }
                }
                else {
                  iVar2 = pcocache_file_exists_in_wt(acStack_940);
                  if (iVar2 < 1) {
                    if (iVar2 == 0) {
                      iVar2 = FUN_35629868(acStack_f40,acStack_d40,acStack_c40);
                      if (-1 < iVar2) goto LAB_3562b268;
                      if (iVar2 == -0x3ed) {
                        iVar2 = pclCreateFile(acStack_f40);
                        if (iVar2 == -1) {
                          if (_DAT_6ac9b200 == (char *)0x0) goto LAB_3562c1f0;
                          if (*_DAT_6ac9b200 < '\x02') {
                            iVar2 = -0x3ee;
                          }
                          else {
                            iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                            if (0 < iVar2) {
                              dlt_user_log_write_string
                                        (auStack_840,"pclFileOpenCached: Failed to create file: ");
                              dlt_user_log_write_string(auStack_840,acStack_f40);
                              dlt_user_log_write_finish(auStack_840);
                            }
                            iVar2 = -0x3ee;
                          }
                          goto LAB_3562b314;
                        }
                        goto LAB_3562b288;
                      }
                      if (_DAT_6ac9b200 != (char *)0x0) {
                        if (*_DAT_6ac9b200 < '\x02') goto LAB_3562bab8;
                        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                        if (0 < iVar2) {
                          pcVar5 = "pclFileOpenCached: Failed to get default data for file :";
                          goto LAB_3562b76c;
                        }
                        goto LAB_3562b784;
                      }
                    }
                    else if (_DAT_6ac9b200 != (char *)0x0) {
                      if (*_DAT_6ac9b200 < '\x02') {
LAB_3562bab8:
                        iVar2 = -1;
                      }
                      else {
                        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                        if (0 < iVar2) {
                          pcVar5 = 
                          "pclFileOpenCached: Failed to check the file availability in wt for file :"
                          ;
LAB_3562b76c:
                          dlt_user_log_write_string(auStack_840,pcVar5);
                          dlt_user_log_write_string(auStack_840,acStack_f40);
                          dlt_user_log_write_finish(auStack_840);
                        }
LAB_3562b784:
                        iVar2 = -1;
                      }
                      goto LAB_3562b314;
                    }
                    iVar2 = -1;
                  }
                  else {
                    iVar2 = pcocache_copy_file_from_wt_to_cache(0,acStack_940,acStack_f40);
                    if (-1 < iVar2) {
                      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                        if (0 < iVar2) {
                          dlt_user_log_write_string
                                    (auStack_840,"pclFileOpenCached: Copied file from wt (");
                          dlt_user_log_write_string(auStack_840,acStack_940);
                          dlt_user_log_write_string(auStack_840,")to cache (");
                          dlt_user_log_write_string(auStack_840,acStack_f40);
                          dlt_user_log_write_string(auStack_840,")");
                          dlt_user_log_write_finish(auStack_840);
                        }
                      }
LAB_3562b268:
                      iVar2 = pclGetPosixPermission(local_1008);
                      iVar2 = open(acStack_f40,iVar2);
                      if (iVar2 == -1) {
                        if (_DAT_6ac9b200 == (char *)0x0) goto LAB_3562c10c;
                        if (*_DAT_6ac9b200 < '\x02') {
                          iVar2 = -0x3ef;
                        }
                        else {
                          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                          if (0 < iVar2) {
                            dlt_user_log_write_string
                                      (auStack_840,"pclFileOpenCached: Failed to open file: ");
                            dlt_user_log_write_string(auStack_840,acStack_f40);
                            dlt_user_log_write_finish(auStack_840);
                          }
                          iVar2 = -0x3ef;
                        }
                      }
                      else {
LAB_3562b288:
                        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                          iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                          if (0 < iVar7) {
                            dlt_user_log_write_string(auStack_840,"pclFileOpenCached: handle =");
                            dlt_user_log_write_int(auStack_840,iVar2);
                            dlt_user_log_write_finish(auStack_840);
                          }
                        }
                        iVar7 = iVar2;
                        if (iVar2 - 1U < 0xff) {
                          iVar3 = iVar2 * 0x30c;
                          memset((undefined *)0x6ad0e228 + iVar3,0,0x30c);
                          *(int *)((undefined *)0x6ad0e228 + iVar3) = local_1008;
                          *(undefined4 *)(iVar3 + 0x6ad0e22c) = 0;
                          snprintf((char *)(iVar3 + 0x6ad0e432),0xff,"%s",acStack_f40);
                          DataMemoryBarrier(0xf);
                          piVar6 = (int *)(&DAT_6ac97970 + iVar2 * 4);
                          do {
                            bVar1 = (bool)hasExclusiveAccess(piVar6);
                          } while (!bVar1);
                          *piVar6 = *piVar6 + 1;
                          goto LAB_3562b808;
                        }
                        if (iVar2 < 0x100) {
                          if (-1 < iVar2) goto LAB_3562b5e8;
                        }
                        else {
                          if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
                            iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                            if (0 < iVar7) {
                              dlt_user_log_write_string
                                        (auStack_840,"pclFileOpenCached: Handle value out of range."
                                        );
                              dlt_user_log_write_finish(auStack_840);
                            }
                          }
                          close(iVar2);
                          iVar2 = -4;
                        }
                      }
                      goto LAB_3562b314;
                    }
                    if (_DAT_6ac9b200 != (char *)0x0) {
                      if (*_DAT_6ac9b200 < '\x02') goto LAB_3562baac;
                      iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                      if (0 < iVar7) {
                        dlt_user_log_write_string
                                  (auStack_840,"pclFileOpenCached: Failed to copy file from wt (");
                        dlt_user_log_write_string(auStack_840,acStack_940);
                        dlt_user_log_write_string(auStack_840,")to cache (");
                        dlt_user_log_write_string(auStack_840,acStack_f40);
                        dlt_user_log_write_string(auStack_840,"). Error code :");
                        dlt_user_log_write_int(auStack_840,iVar2);
                        dlt_user_log_write_finish(auStack_840);
                      }
                      iVar2 = -0x3ec;
                      goto LAB_3562b314;
                    }
                    iVar2 = -0x3ec;
                  }
                }
              }
            }
          }
        }
        else {
          iVar7 = pclGetPosixPermission(local_1008);
          if (local_1008 != 1) {
            iVar2 = pclBackupNeeded(acStack_f40);
            if (iVar2 == 0) {
              if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                if (0 < iVar2) {
                  dlt_user_log_write_string
                            (auStack_840,
                             "pclFileOpenWt: Consistency check skipped. The file is in the blacklist."
                            );
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              goto LAB_3562b3d0;
            }
            snprintf(acStack_b40,0xff,"%s",acStack_f40 + _DAT_6ac7c6e0);
            pcVar5 = _DAT_6ac828c0;
            snprintf(acStack_a40,0xff,"%s%s%s",_DAT_6ac828c0,acStack_b40,_DAT_6ac828b8);
            snprintf(acStack_940,0xff,"%s%s%s",_DAT_6ac828c0,acStack_b40,_DAT_6ac828b0,pcVar5);
            iVar2 = pclVerifyConsistency(acStack_f40,acStack_a40,acStack_940,iVar7);
            if (iVar2 == -1) {
              if (_DAT_6ac9b200 == (char *)0x0) goto LAB_3562af04;
              if ('\x01' < *_DAT_6ac9b200) {
                iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                if (0 < iVar7) {
                  dlt_user_log_write_string
                            (auStack_840,
                             "pclFileOpenWt: File inconsistent. Recovery  N O T  possible!");
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              goto LAB_3562b478;
            }
            bVar1 = true;
            if (iVar2 < 1) {
              if (iVar2 != 0) goto LAB_3562b478;
              goto LAB_3562b3d4;
            }
LAB_3562b3ec:
            if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
              iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
              if (0 < iVar7) {
                dlt_user_log_write_string(auStack_840,"pclFileOpenWt: handle =");
                dlt_user_log_write_int(auStack_840,iVar2);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar7 = iVar2;
            if (0xfe < iVar2 - 1U) {
              if (0xff < iVar2) {
                if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
                  iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                  if (0 < iVar7) {
                    dlt_user_log_write_string
                              (auStack_840,"pclFileOpenWt: Handle value out of range.");
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
                close(iVar2);
                iVar2 = -4;
LAB_3562b478:
                if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
                   (iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2),
                   0 < iVar7)) {
                  pcVar5 = "pclFileOpen: Failed to open wt file. Error code :";
                  goto LAB_3562b4b8;
                }
                goto LAB_3562af04;
              }
              if (iVar2 < 0) goto LAB_3562b478;
LAB_3562b5e8:
              iVar2 = iVar7;
              goto LAB_3562af08;
            }
            iVar3 = iVar2 * 0x30c;
            memset((undefined *)0x6ad0e228 + iVar3,0,0x30c);
            *(int *)((undefined *)0x6ad0e228 + iVar3) = local_1008;
            *(undefined4 *)(iVar3 + 0x6ad0e22c) = 1;
            snprintf((char *)(iVar3 + 0x6ad0e432),0xff,"%s",acStack_f40);
            if (bVar1) {
              strcpy((char *)(iVar3 + 0x6ad0e234),acStack_a40);
              strcpy((char *)(iVar3 + 0x6ad0e333),acStack_940);
            }
            DataMemoryBarrier(0xf);
            piVar6 = (int *)(&DAT_6ac97970 + iVar2 * 4);
            do {
              bVar1 = (bool)hasExclusiveAccess(piVar6);
            } while (!bVar1);
            *piVar6 = *piVar6 + 1;
LAB_3562b808:
            DataMemoryBarrier(0xf);
            iVar2 = iVar7;
            goto LAB_3562af08;
          }
          if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
            iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
            if (0 < iVar2) {
              dlt_user_log_write_string
                        (auStack_840,
                         "pclFileOpenWt: Consistency check skipped. The file is read-only.");
              dlt_user_log_write_finish(auStack_840);
            }
          }
LAB_3562b3d0:
          bVar1 = false;
LAB_3562b3d4:
          iVar2 = open(acStack_f40,iVar7);
          if (iVar2 != -1) goto LAB_3562b3ec;
          piVar6 = __errno_location();
          iVar3 = *piVar6;
          if (iVar3 != 2) {
            if (_DAT_6ac9b200 == (char *)0x0) goto LAB_3562af04;
            if ('\x01' < *_DAT_6ac9b200) {
              iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
              if (0 < iVar7) {
                dlt_user_log_write_string(auStack_840,"pclFileOpenWt: Failed to open file :");
                dlt_user_log_write_string(auStack_840,acStack_f40);
                dlt_user_log_write_string(auStack_840,"Error :");
                pcVar5 = strerror(iVar3);
                dlt_user_log_write_string(auStack_840,pcVar5);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            goto LAB_3562b478;
          }
          if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"pclFileOpenWt: File not found :");
              dlt_user_log_write_string(auStack_840,acStack_f40);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          if (local_101c == -1) {
            iVar2 = pclCreateFile(acStack_f40);
            if (iVar2 != -1) goto LAB_3562b3ec;
            if (_DAT_6ac9b200 != (char *)0x0) {
              if (*_DAT_6ac9b200 < '\x02') {
LAB_3562c1fc:
                iVar2 = -0x3ee;
              }
              else {
                iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                if (0 < iVar2) {
                  pcVar5 = "pclFileOpenWt: Failed to create configurable-default file: ";
LAB_3562c0e4:
                  dlt_user_log_write_string(auStack_840,pcVar5);
                  dlt_user_log_write_string(auStack_840,acStack_f40);
                  dlt_user_log_write_finish(auStack_840);
                }
LAB_3562c0fc:
                iVar2 = -0x3ee;
              }
              goto LAB_3562b478;
            }
LAB_3562c1f0:
            iVar2 = -0x3ee;
            goto LAB_3562af04;
          }
          iVar3 = FUN_35628ed0(acStack_f40,acStack_d40,acStack_c40);
          if (iVar3 < 0) {
            if (iVar3 != -0x3ed) {
              if (_DAT_6ac9b200 == (char *)0x0) goto LAB_3562af04;
              if ('\x01' < *_DAT_6ac9b200) {
                iVar7 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                if (0 < iVar7) {
                  dlt_user_log_write_string
                            (auStack_840,"pclFileOpenWt: Failed to get default data for file :");
                  dlt_user_log_write_string(auStack_840,acStack_f40);
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              goto LAB_3562b478;
            }
            iVar2 = pclCreateFile(acStack_f40);
            if (iVar2 == -1) {
              if (_DAT_6ac9b200 != (char *)0x0) {
                if (*_DAT_6ac9b200 < '\x02') goto LAB_3562c1fc;
                iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                if (0 < iVar2) {
                  pcVar5 = "pclFileOpenWt: Failed to create file: ";
                  goto LAB_3562c0e4;
                }
                goto LAB_3562c0fc;
              }
              goto LAB_3562c1f0;
            }
            goto LAB_3562b3ec;
          }
          iVar2 = open(acStack_f40,iVar7);
          if (iVar2 != -1) goto LAB_3562b3ec;
          if (_DAT_6ac9b200 != (char *)0x0) {
            if (*_DAT_6ac9b200 < '\x02') {
              iVar2 = -0x3ef;
            }
            else {
              iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
              if (0 < iVar2) {
                dlt_user_log_write_string(auStack_840,"pclFileOpenWt: Failed to open file :");
                dlt_user_log_write_string(auStack_840,acStack_f40);
                dlt_user_log_write_string(auStack_840,"Error :");
                pcVar5 = strerror(*piVar6);
                dlt_user_log_write_string(auStack_840,pcVar5);
                dlt_user_log_write_finish(auStack_840);
              }
              iVar2 = -0x3ef;
            }
            goto LAB_3562b478;
          }
LAB_3562c10c:
          iVar2 = -0x3ef;
        }
      }
      else {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"pclFileOpen: The resource is not a file.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar2 = -0x26;
      }
    }
  }
LAB_3562af04:
  iVar7 = -1;
LAB_3562af08:
  iVar3 = pclUnlockOpMutex();
  if (((iVar3 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"pclFileOpen: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (iVar2 < 0) {
    iVar7 = iVar2;
  }
  return iVar7;
}



//==== pclFileReadData @ 3562c214 size=980

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

size_t pclFileReadData(int param_1,void *param_2,size_t param_3)

{
  int iVar1;
  int *piVar2;
  char *pcVar3;
  size_t sVar4;
  size_t unaff_r7;
  undefined1 auStack_838 [2072];
  
  sVar4 = 0;
  if (param_2 != (void *)0x0) {
    sVar4 = param_3;
  }
  if ((param_2 != (void *)0x0 && param_3 != 0) && -1 < (int)sVar4) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,5), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"pclFileReadData: buffer_size=");
      dlt_user_log_write_int(auStack_838,param_3);
      dlt_user_log_write_finish(auStack_838);
    }
    sVar4 = pclLockOpMutex();
    if ((int)sVar4 < 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_838,"pclFileReadData: Failed to lock PCL operation mutex.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    else {
      sVar4 = pclCheckDataAccess();
      if ((int)sVar4 < 0) {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
           (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar1)) {
          dlt_user_log_write_string
                    (auStack_838,"pclFileReadData: Check for preconditions failed. Error code :");
          dlt_user_log_write_int(auStack_838,sVar4);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      else if ((param_1 - 1U < 0xff) && (*(int *)(&DAT_6ac97970 + param_1 * 4) == 1)) {
        if ((_DAT_6ac9b200 != (char *)0x0) &&
           (('\x04' < *_DAT_6ac9b200 &&
            (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,5), 0 < iVar1))))
        {
          dlt_user_log_write_string(auStack_838,"pclFileReadData: fd =");
          dlt_user_log_write_int(auStack_838,param_1);
          dlt_user_log_write_finish(auStack_838);
        }
        unaff_r7 = read(param_1,param_2,param_3);
        if (unaff_r7 == 0xffffffff) {
          if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
             (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar1)) {
            dlt_user_log_write_string
                      (auStack_838,"pclFileReadData: Failed to read file content. Error :");
            piVar2 = __errno_location();
            pcVar3 = strerror(*piVar2);
            dlt_user_log_write_string(auStack_838,pcVar3);
            dlt_user_log_write_finish(auStack_838);
          }
          sVar4 = 0xffffffff;
        }
        else if (((unaff_r7 != param_3) && (_DAT_6ac9b200 != (char *)0x0)) &&
                (('\x04' < *_DAT_6ac9b200 &&
                 (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,5), 0 < iVar1
                 )))) {
          dlt_user_log_write_string(auStack_838,"pclFileReadData: Different number of bytes read :")
          ;
          dlt_user_log_write_int(auStack_838,unaff_r7);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      else {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
           (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_838,"pclFileReadData: Invalid handle fd =");
          dlt_user_log_write_int(auStack_838,param_1);
          dlt_user_log_write_finish(auStack_838);
        }
        sVar4 = 0xfffffc18;
      }
      iVar1 = pclUnlockOpMutex();
      if ((((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) &&
         (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_838,"pclFileReadData: Failed to unlock PCL operation mutex.");
        dlt_user_log_write_finish(auStack_838);
      }
      if (-1 < (int)sVar4) {
        return unaff_r7;
      }
    }
  }
  else {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"pclFileReadData: Invalid parameter.");
      dlt_user_log_write_finish(auStack_838);
    }
    sVar4 = 0xfffffc15;
  }
  return sVar4;
}



//==== pclFileRemove @ 3562c618 size=2288

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclFileRemove(uint param_1,uint param_2,int param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  int *piVar3;
  uint uVar4;
  char *pcVar5;
  undefined1 auStack_da0 [128];
  uint local_d20;
  int local_d1c;
  undefined4 local_d18;
  int local_d14;
  int local_d0c;
  char acStack_c40 [256];
  char acStack_b40 [256];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  uVar4 = 1 - param_2;
  if (1 < param_2) {
    uVar4 = 0;
  }
  if (0xff < param_1) {
    uVar4 = uVar4 | 1;
  }
  if ((uVar4 != 0) || (param_3 + 0x10000000U < 0xffffffe || param_3 == -2)) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"pclFileRemove: Invalid argument.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return -0x3eb;
  }
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"pclFileRemove: resource_id=");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"ldbid=");
      dlt_user_log_write_uint(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"user_no=");
      dlt_user_log_write_uint(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,"seat_no=");
      dlt_user_log_write_uint(auStack_840,param_4);
      dlt_user_log_write_finish(auStack_840);
    }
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
    dlt_user_log_write_string(auStack_840,"pclFileRemove: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_840);
    return iVar1;
  }
  iVar1 = pclCheckDataAccess();
  if (iVar1 < 0) {
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar2 < 1))
    goto LAB_3562c7c8;
    pcVar5 = "pclFileRemove: Check for preconditions failed. Error code :";
  }
  else {
    memset(auStack_da0,0,0x80);
    memset(acStack_c40,0,0xff);
    local_d20 = param_1;
    local_d1c = param_3;
    local_d18 = param_4;
    iVar1 = get_db_context(&local_d20,param_2,1,auStack_da0,acStack_c40);
    if (iVar1 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_840,"pclFileRemove: No database context for resource_id=");
          dlt_user_log_write_string(auStack_840,param_2);
          dlt_user_log_write_string(auStack_840,"ldbid=");
          dlt_user_log_write_uint(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"user_no=");
          dlt_user_log_write_uint(auStack_840,param_3);
          dlt_user_log_write_string(auStack_840,"seat_no=");
          dlt_user_log_write_uint(auStack_840,param_4);
          dlt_user_log_write_string(auStack_840," Error code :");
          dlt_user_log_write_int(auStack_840,iVar1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_3562c7c8;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"pclFileRemove: dbKey=");
        dlt_user_log_write_string(auStack_840,auStack_da0);
        dlt_user_log_write_string(auStack_840,"dbPath=");
        dlt_user_log_write_string(auStack_840,acStack_c40);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    if (local_d0c != 1) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"pclFileRemove: The resource is not a file.");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar1 = -0x26;
      goto LAB_3562c7c8;
    }
    if (local_d14 != 0) {
      snprintf(acStack_940,0xff,"%s",acStack_c40 + _DAT_6ac7c6e0);
      iVar1 = remove(acStack_c40);
      if (iVar1 == -1) {
        piVar3 = __errno_location();
        iVar1 = *piVar3;
        if (iVar1 == 2) goto LAB_3562cb48;
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (iVar2 < 1) goto LAB_3562cbd0;
          dlt_user_log_write_string(auStack_840,"pclFileRemoveWt: Failed to remove file (");
          dlt_user_log_write_string(auStack_840,acStack_c40);
          dlt_user_log_write_string(auStack_840,"). Error :");
LAB_3562cd68:
          pcVar5 = strerror(iVar1);
          dlt_user_log_write_string(auStack_840,pcVar5);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      else {
LAB_3562cb48:
        snprintf(acStack_b40,0xff,"%s%s%s",_DAT_6ac828c0,acStack_940,_DAT_6ac828b8);
        iVar1 = remove(acStack_b40);
        if (iVar1 == -1) {
          piVar3 = __errno_location();
          iVar1 = *piVar3;
          if (iVar1 != 2) {
            if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
              iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
              if (0 < iVar2) {
                dlt_user_log_write_string
                          (auStack_840,"pclFileRemoveWt: Failed to remove backup file (");
                dlt_user_log_write_string(auStack_840,acStack_b40);
                dlt_user_log_write_string(auStack_840,"). Error :");
                goto LAB_3562cd68;
              }
            }
            goto LAB_3562cbd0;
          }
        }
        snprintf(acStack_a40,0xff,"%s%s%s",_DAT_6ac828c0,acStack_940,_DAT_6ac828b0);
        iVar1 = remove(acStack_a40);
        if (iVar1 == -1) {
          piVar3 = __errno_location();
          iVar1 = *piVar3;
          if (((iVar1 != 2) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
            iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
            if (0 < iVar2) {
              dlt_user_log_write_string
                        (auStack_840,"pclFileRemoveWt: Failed to remove checksum file (");
              dlt_user_log_write_string(auStack_840,acStack_a40);
              dlt_user_log_write_string(auStack_840,"). Error :");
              pcVar5 = strerror(iVar1);
              dlt_user_log_write_string(auStack_840,pcVar5);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
      }
LAB_3562cbd0:
      iVar1 = 0;
      FUN_35628b08(acStack_c40);
      goto LAB_3562c7c8;
    }
    if ((_DAT_6ac9a590 == 1) && (iVar1 = FUN_356296b4(acStack_c40), iVar1 != 0)) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"pclFileRemoveCached: Failed to remove file (");
          dlt_user_log_write_string(auStack_840,acStack_c40);
          dlt_user_log_write_string(auStack_840,"). There is an opened handle to the file.");
          dlt_user_log_write_finish(auStack_840);
        }
      }
LAB_3562cb08:
      iVar1 = -0x19;
    }
    else {
      snprintf(acStack_940,0xff,"%s",acStack_c40);
      iVar1 = pclGetPathWtForCache(acStack_940);
      if (-1 < iVar1) {
        iVar1 = pcocache_delete_file_from_wt(acStack_940);
        if (-1 < iVar1) goto LAB_3562c7c8;
        if (_DAT_6ac9b200 == (char *)0x0) {
          iVar1 = -0x19;
          goto LAB_3562c7c8;
        }
        if ('\x01' < *_DAT_6ac9b200) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"pclFileRemoveCached: Failed to remove file (");
            dlt_user_log_write_string(auStack_840,acStack_940);
            dlt_user_log_write_string(auStack_840,"). Error code:");
            dlt_user_log_write_int(auStack_840,iVar1);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_3562cb08;
      }
      if (_DAT_6ac9b200 == (char *)0x0) goto LAB_3562c7c8;
      if ('\x01' < *_DAT_6ac9b200) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_840,
                     "pclFileRemoveCached: Failed to get wt path for cache path. Error code :");
          dlt_user_log_write_int(auStack_840,iVar1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar2 < 1))
    goto LAB_3562c7c8;
    pcVar5 = "pclFileRemove: Failed to remove cache file. Error code :";
  }
  dlt_user_log_write_string(auStack_840,pcVar5);
  dlt_user_log_write_int(auStack_840,iVar1);
  dlt_user_log_write_finish(auStack_840);
LAB_3562c7c8:
  iVar2 = pclUnlockOpMutex();
  if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"pclFileRemove: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return iVar1;
}



//==== pclFileSeek @ 3562cfa4 size=796

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclFileSeek(int param_1,__off_t param_2,int param_3)

{
  __off_t _Var1;
  int iVar2;
  int *piVar3;
  char *pcVar4;
  undefined1 auStack_838 [2076];
  
  _Var1 = pclLockOpMutex();
  if (_Var1 < 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"pclFileSeek: Failed to lock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  else {
    _Var1 = pclCheckDataAccess();
    if (_Var1 < 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar2)) {
        dlt_user_log_write_string
                  (auStack_838,"pclFileSeek: Check for preconditions failed. Error code :");
        dlt_user_log_write_int(auStack_838,_Var1);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    else if ((param_1 - 1U < 0xff) && (*(int *)(&DAT_6ac97970 + param_1 * 4) == 1)) {
      if ((_DAT_6ac9b200 != (char *)0x0) &&
         (('\x04' < *_DAT_6ac9b200 &&
          (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,5), 0 < iVar2)))) {
        dlt_user_log_write_string(auStack_838,"pclFileSeek: fd =");
        dlt_user_log_write_int(auStack_838,param_1);
        dlt_user_log_write_string(auStack_838,"offset=");
        dlt_user_log_write_int(auStack_838,param_2);
        dlt_user_log_write_string(auStack_838,"whence=");
        dlt_user_log_write_int(auStack_838,param_3);
        dlt_user_log_write_finish(auStack_838);
      }
      _Var1 = lseek(param_1,param_2,param_3);
      if ((((_Var1 == -1) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_838,"pclFileSeek: Failed to seek file (");
        dlt_user_log_write_string(auStack_838,param_1 * 0x30c + 0x6ad0e432);
        dlt_user_log_write_string(auStack_838,"). Error :");
        piVar3 = __errno_location();
        pcVar4 = strerror(*piVar3);
        dlt_user_log_write_string(auStack_838,pcVar4);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    else {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_838,"pclFileSeek: Invalid handle fd =");
        dlt_user_log_write_int(auStack_838,param_1);
        dlt_user_log_write_finish(auStack_838);
      }
      _Var1 = -1000;
    }
    iVar2 = pclUnlockOpMutex();
    if (((iVar2 < 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
       (('\x02' < *_DAT_6ac9b200 &&
        (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar2)))) {
      dlt_user_log_write_string(auStack_838,"pclFileSeek: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  return _Var1;
}



//==== pclFileUnmapData @ 3562d2f4 size=472

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclFileUnmapData(void *param_1,size_t param_2)

{
  int iVar1;
  int iVar2;
  int *piVar3;
  char *pcVar4;
  undefined1 auStack_830 [2076];
  
  iVar1 = pclLockOpMutex();
  if (iVar1 < 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"pclFileUnmapData: Failed to lock PCL operation mutex.")
      ;
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    iVar1 = pclCheckDataAccess();
    if (iVar1 < 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar2)) {
        dlt_user_log_write_string
                  (auStack_830,"pclFileUnmapData: Check for preconditions failed. Error code :");
        dlt_user_log_write_int(auStack_830,iVar1);
        dlt_user_log_write_finish(auStack_830);
      }
    }
    else {
      iVar2 = munmap(param_1,param_2);
      if (iVar2 == -1) {
        if ((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) {
          iVar1 = -1;
        }
        else {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
          if (0 < iVar1) {
            dlt_user_log_write_string
                      (auStack_830,"pclFileUnmapData: Failed to munmap file. Error :");
            piVar3 = __errno_location();
            pcVar4 = strerror(*piVar3);
            dlt_user_log_write_string(auStack_830,pcVar4);
            dlt_user_log_write_finish(auStack_830);
          }
          iVar1 = -1;
        }
      }
    }
    iVar2 = pclUnlockOpMutex();
    if (iVar2 < 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,3), 0 < iVar2)) {
        dlt_user_log_write_string
                  (auStack_830,"pclFileUnmapData: Failed to unlock PCL operation mutex.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  return iVar1;
}



//==== pclFileWriteData @ 3562d4e4 size=1448

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

size_t pclFileWriteData(int param_1,void *param_2,size_t param_3)

{
  int iVar1;
  size_t sVar2;
  int iVar3;
  int *piVar4;
  char *pcVar5;
  size_t unaff_r5;
  undefined1 auStack_880 [64];
  undefined1 auStack_840 [2076];
  
  sVar2 = 0;
  if (param_2 != (void *)0x0) {
    sVar2 = param_3;
  }
  if ((param_2 == (void *)0x0 || param_3 == 0) || (int)sVar2 < 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"pclFileWriteData: Invalid parameter.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return 0xfffffc15;
  }
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"pclFileWriteData: buffer_size=");
      dlt_user_log_write_int(auStack_840,param_3);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  sVar2 = pclLockOpMutex();
  if ((int)sVar2 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return sVar2;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return sVar2;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (iVar1 < 1) {
      return sVar2;
    }
    dlt_user_log_write_string(auStack_840,"pclFileWriteData: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_840);
    return sVar2;
  }
  sVar2 = pclCheckDataAccess();
  if ((int)sVar2 < 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_840,"pclFileWriteData: Check for preconditions failed. Error code :");
        dlt_user_log_write_int(auStack_840,sVar2);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    goto LAB_3562d61c;
  }
  if ((0xfe < param_1 - 1U) || (*(int *)(&DAT_6ac97970 + param_1 * 4) != 1)) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"pclFileWriteData: Invalid handle fd =");
        dlt_user_log_write_int(auStack_840,param_1);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    sVar2 = 0xfffffc18;
    goto LAB_3562d61c;
  }
  iVar1 = param_1 * 0x30c;
  if (*(int *)((undefined *)0x6ad0e228 + iVar1) == 1) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"pclFileWriteData: The file is read-only.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    sVar2 = 0xffffffd9;
    goto LAB_3562d61c;
  }
  if (*(int *)(iVar1 + 0x6ad0e230) == 0) {
    iVar3 = pclBackupNeeded(iVar1 + 0x6ad0e432);
    if (iVar3 == 0) {
      if (((*(int *)(iVar1 + 0x6ad0e22c) != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         ('\x04' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"pclFileWriteData: Backup files not needed.");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else if (*(int *)(iVar1 + 0x6ad0e22c) != 0) {
      memset(auStack_880,0,0x40);
      pclCalcCrc32Csum(param_1,auStack_880);
      if ((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x05')) {
LAB_3562d7f4:
        iVar3 = param_1 * 0x30c + 0x6ad0e234;
        iVar1 = param_1 * 0x30c + 0x6ad0e333;
      }
      else {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
        if (iVar1 < 1) goto LAB_3562d7f4;
        dlt_user_log_write_string(auStack_840,"pclFileWriteData: Create backup files");
        iVar3 = param_1 * 0x30c + 0x6ad0e234;
        dlt_user_log_write_string(auStack_840,iVar3);
        iVar1 = param_1 * 0x30c + 0x6ad0e333;
        dlt_user_log_write_string(auStack_840,iVar1);
        dlt_user_log_write_string(auStack_840,auStack_880);
        dlt_user_log_write_int(auStack_840,param_1);
        dlt_user_log_write_finish(auStack_840);
      }
      pclCreateBackup(iVar3,param_1,iVar1,auStack_880);
      *(undefined4 *)(param_1 * 0x30c + 0x6ad0e230) = 1;
    }
  }
  unaff_r5 = write(param_1,param_2,param_3);
  if (unaff_r5 == 0xffffffff) {
    if ((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) {
      sVar2 = 0xffffffff;
      goto LAB_3562d61c;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_840,"pclFileWriteData: Failed to write buffer content. Error :");
      piVar4 = __errno_location();
      pcVar5 = strerror(*piVar4);
      dlt_user_log_write_string(auStack_840,pcVar5);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else {
    if (unaff_r5 == param_3) goto LAB_3562d61c;
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_840,"pclFileWriteData: Different number of bytes written :");
        dlt_user_log_write_int(auStack_840,unaff_r5);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  sVar2 = 0xffffffff;
LAB_3562d61c:
  iVar1 = pclUnlockOpMutex();
  if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_840,"pclFileWriteData: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if ((int)sVar2 < 0) {
    return sVar2;
  }
  return unaff_r5;
}



//==== pclFileCreatePath @ 3562dac8 size=5360

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclFileCreatePath(uint param_1,char *param_2,int param_3,undefined4 param_4,undefined4 *param_5,
                     size_t *param_6)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  size_t sVar6;
  char *pcVar7;
  uint uVar8;
  char *param0;
  char *param0_00;
  int *piVar9;
  undefined1 auStack_10e0 [64];
  undefined1 auStack_10a0 [128];
  uint local_1020;
  int local_101c;
  undefined4 local_1018;
  int local_1014;
  int local_100c;
  int local_1008;
  char acStack_f40 [256];
  char acStack_e40 [256];
  char acStack_d40 [256];
  char acStack_c40 [256];
  char acStack_b40 [256];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  if (param_6 == (size_t *)0x0 || param_5 == (undefined4 *)0x0) {
LAB_3562db20:
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"pclFileCreatePath: Invalid argument.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return -0x3eb;
  }
  uVar8 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    uVar8 = 0;
  }
  if (0xff < param_1) {
    uVar8 = uVar8 | 1;
  }
  if ((uVar8 != 0) || (param_3 + 0x10000000U < 0xffffffe || param_3 == -2)) goto LAB_3562db20;
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"pclFileCreatePath: resource_id=");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"ldbid=");
      dlt_user_log_write_uint(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"user_no=");
      dlt_user_log_write_uint(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,"seat_no=");
      dlt_user_log_write_uint(auStack_840,param_4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar2 = pclLockOpMutex();
  if (iVar2 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar2;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar2;
    }
    iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (iVar4 < 1) {
      return iVar2;
    }
    dlt_user_log_write_string(auStack_840,"pclFileCreatePath: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_840);
    return iVar2;
  }
  iVar2 = pclCheckDataAccess();
  if (iVar2 < 0) {
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar4 < 1))
    goto LAB_3562dca0;
    pcVar7 = "pclFileCreatePath: Check for preconditions failed. Error code :";
LAB_3562e2f8:
    dlt_user_log_write_string(auStack_840,pcVar7);
    dlt_user_log_write_int(auStack_840,iVar2);
    dlt_user_log_write_finish(auStack_840);
  }
  else {
    memset(auStack_10a0,0,0x80);
    memset(acStack_f40,0,0xff);
    local_1020 = param_1;
    local_101c = param_3;
    local_1018 = param_4;
    iVar2 = get_db_context(&local_1020,param_2,1,auStack_10a0);
    if (iVar2 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string
                    (auStack_840,"pclFileCreatePath: No database context for resource_id=");
          dlt_user_log_write_string(auStack_840,param_2);
          dlt_user_log_write_string(auStack_840,"ldbid=");
          dlt_user_log_write_uint(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"user_no=");
          dlt_user_log_write_uint(auStack_840,param_3);
          dlt_user_log_write_string(auStack_840,"seat_no=");
          dlt_user_log_write_uint(auStack_840,param_4);
          pcVar7 = " Error code :";
          goto LAB_3562e2f8;
        }
      }
    }
    else {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"pclFileCreatePath: dbKey=");
          dlt_user_log_write_string(auStack_840,auStack_10a0);
          dlt_user_log_write_string(auStack_840,"dbPath=");
          dlt_user_log_write_string(auStack_840,acStack_f40);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      if (local_100c == 1) {
        snprintf(acStack_e40,0xff,_DAT_6adc6b9c,(undefined *)0x6ac9a5a0);
        snprintf(acStack_d40,0xff,"%s%s/%s",acStack_e40,"/configurableDefaultData",param_2);
        snprintf(acStack_c40,0xff,"%s%s/%s",acStack_e40,"/defaultData",param_2);
        if (local_1014 == 0) {
          if (_DAT_6ac9a590 == 0) {
            iVar2 = pcocache_init((undefined *)0x6ac9a5a0);
            if (-1 < iVar2) {
              if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                if (0 < iVar2) {
                  dlt_user_log_write_string
                            (auStack_840,"pclFileCreatePathCached: Initialized PersComCache.");
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              _DAT_6ac9a590 = 1;
              goto LAB_3562dec4;
            }
            if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
              iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
              if (0 < iVar4) {
                dlt_user_log_write_string
                          (auStack_840,
                           "pclFileCreatePathCached: Failed to initialize PersComCache. Error code :"
                          );
                dlt_user_log_write_int(auStack_840,iVar2);
                dlt_user_log_write_finish(auStack_840);
              }
            }
LAB_3562e858:
            iVar2 = -0x3ec;
LAB_3562e014:
            if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
              iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
              if (0 < iVar4) {
                pcVar7 = "pclFileCreatePath: Failed to create cache file path. Error code :";
                goto LAB_3562e2f8;
              }
            }
          }
          else {
LAB_3562dec4:
            iVar2 = FUN_35628c8c(acStack_f40);
            if (-1 < iVar2) {
              snprintf(acStack_940,0xff,"%s",acStack_f40);
              iVar2 = pclGetPathWtForCache(acStack_940);
              if (iVar2 < 0) {
                if (_DAT_6ac9b200 != (char *)0x0) {
                  if (('\x01' < *_DAT_6ac9b200) &&
                     (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2),
                     0 < iVar4)) {
                    pcVar7 = 
                    "pclFileCreatePathCached: Failed to get wt path for cache path. Error code :";
                    goto LAB_3562e454;
                  }
                  goto LAB_3562e014;
                }
                goto LAB_3562dca0;
              }
              iVar2 = FUN_35628c8c(acStack_940);
              if (iVar2 < 0) {
                if (_DAT_6ac9b200 != (char *)0x0) {
                  if (('\x01' < *_DAT_6ac9b200) &&
                     (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2),
                     0 < iVar4)) {
                    pcVar7 = 
                    "pclFileCreatePathCached: Failed to create inner folders in wt. Error code :";
                    goto LAB_3562e454;
                  }
                  goto LAB_3562e014;
                }
                goto LAB_3562dca0;
              }
              iVar2 = pcocache_file_exists_in_wt(acStack_940);
              if (0 < iVar2) {
                iVar2 = pcocache_copy_file_from_wt_to_cache(0,acStack_940,acStack_f40);
                if (-1 < iVar2) {
                  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                    if (0 < iVar2) {
                      dlt_user_log_write_string
                                (auStack_840,"pclFileCreatePathCached: Copied file from wt (");
                      dlt_user_log_write_string(auStack_840,acStack_940);
                      dlt_user_log_write_string(auStack_840,")to cache (");
                      dlt_user_log_write_string(auStack_840,acStack_f40);
                      dlt_user_log_write_string(auStack_840,")");
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  goto LAB_3562df50;
                }
                if (_DAT_6ac9b200 != (char *)0x0) {
                  if (*_DAT_6ac9b200 < '\x02') goto LAB_3562e858;
                  iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                  if (0 < iVar4) {
                    dlt_user_log_write_string
                              (auStack_840,"pclFileCreatePathCached: Failed to copy file from wt (")
                    ;
                    dlt_user_log_write_string(auStack_840,acStack_940);
                    dlt_user_log_write_string(auStack_840,")to cache (");
                    dlt_user_log_write_string(auStack_840,acStack_f40);
                    dlt_user_log_write_string(auStack_840,"). Error code :");
                    dlt_user_log_write_int(auStack_840,iVar2);
                    dlt_user_log_write_finish(auStack_840);
                  }
                  iVar2 = -0x3ec;
                  goto LAB_3562e014;
                }
                iVar2 = -0x3ec;
                goto LAB_3562dca0;
              }
              if (iVar2 != 0) {
                if (_DAT_6ac9b200 != (char *)0x0) {
                  if (*_DAT_6ac9b200 < '\x02') {
LAB_3562e7f8:
                    iVar2 = -1;
                  }
                  else {
                    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                    if (0 < iVar2) {
                      pcVar7 = 
                      "pclFileCreatePathCached: Failed to check file availability in wt for file :";
LAB_3562e62c:
                      dlt_user_log_write_string(auStack_840,pcVar7);
                      dlt_user_log_write_string(auStack_840,acStack_f40);
                      dlt_user_log_write_finish(auStack_840);
                    }
LAB_3562e644:
                    iVar2 = -1;
                  }
                  goto LAB_3562e014;
                }
                goto LAB_3562ed84;
              }
              iVar2 = FUN_35629868(acStack_f40,acStack_d40,acStack_c40);
              if (-1 < iVar2) {
LAB_3562df50:
                iVar2 = get_persistence_handle_idx();
                if (iVar2 < 1) {
                  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
                    iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                    if (0 < iVar4) {
                      dlt_user_log_write_string
                                (auStack_840,
                                 "pclFileCreatePathCached: Failed to obtain handle to cache file path. Error code :"
                                );
                      dlt_user_log_write_int(auStack_840,iVar2);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  if (iVar2 == -1) goto LAB_3562e014;
                  iVar4 = -1;
                }
                else {
                  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                    iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                    if (0 < iVar4) {
                      dlt_user_log_write_string(auStack_840,"pclFileCreatePathCached: handle =");
                      dlt_user_log_write_int(auStack_840,iVar2);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  if (iVar2 < 0x100) {
                    iVar4 = iVar2 * 0x30c;
                    memset((undefined *)0x6acaca28 + iVar4,0,0x30c);
                    *(int *)((undefined *)0x6acaca28 + iVar4) = local_1008;
                    *(undefined4 *)(iVar4 + 0x6acaca2c) = 0;
                    snprintf((char *)(iVar4 + 0x6acacc32),0xff,"%s",acStack_f40);
                    DataMemoryBarrier(0xf);
                    piVar9 = (int *)((undefined *)0x6ac97170 + iVar2 * 4);
                    do {
                      bVar1 = (bool)hasExclusiveAccess(piVar9);
                    } while (!bVar1);
                    *piVar9 = *piVar9 + 1;
                    DataMemoryBarrier(0xf);
                    sVar6 = strlen(acStack_f40);
                    *param_6 = sVar6;
                    *param_5 = (char *)(iVar4 + 0x6acacc32);
                    iVar4 = iVar2;
                    goto LAB_3562dca4;
                  }
                  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
                    iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                    if (0 < iVar4) {
                      dlt_user_log_write_string
                                (auStack_840,"pclFileCreatePathCached: Handle value out of range.");
                      dlt_user_log_write_int(auStack_840,iVar2);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  iVar4 = -4;
                  set_persistence_handle_close_idx(iVar2);
                }
                DataMemoryBarrier(0xf);
                piVar9 = (int *)((undefined *)0x6ac97170 + iVar2 * 4);
                do {
                  bVar1 = (bool)hasExclusiveAccess(piVar9);
                } while (!bVar1);
                *piVar9 = *piVar9 + -1;
                DataMemoryBarrier(0xf);
                set_persistence_handle_close_idx(iVar2);
                iVar2 = iVar4;
                goto LAB_3562e014;
              }
              if (iVar2 != -0x3ed) {
                if (_DAT_6ac9b200 != (char *)0x0) {
                  if (*_DAT_6ac9b200 < '\x02') goto LAB_3562e7f8;
                  iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                  if (0 < iVar2) {
                    pcVar7 = "pclFileCreatePathCached: Failed to get default data for file :";
                    goto LAB_3562e62c;
                  }
                  goto LAB_3562e644;
                }
                goto LAB_3562ed84;
              }
              iVar2 = pclCreateFile(acStack_f40);
              if (iVar2 != -1) {
                close(iVar2);
                goto LAB_3562df50;
              }
              if (_DAT_6ac9b200 != (char *)0x0) {
                if (*_DAT_6ac9b200 < '\x02') {
                  iVar2 = -0x3ee;
                }
                else {
                  iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                  if (0 < iVar2) {
                    dlt_user_log_write_string
                              (auStack_840,"pclFileCreatePathCached: Failed to create file: ");
                    dlt_user_log_write_string(auStack_840,acStack_f40);
                    dlt_user_log_write_finish(auStack_840);
                  }
                  iVar2 = -0x3ee;
                }
                goto LAB_3562e014;
              }
              goto LAB_3562f028;
            }
            if (_DAT_6ac9b200 != (char *)0x0) {
              if (('\x01' < *_DAT_6ac9b200) &&
                 (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar4
                 )) {
                pcVar7 = 
                "pclFileCreatePathCached: Failed to create inner folders in cache. Error code :";
LAB_3562e454:
                dlt_user_log_write_string(auStack_840,pcVar7);
                dlt_user_log_write_int(auStack_840,iVar2);
                dlt_user_log_write_finish(auStack_840);
              }
              goto LAB_3562e014;
            }
          }
        }
        else {
          memset(acStack_b40,0,0xff);
          memset(acStack_a40,0,0xff);
          memset(acStack_940,0,0xff);
          if (local_1008 != 1) {
            iVar2 = pclBackupNeeded(acStack_f40);
            if (iVar2 == 0) {
              if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                if (0 < iVar2) {
                  dlt_user_log_write_string
                            (auStack_840,
                             "pclFileCreatePathWt: Consistency check skipped. The file is in the blacklist."
                            );
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              goto LAB_3562e0f8;
            }
            uVar5 = pclGetPosixPermission(local_1008);
            strncpy(acStack_b40,acStack_f40 + _DAT_6ac7c6e0,0xfe);
            snprintf(acStack_a40,0xff,"%s%s%s",_DAT_6ac828c0,acStack_b40,_DAT_6ac828b8);
            snprintf(acStack_940,0xff,"%s%s%s",_DAT_6ac828c0,acStack_b40,_DAT_6ac828b0);
            iVar4 = pclVerifyConsistency(acStack_f40,acStack_a40,acStack_940,uVar5);
            if (iVar4 != -1) {
              bVar1 = true;
              if (iVar4 < 1) {
                if (iVar4 != 0) goto LAB_3562e2bc;
              }
              else {
                close(iVar4);
              }
              goto LAB_3562e0fc;
            }
            iVar2 = iVar4;
            if (_DAT_6ac9b200 == (char *)0x0) goto LAB_3562dca0;
            if ('\x01' < *_DAT_6ac9b200) {
              iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
              if (0 < iVar2) {
                dlt_user_log_write_string
                          (auStack_840,
                           "pclFileCreatePathWt: File inconsistent. Recovery  N O T  possible!");
                dlt_user_log_write_finish(auStack_840);
              }
            }
            goto LAB_3562e2bc;
          }
          if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
            iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
            if (0 < iVar2) {
              dlt_user_log_write_string
                        (auStack_840,
                         "pclFileCreatePathWt: Consistency check skipped. The file is read-only.");
              dlt_user_log_write_finish(auStack_840);
            }
          }
LAB_3562e0f8:
          bVar1 = false;
LAB_3562e0fc:
          iVar2 = FUN_356296b4(acStack_f40);
          if (iVar2 == 0) {
            if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
              iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
              if (0 < iVar2) {
                dlt_user_log_write_string(auStack_840,"pclFileCreatePathWt: File not found :");
                dlt_user_log_write_string(auStack_840,acStack_f40);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            if (local_101c == -1) {
              iVar2 = pclCreateFile(acStack_f40);
              if (iVar2 != -1) {
LAB_3562e1bc:
                close(iVar2);
                goto LAB_3562e1c0;
              }
              if (_DAT_6ac9b200 == (char *)0x0) {
LAB_3562f028:
                iVar2 = -0x3ee;
                goto LAB_3562dca0;
              }
              if (*_DAT_6ac9b200 < '\x02') {
LAB_3562ef54:
                iVar4 = -0x3ee;
              }
              else {
                iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
joined_r0x3562f014:
                if (0 < iVar2) {
                  dlt_user_log_write_string
                            (auStack_840,"pclFileCreatePathWt: Failed to create file: ");
                  dlt_user_log_write_string(auStack_840,acStack_f40);
                  dlt_user_log_write_finish(auStack_840);
                }
                iVar4 = -0x3ee;
              }
            }
            else {
              iVar2 = FUN_35628ed0(acStack_f40,acStack_d40,acStack_c40);
              if (-1 < iVar2) goto LAB_3562e1c0;
              if (iVar2 == -0x3ed) {
                iVar2 = pclCreateFile(acStack_f40);
                if (iVar2 == -1) {
                  if (_DAT_6ac9b200 != (char *)0x0) {
                    if (*_DAT_6ac9b200 < '\x02') goto LAB_3562ef54;
                    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                    goto joined_r0x3562f014;
                  }
                  goto LAB_3562f028;
                }
                goto LAB_3562e1bc;
              }
              if (_DAT_6ac9b200 == (char *)0x0) {
LAB_3562ed84:
                iVar2 = -1;
                goto LAB_3562dca0;
              }
              if (*_DAT_6ac9b200 < '\x02') {
                iVar4 = -1;
              }
              else {
                iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                if (0 < iVar2) {
                  dlt_user_log_write_string
                            (auStack_840,
                             "pclFileCreatePathWt: Failed to get default data for file :");
                  dlt_user_log_write_string(auStack_840,acStack_f40);
                  dlt_user_log_write_finish(auStack_840);
                }
                iVar4 = -1;
              }
            }
          }
          else {
LAB_3562e1c0:
            iVar2 = get_persistence_handle_idx();
            if (iVar2 < 1) {
              if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
                iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                if (0 < iVar4) {
                  dlt_user_log_write_string
                            (auStack_840,
                             "pclFileCreatePathWt: Failed to obtain handle to wt file path. Error code :"
                            );
                  dlt_user_log_write_int(auStack_840,iVar2);
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              iVar4 = iVar2;
              if (iVar2 == -1) goto LAB_3562e2bc;
              iVar4 = -1;
            }
            else {
              if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                if (0 < iVar4) {
                  dlt_user_log_write_string(auStack_840,"pclFileCreatePathWt: handle =");
                  dlt_user_log_write_int(auStack_840,iVar2);
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              if (iVar2 < 0x100) {
                iVar4 = iVar2 * 0x30c;
                memset((undefined *)0x6acaca28 + iVar4,0,0x30c);
                *(int *)((undefined *)0x6acaca28 + iVar4) = local_1008;
                pcVar7 = (char *)(iVar4 + 0x6acacc32);
                *(undefined4 *)(iVar4 + 0x6acaca2c) = 1;
                snprintf(pcVar7,0xff,"%s",acStack_f40);
                if (bVar1) {
                  param0_00 = (char *)(iVar4 + 0x6acaca34);
                  snprintf(param0_00,0xff,"%s",acStack_a40);
                  param0 = (char *)(iVar4 + 0x6acacb33);
                  snprintf(param0,0xff,"%s",acStack_940);
                  DataMemoryBarrier(0xf);
                  piVar9 = (int *)((undefined *)0x6ac97170 + iVar2 * 4);
                  do {
                    bVar1 = (bool)hasExclusiveAccess(piVar9);
                  } while (!bVar1);
                  *piVar9 = *piVar9 + 1;
                  DataMemoryBarrier(0xf);
                  sVar6 = strlen(acStack_f40);
                  iVar4 = *(int *)((undefined *)0x6acaca28 + iVar2 * 0x30c);
                  *param_6 = sVar6;
                  *param_5 = pcVar7;
                  iVar4 = open(pcVar7,iVar4);
                  if (iVar4 == -1) {
                    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
                      iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
                      if (0 < iVar4) {
                        dlt_user_log_write_string
                                  (auStack_840,"pclFileCreatePathWt: Failed to open file");
                        dlt_user_log_write_string(auStack_840,pcVar7);
                        dlt_user_log_write_finish(auStack_840);
                      }
                    }
                  }
                  else {
                    memset(auStack_10e0,0,0x40);
                    iVar3 = pclCalcCrc32Csum(iVar4,auStack_10e0);
                    if (iVar3 == 0) {
                      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                        if (0 < iVar3) {
                          dlt_user_log_write_string
                                    (auStack_840,"pclFileCreatePathWt: Create backup files");
                          dlt_user_log_write_string(auStack_840,param0_00);
                          dlt_user_log_write_string(auStack_840,param0);
                          dlt_user_log_write_string(auStack_840,auStack_10e0);
                          dlt_user_log_write_int(auStack_840,iVar4);
                          dlt_user_log_write_finish(auStack_840);
                        }
                      }
                      pclCreateBackup(param0_00,iVar4,param0,auStack_10e0);
                      *(undefined4 *)(iVar2 * 0x30c + 0x6acaca30) = 1;
                    }
                    close(iVar4);
                  }
                }
                else {
                  DataMemoryBarrier(0xf);
                  piVar9 = (int *)((undefined *)0x6ac97170 + iVar2 * 4);
                  do {
                    bVar1 = (bool)hasExclusiveAccess(piVar9);
                  } while (!bVar1);
                  *piVar9 = *piVar9 + 1;
                  DataMemoryBarrier(0xf);
                  sVar6 = strlen(acStack_f40);
                  *param_6 = sVar6;
                  *param_5 = pcVar7;
                }
                iVar4 = iVar2;
                goto LAB_3562dca4;
              }
              if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
                iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                if (0 < iVar4) {
                  dlt_user_log_write_string
                            (auStack_840,"pclFileCreatePathWt: Handle value out of range.");
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              iVar4 = -4;
              set_persistence_handle_close_idx(iVar2);
            }
            set_persistence_handle_close_idx(iVar2);
            DataMemoryBarrier(0xf);
            piVar9 = (int *)((undefined *)0x6ac97170 + iVar2 * 4);
            do {
              bVar1 = (bool)hasExclusiveAccess(piVar9);
            } while (!bVar1);
            *piVar9 = *piVar9 + -1;
            DataMemoryBarrier(0xf);
          }
LAB_3562e2bc:
          iVar2 = iVar4;
          if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
             (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar4)) {
            pcVar7 = "pclFileCreatePath: Failed to create wt file path. Error code :";
            goto LAB_3562e2f8;
          }
        }
      }
      else {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"pclFileCreatePath: The resource is not a file.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar2 = -0x26;
      }
    }
  }
LAB_3562dca0:
  iVar4 = -1;
LAB_3562dca4:
  iVar3 = pclUnlockOpMutex();
  if (((iVar3 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
    if (0 < iVar3) {
      dlt_user_log_write_string
                (auStack_840,"pclFileCreatePath: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (iVar2 < 0) {
    iVar4 = iVar2;
  }
  return iVar4;
}



//==== pclFileReleasePath @ 3562f0c0 size=2324

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclFileReleasePath(int param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int __fd;
  char *pcVar5;
  char *pcVar6;
  int *piVar7;
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  iVar2 = pclLockOpMutex();
  if (iVar2 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar2;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar2;
    }
    iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (iVar3 < 1) {
      return iVar2;
    }
    dlt_user_log_write_string(auStack_840,"pclFileReleasePath: Failed to lock PCL operation mutex.")
    ;
    dlt_user_log_write_finish(auStack_840);
    return iVar2;
  }
  iVar2 = pclCheckDataAccess();
  if (iVar2 < 0) {
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar3 < 1))
    goto LAB_3562f160;
    pcVar6 = "pclFileReleasePath: Check for preconditions failed. Error code :";
  }
  else {
    if ((0xff < param_1) || (*(int *)((undefined *)0x6ac97170 + param_1 * 4) != 1)) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"pclFileReleasePath: Invalid handle pathHandle =");
          dlt_user_log_write_int(auStack_840,param_1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar2 = -1000;
      goto LAB_3562f160;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x04' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,5);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"pclFileReleasePath: pathHandle =");
        dlt_user_log_write_int(auStack_840,param_1);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar3 = param_1 * 0x30c;
    if (*(int *)(iVar3 + 0x6acaca2c) != 0) {
      iVar2 = 0;
      if (*(int *)(iVar3 + 0x6acaca30) != 0) {
        pcVar6 = (char *)(iVar3 + 0x6acaca34);
        iVar2 = remove(pcVar6);
        if (((iVar2 == -1) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_840,"pclFileReleasePathWt: Failed to delete backup file (");
            dlt_user_log_write_string(auStack_840,pcVar6);
            dlt_user_log_write_string(auStack_840,"). Error :");
            piVar7 = __errno_location();
            pcVar5 = strerror(*piVar7);
            dlt_user_log_write_string(auStack_840,pcVar5);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar2 = remove((char *)(param_1 * 0x30c + 0x6acacb33));
        if (((iVar2 == -1) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_840,"pclFileReleasePathWt: Failed to delete checksum file (");
            dlt_user_log_write_string(auStack_840,pcVar6);
            dlt_user_log_write_string(auStack_840,"). Error :");
            piVar7 = __errno_location();
            pcVar5 = strerror(*piVar7);
            dlt_user_log_write_string(auStack_840,pcVar5);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar2 = 0;
        FUN_35628b08(pcVar6);
      }
LAB_3562f390:
      piVar7 = (int *)((undefined *)0x6ac97170 + param_1 * 4);
      set_persistence_handle_close_idx(param_1);
      DataMemoryBarrier(0xf);
      do {
        bVar1 = (bool)hasExclusiveAccess(piVar7);
      } while (!bVar1);
      *piVar7 = *piVar7 + -1;
      DataMemoryBarrier(0xf);
      goto LAB_3562f160;
    }
    pcVar6 = (char *)(iVar3 + 0x6acacc32);
    snprintf(acStack_940,0xff,"%s",pcVar6);
    iVar2 = pclGetPathWtForCache(acStack_940);
    if (iVar2 < 0) {
      if (_DAT_6ac9b200 == (char *)0x0) goto LAB_3562f160;
      if ('\x01' < *_DAT_6ac9b200) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_840,
                     "pclFileReleasePathCached: Failed to get wt path for cache path. Error code :")
          ;
          dlt_user_log_write_int(auStack_840,iVar2);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      iVar4 = iVar2;
      if (*(int *)((undefined *)0x6acaca28 + iVar3) == 1) {
LAB_3562f2ac:
        iVar2 = iVar4;
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
          if (0 < iVar3) {
            dlt_user_log_write_string
                      (auStack_840,"pclFileReleasePathCached: Cache file NOT moved to wt (");
            dlt_user_log_write_string(auStack_840,pcVar6);
            dlt_user_log_write_string(auStack_840,")");
            dlt_user_log_write_finish(auStack_840);
          }
        }
LAB_3562f2c4:
        iVar3 = remove(pcVar6);
        if (iVar3 == -1) {
          iVar2 = -1;
          if (_DAT_6ac9b200 == (char *)0x0) goto LAB_3562f160;
          if ('\x02' < *_DAT_6ac9b200) {
            iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
            if (0 < iVar2) {
              dlt_user_log_write_string
                        (auStack_840,"pclFileReleasePathCached: Failed to delete cache file (");
              dlt_user_log_write_string(auStack_840,pcVar6);
              dlt_user_log_write_string(auStack_840,"). Error :");
              piVar7 = __errno_location();
              pcVar6 = strerror(*piVar7);
              dlt_user_log_write_string(auStack_840,pcVar6);
              dlt_user_log_write_finish(auStack_840);
            }
            goto LAB_3562f58c;
          }
        }
        else if (-1 < iVar2) goto LAB_3562f390;
      }
      else {
        iVar4 = pcocache_file_exists_in_wt(acStack_940);
        if (iVar4 < 1) {
          if (iVar4 == 0) {
LAB_3562f598:
            iVar3 = pcocache_copy_file_from_cache_to_wt(pcVar6,acStack_940);
            if (iVar3 < 0) {
              if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
                iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                if (0 < iVar2) {
                  dlt_user_log_write_string
                            (auStack_840,
                             "pclFileReleasePathCached: Failed to copy file from cache (");
                  dlt_user_log_write_string(auStack_840,pcVar6);
                  dlt_user_log_write_string(auStack_840,")to wt (");
                  dlt_user_log_write_string(auStack_840,acStack_940);
                  dlt_user_log_write_string(auStack_840,"). Error code :");
                  dlt_user_log_write_int(auStack_840,iVar3);
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              iVar2 = -0x3ec;
            }
            else if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
              iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
              if (0 < iVar3) {
                dlt_user_log_write_string
                          (auStack_840,"pclFileReleasePathCached: Copied file from cache (");
                dlt_user_log_write_string(auStack_840,pcVar6);
                dlt_user_log_write_string(auStack_840,")to wt (");
                dlt_user_log_write_string(auStack_840,acStack_940);
                dlt_user_log_write_string(auStack_840,")");
                dlt_user_log_write_finish(auStack_840);
              }
            }
            goto LAB_3562f2c4;
          }
          if (_DAT_6ac9b200 == (char *)0x0) {
            iVar2 = -1;
            goto LAB_3562f160;
          }
          if (*_DAT_6ac9b200 < '\x02') {
            iVar2 = -1;
            goto LAB_3562f468;
          }
          iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_840,
                       "pclFileReleasePathCached: Failed checking file existence in wt. Error :");
            dlt_user_log_write_int(auStack_840,iVar4);
            dlt_user_log_write_finish(auStack_840);
          }
LAB_3562f58c:
          iVar2 = -1;
        }
        else {
          __fd = open(pcVar6,*(int *)((undefined *)0x6acaca28 + iVar3));
          if (__fd == -1) {
            if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
              iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
              if (0 < iVar2) {
                dlt_user_log_write_string
                          (auStack_840,
                           "pclFileReleasePathCached: Failed to open cache file. Error :");
                piVar7 = __errno_location();
                pcVar6 = strerror(*piVar7);
                dlt_user_log_write_string(auStack_840,pcVar6);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar2 = -1;
          }
          else {
            iVar3 = open(acStack_940,*(int *)((undefined *)0x6acaca28 + iVar3));
            if (iVar3 == -1) {
              if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
                iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                if (0 < iVar2) {
                  dlt_user_log_write_string
                            (auStack_840,"pclFileReleasePathCached: Failed to open wt file. Error :"
                            );
                  piVar7 = __errno_location();
                  pcVar5 = strerror(*piVar7);
                  dlt_user_log_write_string(auStack_840,pcVar5);
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              bVar1 = false;
              iVar4 = -1;
            }
            else {
              iVar4 = FUN_3562940c(iVar3,__fd);
              if (iVar4 == 0) {
                bVar1 = true;
                iVar4 = iVar2;
              }
              else {
                bVar1 = false;
                if (-1 < iVar4) {
                  iVar4 = iVar2;
                }
              }
            }
            close(__fd);
            if (iVar3 != -1) {
              close(iVar3);
            }
            iVar2 = iVar4;
            if (-1 < iVar4) {
              if (!bVar1) goto LAB_3562f2ac;
              goto LAB_3562f598;
            }
          }
        }
      }
    }
LAB_3562f468:
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar3 < 1))
    goto LAB_3562f160;
    pcVar6 = "pclFileReleasePath: Failed to release cache file path. Error code :";
  }
  dlt_user_log_write_string(auStack_840,pcVar6);
  dlt_user_log_write_int(auStack_840,iVar2);
  dlt_user_log_write_finish(auStack_840);
LAB_3562f160:
  iVar3 = pclUnlockOpMutex();
  if (((iVar3 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
    if (0 < iVar3) {
      dlt_user_log_write_string
                (auStack_840,"pclFileReleasePath: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return iVar2;
}



//==== FUN_3562fa48 @ 3562fa48 size=416

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_3562fa48(char *param_1,undefined4 *param_2,int param_3)

{
  char *pcVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined1 auStack_830 [2072];
  
  pcVar1 = strrchr(param_1,0x2f);
  if (pcVar1 != (char *)0x0) {
    param_1 = pcVar1 + 1;
  }
  if (param_3 - 1U < 3) {
    uVar4 = *(undefined4 *)(&DAT_3563c7c4 + (param_3 - 1U) * 4);
  }
  else {
    uVar4 = 0;
  }
  iVar2 = persIpcSendChangeNotification(uVar4,param_1,*param_2,param_2[1],param_2[2]);
  if (iVar2 != 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2);
      if (0 < iVar3) {
        dlt_user_log_write_string
                  (auStack_830,
                   "pers_send_change_notification => Failed to send change notification. Error:");
        dlt_user_log_write_int(auStack_830,iVar2);
        dlt_user_log_write_finish(auStack_830);
      }
    }
    return 0xffffffe1;
  }
  if (_DAT_6ac9b200 != (char *)0x0) {
    if (*_DAT_6ac9b200 < '\x04') {
      return 0;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,4);
    if (0 < iVar2) {
      dlt_user_log_write_string
                (auStack_830,
                 "pers_send_change_notification => Sent change notification for resource_id :");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_string(auStack_830,"ldbid :");
      dlt_user_log_write_uint(auStack_830,*param_2);
      dlt_user_log_write_string(auStack_830,"user_no:");
      dlt_user_log_write_uint(auStack_830,param_2[1]);
      dlt_user_log_write_string(auStack_830,"seat_no:");
      dlt_user_log_write_uint(auStack_830,param_2[2]);
      dlt_user_log_write_string(auStack_830,"status:");
      dlt_user_log_write_uint(auStack_830,uVar4);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return 0;
}



//==== FUN_3562fc0c @ 3562fc0c size=868

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_3562fc0c(int param_1,int param_2,undefined4 param_3,uint param_4,int param_5)

{
  int iVar1;
  int iVar2;
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  memset(acStack_940,0,0xff);
  iVar1 = 1 - param_4;
  param_2 = param_2 + param_1;
  if (1 < param_4) {
    iVar1 = 0;
  }
  if (param_5 == 1 && param_4 == 0) {
    snprintf(acStack_940,0xff,"%s%s",param_3,_DAT_6adc6c88);
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_840,"database_get_default: update of configurable default DB for ");
        dlt_user_log_write_string(auStack_840,acStack_940);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    if ((&DAT_35641478)[param_2 * 2] == 0) {
      iVar2 = persComDbOpen(acStack_940,1);
      (&DAT_35643478)[param_2 * 2] = iVar2;
    }
    else {
      persComDbClose((&DAT_35643478)[param_2 * 2]);
      (&DAT_35641478)[param_2 * 2] = 0;
      iVar2 = persComDbOpen(acStack_940,1);
      (&DAT_35643478)[param_2 * 2] = iVar2;
    }
    if (-1 < iVar2) {
      (&DAT_35641478)[param_2 * 2] = 1;
    }
  }
  if (param_2 < 0x400) {
    iVar2 = param_2 * 2 + param_4;
    if ((&DAT_35641478)[iVar2] != 0) {
      return (&DAT_35643478)[iVar2];
    }
    if (iVar1 == 0) {
      if (param_4 != 1) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string
                      (auStack_840,
                       "database_get_defaults ==> wrong DefaultType! Cannot extend dbPath with database."
                      );
            dlt_user_log_write_finish(auStack_840);
          }
        }
        return -2;
      }
      snprintf(acStack_940,0xff,"%s%s",param_3,_DAT_6adc6bfc);
    }
    else {
      snprintf(acStack_940,0xff,"%s%s",param_3,_DAT_6adc6c88);
    }
    iVar1 = persComDbOpen(acStack_940,0);
    if (iVar1 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"database_get_defaults ==> persComDbOpen() failed");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      iVar2 = param_2 * 2 + param_4;
      (&DAT_35641478)[iVar2] = 1;
      (&DAT_35643478)[iVar2] = iVar1;
    }
  }
  else {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"database_get_defaults ==> invalid storage type");
        dlt_user_log_write_string(auStack_840,param_3);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar1 = -1;
  }
  return iVar1;
}



//==== FUN_3562ffb8 @ 3562ffb8 size=840

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_3562ffb8(int *param_1)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  int *piVar4;
  int *piVar5;
  char *__s1;
  int iVar6;
  int local_854;
  int local_850;
  char *local_84c;
  int local_848;
  int local_844;
  undefined1 auStack_840 [2076];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_35645478);
  if (iVar1 != 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_840,
                   "pers_change_NotificationCB => Failed to lock mutex on change notification item list."
                  );
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return 0xffeb0001;
  }
  if (DAT_35645490 != 0) {
    uVar3 = 0;
    do {
      piVar5 = (int *)(DAT_35645494 + uVar3 * 4);
      piVar4 = *(int **)(DAT_35645494 + uVar3 * 4);
      if (piVar4 != (int *)0x0) {
        __s1 = (char *)param_1[2];
        iVar1 = strcmp(__s1,(char *)piVar4[1]);
        if ((((iVar1 == 0) && (iVar1 = param_1[1], iVar1 == *piVar4)) &&
            (iVar6 = param_1[3], iVar6 == piVar4[2])) && (iVar2 = param_1[4], iVar2 == piVar4[3])) {
          local_854 = *param_1;
          if (((local_854 != 2) && (local_854 != 3)) && (local_854 != 1)) {
            local_854 = 0;
          }
          local_850 = iVar1;
          local_84c = __s1;
          local_848 = iVar6;
          local_844 = iVar2;
          if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
            if (0 < iVar1) {
              dlt_user_log_write_string
                        (auStack_840,
                         "pers_change_NotificationCB => Calling registered client callback for key :"
                        );
              dlt_user_log_write_string(auStack_840,local_84c);
              dlt_user_log_write_string(auStack_840,"ldbid :");
              dlt_user_log_write_uint(auStack_840,local_850);
              dlt_user_log_write_string(auStack_840,"user_no:");
              dlt_user_log_write_uint(auStack_840,local_848);
              dlt_user_log_write_string(auStack_840,"seat_no:");
              dlt_user_log_write_uint(auStack_840,local_844);
              dlt_user_log_write_string(auStack_840,"status:");
              dlt_user_log_write_uint(auStack_840,local_854);
              dlt_user_log_write_finish(auStack_840);
            }
            piVar5 = (int *)(DAT_35645494 + uVar3 * 4);
          }
          iVar1 = (**(code **)(*piVar5 + 0x10))(&local_854);
          if (iVar1 < 0) {
            if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
              iVar6 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
              if (0 < iVar6) {
                dlt_user_log_write_string
                          (auStack_840,
                           "pers_change_NotificationCB => Failed calling registered callback with error:"
                          );
                dlt_user_log_write_int(auStack_840,iVar1);
                dlt_user_log_write_finish(auStack_840);
              }
            }
          }
          else if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
            if (0 < iVar1) {
              dlt_user_log_write_string
                        (auStack_840,
                         "pers_change_NotificationCB => Successfully called registered client callback."
                        );
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
      }
      uVar3 = uVar3 + 1;
    } while (uVar3 < DAT_35645490);
  }
  pthread_mutex_unlock((pthread_mutex_t *)&DAT_35645478);
  return 0;
}



//==== pers_get_defaults @ 35630338 size=668

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pers_get_defaults(undefined4 param_1,undefined4 param_2,undefined4 *param_3,undefined4 param_4,
                     undefined4 param_5,int param_6)

{
  int iVar1;
  int iVar2;
  int iVar3;
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  iVar3 = 0;
  memset(acStack_940,0,0xff);
  iVar2 = -7;
  do {
    iVar1 = FUN_3562fc0c(*param_3,param_3[4],param_1,iVar3,0);
    if (-1 < iVar1) {
      if (param_6 == 0) {
        iVar2 = persComDbReadKey(iVar1,param_2,param_4,param_5);
      }
      else {
        if (param_6 != 1) {
          if (_DAT_6ac9b200 == (char *)0x0) {
            return iVar2;
          }
          if (*_DAT_6ac9b200 < '\x02') goto LAB_3563040c;
          iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"pers_get_defaults ==> unknown job");
            dlt_user_log_write_finish(auStack_840);
          }
          break;
        }
        iVar2 = persComDbGetKeySize();
      }
      if (-1 < iVar2) {
        if (iVar3 == 0) {
          snprintf(acStack_940,0xff,"%s%s",param_1,_DAT_6adc6c88);
        }
        else {
          snprintf(acStack_940,0xff,"%s%s",param_1,_DAT_6adc6bfc);
        }
        if (_DAT_6ac9b200 == (char *)0x0) {
          return iVar2;
        }
        if (*_DAT_6ac9b200 < '\x04') {
          return iVar2;
        }
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
        if (iVar3 < 1) {
          return iVar2;
        }
        dlt_user_log_write_string(auStack_840,"Default data will be used for Key");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_string(auStack_840,&DAT_3563cb14);
        dlt_user_log_write_string(auStack_840,acStack_940);
        dlt_user_log_write_finish(auStack_840);
        return iVar2;
      }
      if (iVar2 == -0x140003) {
        iVar2 = -7;
      }
    }
    iVar3 = iVar3 + 1;
  } while (iVar3 != 2);
  if (_DAT_6ac9b200 != (char *)0x0) {
LAB_3563040c:
    if ('\x03' < *_DAT_6ac9b200) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"Default data not available for Key");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_string(auStack_840,"Path:");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  return iVar2;
}



//==== database_get @ 35630600 size=904

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int database_get(int *param_1,undefined4 param_2)

{
  uint **ppuVar1;
  int *piVar2;
  char *pcVar3;
  int iVar4;
  int iVar5;
  uint ***pppuVar6;
  int iVar7;
  int iVar8;
  uint ***local_9e4;
  undefined1 local_9e0 [160];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  iVar5 = *param_1 + param_1[4];
  if (iVar5 < 0x400) {
    iVar8 = param_1[3];
    iVar4 = iVar5 * 3 + iVar8;
    if ((&DAT_35645498)[iVar4] != 0) {
      return (&DAT_35648498)[iVar4];
    }
    memset(acStack_940,0,0xff);
    if (iVar8 == 1) {
      snprintf(acStack_940,0xff,"%s%s",param_2,_DAT_6adc6bc0);
    }
    else {
      if (iVar8 != 0) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar5 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar5) {
            dlt_user_log_write_string
                      (auStack_840,
                       "database_get ==> wrong policy! Cannot extend dbPath with database.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        return -2;
      }
      snprintf(acStack_940,0xff,"%s%s",param_2,_DAT_6adc6bf8);
    }
    if (*param_1 == 0) {
      memset(local_9e0,0,0xa0);
      pppuVar6 = (uint ***)&local_9e4;
      iVar8 = 0;
      local_9e4 = pppuVar6;
      do {
        ppuVar1 = (uint **)open("/dev/null",0);
        if ((int)ppuVar1 < 0) {
          if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
            iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
            if (0 < iVar4) {
              dlt_user_log_write_string
                        (auStack_840,"pers_set_fd_lower_limit: Failed to open /dev/null ");
              dlt_user_log_write_string(auStack_840,"). Error :");
              piVar2 = __errno_location();
              pcVar3 = strerror(*piVar2);
              dlt_user_log_write_string(auStack_840,pcVar3);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          iVar4 = persComDbOpen(acStack_940,1);
          if (iVar8 != 0) goto LAB_3563083c;
          goto LAB_35630858;
        }
        pppuVar6 = pppuVar6 + 1;
        *pppuVar6 = ppuVar1;
        iVar8 = iVar8 + 1;
      } while (ppuVar1 < (uint **)0x28);
      iVar4 = persComDbOpen(acStack_940,1);
LAB_3563083c:
      iVar7 = 0;
      pppuVar6 = local_9e4;
      do {
        iVar7 = iVar7 + 1;
        pppuVar6 = pppuVar6 + 1;
        close((int)*pppuVar6);
      } while (iVar7 != iVar8);
    }
    else {
      iVar4 = persComDbOpen(acStack_940,1);
    }
LAB_35630858:
    if (iVar4 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar5 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar5) {
          dlt_user_log_write_string(auStack_840,"database_get ==> persComDbOpen() failed");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      iVar5 = iVar5 * 3 + param_1[3];
      (&DAT_35648498)[iVar5] = iVar4;
      (&DAT_35645498)[iVar5] = 1;
    }
  }
  else {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar5 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"database_get ==> invalid storage type");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar4 = -1;
  }
  return iVar4;
}



//==== database_close_all @ 356309c8 size=1816

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void database_close_all(void)

{
  int iVar1;
  int iVar2;
  int *piVar3;
  char *pcVar4;
  undefined4 *puVar5;
  undefined4 *puVar6;
  undefined4 *puVar7;
  undefined4 *puVar8;
  undefined4 *puVar9;
  undefined4 *puVar10;
  int local_a70;
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  puVar5 = &DAT_35645498;
  puVar8 = &DAT_3564549c;
  puVar6 = &DAT_35641478;
  puVar10 = &DAT_3564347c;
  puVar9 = &DAT_3564849c;
  puVar7 = &DAT_3564147c;
  do {
    if (puVar8[-1] == 1) {
      iVar1 = persComDbClose(puVar9[-1]);
      if (iVar1 < 0) {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
           (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar2)) {
          dlt_user_log_write_string
                    (auStack_840,"database_close_all (WC) ==> persComDbClose() failed:");
          dlt_user_log_write_int(auStack_840,iVar1);
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_35630a64;
      }
      puVar8[-1] = 0;
      snprintf(acStack_a40,0xff,_DAT_6ac828c8,(undefined *)0x6ac9a5a0,_DAT_6adc6bf8);
      if (_DAT_6ac9a590 != 0) {
        if (_DAT_6ac9a588 == 0) {
          if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
            if (0 < iVar1) {
              dlt_user_log_write_string
                        (auStack_840,"pcl_priv_flushCacheDb: Cached database not in cache.");
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        else {
          snprintf(acStack_940,0xff,"%s",acStack_a40);
          local_a70 = pclGetPathWtForCache(acStack_940);
          if (local_a70 < 0) {
            if (_DAT_6ac9b200 != (char *)0x0) {
              if ('\x01' < *_DAT_6ac9b200) {
                iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                if (0 < iVar1) {
                  pcVar4 = 
                  "pcl_priv_flushCacheDb: Failed to get wt database path for cache path. Error code :"
                  ;
LAB_35630edc:
                  dlt_user_log_write_string(auStack_840,pcVar4);
                  dlt_user_log_write_int(auStack_840,local_a70);
                  dlt_user_log_write_finish(auStack_840);
                }
LAB_35630efc:
                if (_DAT_6ac9b200 == (char *)0x0) goto LAB_35630a64;
              }
LAB_35630f08:
              if ('\x02' < *_DAT_6ac9b200) {
                iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
                if (0 < iVar1) {
                  dlt_user_log_write_string
                            (auStack_840,
                             "database_close_all (WC)==> Failed to move the cache back to wt.");
                  dlt_user_log_write_finish(auStack_840);
                }
              }
            }
          }
          else {
            local_a70 = pcocache_copy_file_from_cache_to_wt(acStack_a40,acStack_940);
            if (local_a70 < 0) {
              if (_DAT_6ac9b200 != (char *)0x0) {
                if ('\x01' < *_DAT_6ac9b200) {
                  iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                  if (0 < iVar1) {
                    dlt_user_log_write_string
                              (auStack_840,
                               "pcl_priv_flushCacheDb: Failed to copy cache database from cache (");
                    dlt_user_log_write_string(auStack_840,acStack_a40);
                    dlt_user_log_write_string(auStack_840,")to wt (");
                    dlt_user_log_write_string(auStack_840,acStack_940);
                    pcVar4 = "). Error code :";
                    goto LAB_35630edc;
                  }
                  goto LAB_35630efc;
                }
                goto LAB_35630f08;
              }
            }
            else {
              if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
                 (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4), 0 < iVar1
                 )) {
                dlt_user_log_write_string
                          (auStack_840,"pcl_priv_flushCacheDb: Copied file from cache (");
                dlt_user_log_write_string(auStack_840,acStack_a40);
                dlt_user_log_write_string(auStack_840,")to wt (");
                dlt_user_log_write_string(auStack_840,acStack_940);
                dlt_user_log_write_string(auStack_840,")");
                dlt_user_log_write_finish(auStack_840);
              }
              iVar1 = remove(acStack_a40);
              if (((iVar1 == -1) && (_DAT_6ac9b200 != (char *)0x0)) &&
                 (('\x02' < *_DAT_6ac9b200 &&
                  (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3),
                  0 < iVar1)))) {
                dlt_user_log_write_string
                          (auStack_840,"pcl_priv_flushCacheDb: Failed to remove file (");
                dlt_user_log_write_string(auStack_840,acStack_a40);
                dlt_user_log_write_string(auStack_840,"). Error :");
                piVar3 = __errno_location();
                pcVar4 = strerror(*piVar3);
                dlt_user_log_write_string(auStack_840,pcVar4);
                dlt_user_log_write_finish(auStack_840);
              }
              _DAT_6ac9a588 = 0;
            }
          }
        }
        goto LAB_35630a64;
      }
      if ((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x04')) goto LAB_35630a64;
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
      if (iVar1 < 1) goto LAB_35630a64;
      dlt_user_log_write_string(auStack_840,"pcl_priv_flushCacheDb: PersComCache not initialized.");
      dlt_user_log_write_finish(auStack_840);
      if (puVar5[1] == 1) goto LAB_35630b7c;
LAB_35630a70:
      if (puVar7[-1] != 1) goto LAB_35630a7c;
LAB_35630c04:
      iVar1 = persComDbClose(puVar10[-1]);
      if (-1 < iVar1) {
        puVar7[-1] = 0;
        goto LAB_35630a7c;
      }
      if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar2 < 1))
      goto LAB_35630a7c;
      dlt_user_log_write_string
                (auStack_840,
                 "database_close_all (configurable default) ==> persComDbClose() failed:");
      dlt_user_log_write_int(auStack_840,iVar1);
      dlt_user_log_write_finish(auStack_840);
      iVar1 = puVar6[1];
    }
    else {
LAB_35630a64:
      if (puVar5[1] != 1) goto LAB_35630a70;
LAB_35630b7c:
      iVar1 = persComDbClose(*puVar9);
      if (-1 < iVar1) {
        puVar5[1] = 0;
        goto LAB_35630a70;
      }
      if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar2 < 1))
      goto LAB_35630a70;
      dlt_user_log_write_string(auStack_840,"database_close_all (WT) ==> persComDbClose() failed:");
      dlt_user_log_write_int(auStack_840,iVar1);
      dlt_user_log_write_finish(auStack_840);
      if (puVar7[-1] == 1) goto LAB_35630c04;
LAB_35630a7c:
      iVar1 = puVar6[1];
    }
    if (iVar1 == 1) {
      iVar1 = persComDbClose(*puVar10);
      if (iVar1 < 0) {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
           (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), 0 < iVar2)) {
          dlt_user_log_write_string
                    (auStack_840,"database_close_all (factory default) ==> persComDbClose() failed:"
                    );
          dlt_user_log_write_int(auStack_840,iVar1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      else {
        puVar6[1] = 0;
      }
    }
    puVar5 = puVar5 + 3;
    puVar7 = puVar7 + 2;
    puVar6 = puVar6 + 2;
    puVar10 = puVar10 + 2;
    puVar8 = puVar8 + 3;
    puVar9 = puVar9 + 3;
    if (puVar5 == &DAT_35648498) {
      return;
    }
  } while( true );
}



//==== persistence_get_data @ 35631150 size=1300

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persistence_get_data
              (char *param_1,char *param_2,undefined4 param_3,uint *param_4,undefined4 param_5,
              undefined4 param_6)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  int iVar5;
  char *param0;
  char acStack_940 [256];
  char acStack_840 [2076];
  
  if (param_4[1] == 0xffffffff) {
    uVar4 = param_4[4];
    if (uVar4 == 2) {
      param_4[3] = 1;
      param_4[5] = 0;
      get_db_path_and_key(param_4,param_3,param_2,param_1);
      uVar4 = param_4[4];
    }
    else if (param_4[3] == 0) {
      snprintf(acStack_940,0xff,"%s",param_1);
      pclGetPathWtForCache(acStack_940);
      uVar4 = param_4[4];
      param_1 = acStack_940;
    }
    iVar1 = FUN_3562fc0c(*param_4,uVar4,param_1,0,0);
    if (-1 < iVar1) {
      iVar1 = persComDbReadKey(iVar1,param_2,param_5,param_6);
      if (-1 < iVar1) {
        return iVar1;
      }
      if (iVar1 == -0x140003) {
        iVar1 = -7;
        goto LAB_35631394;
      }
    }
    iVar1 = -0x1b;
LAB_35631394:
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar1;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar1;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_840,2);
    if (iVar2 < 1) {
      return iVar1;
    }
    dlt_user_log_write_string
              (acStack_840,
               "pers_get_ConfigurableData: Could not read ConfigurableDefault data for Key: ");
    dlt_user_log_write_string(acStack_840,param_3);
    dlt_user_log_write_string(acStack_840,", Path: ");
    dlt_user_log_write_string(acStack_840,param_1);
    dlt_user_log_write_finish(acStack_840);
    return iVar1;
  }
  if (param_4[4] < 2) {
    iVar1 = database_get(param_4,param_1);
    if (iVar1 < 0) {
      return -1;
    }
    iVar1 = persComDbReadKey(iVar1,param_2,param_5,param_6);
    if (-1 < iVar1) {
      return iVar1;
    }
    param0 = param_1;
    if (param_4[3] == 0) {
      param0 = acStack_840;
      snprintf(param0,0xff,"%s",param_1);
      pclGetPathWtForCache(param0);
    }
    iVar1 = pers_get_defaults(param0,param_3,param_4,param_5,param_6,0);
    return iVar1;
  }
  if (param_4[4] != 2) {
    return -1;
  }
  iVar1 = custom_client_name_to_id(param_1,1);
  snprintf(acStack_940,0x80,"%s%s","/Data",param_1);
  if (6 < iVar1) {
    iVar1 = -0x18;
    goto LAB_35631220;
  }
  if (*(int *)(iVar1 * 0x44 + 0x6ac9ae5c) == 0) {
    iVar2 = check_valid_idx(iVar1);
    if (iVar2 != -1) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_840,4), 0 < iVar2)) {
        dlt_user_log_write_string(acStack_840,"OnDemandLoading of plugin:");
        uVar3 = get_custom_client_lib_name(iVar1);
        dlt_user_log_write_string(acStack_840,uVar3);
        dlt_user_log_write_finish(acStack_840);
      }
      iVar2 = load_custom_library(iVar1,(undefined *)0x6ac9ae40 + iVar1 * 0x44);
      if ((iVar2 == 1) && (*(int *)(iVar1 * 0x44 + 0x6ac9ae5c) != 0)) goto LAB_356311e8;
    }
    iVar1 = -0x18;
    goto LAB_35631220;
  }
LAB_356311e8:
  iVar2 = iVar1 * 0x44;
  iVar5 = *(int *)((undefined *)0x6ac9ae40 + iVar2);
  if (iVar5 == 0) {
    iVar5 = init_custom_library(iVar1);
    if (iVar5 < 0) {
      iVar5 = *(int *)((undefined *)0x6ac9ae40 + iVar2);
      goto LAB_356311fc;
    }
    *(undefined4 *)((undefined *)0x6ac9ae40 + iVar2) = 1;
  }
  else {
LAB_356311fc:
    if (iVar5 != 1) {
      iVar1 = -1;
      goto LAB_35631220;
    }
  }
  memset(acStack_840,0,0x80);
  if ((char)param_4[0x28] == '\0') {
    snprintf(acStack_840,0x80,"0x%08X/%s/%s",*param_4,(char *)(param_4 + 0x18),param_2);
  }
  else {
    snprintf(acStack_840,0x80,"0x%08X/%s",*param_4,(char *)(param_4 + 0x28));
  }
  (**(code **)(iVar1 * 0x44 + 0x6ac9ae5c))(acStack_840,param_5,param_6);
  iVar1 = get_pcl_error_from_pccl();
  if (0 < iVar1) {
    return iVar1;
  }
LAB_35631220:
  param_4[5] = 0;
  param_4[3] = 1;
  get_db_path_and_key(param_4,param_2,0,param_1);
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_840,4);
    if (0 < iVar2) {
      dlt_user_log_write_string
                (acStack_840,"Plugin data not available. Try to get default data of key:");
      dlt_user_log_write_string(acStack_840,param_2);
      dlt_user_log_write_finish(acStack_840);
    }
  }
  iVar2 = pers_get_defaults(param_1,param_3,param_4,param_5,param_6,0);
  if (0 < iVar2) {
    iVar1 = iVar2;
  }
  return iVar1;
}



//==== persistence_set_data @ 35631698 size=1360

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persistence_set_data
              (char *param_1,char *param_2,undefined4 param_3,uint *param_4,undefined4 param_5,
              int param_6)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  int iVar5;
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  if (param_4[1] == 0xffffffff) {
    uVar4 = param_4[4];
    if (uVar4 == 2) {
      param_4[3] = 1;
      param_4[5] = 0;
      get_db_path_and_key(param_4,param_3,param_2,param_1);
      uVar4 = param_4[4];
    }
    else if (param_4[3] == 0) {
      snprintf(acStack_940,0xff,"%s",param_1);
      pclGetPathWtForCache(acStack_940);
      uVar4 = param_4[4];
      param_1 = acStack_940;
    }
    iVar1 = FUN_3562fc0c(*param_4,uVar4,param_1,0,1);
    if (-1 < iVar1) {
      iVar1 = persComDbWriteKey(iVar1,param_2,param_5,param_6);
      if (-1 < iVar1) {
        return iVar1;
      }
      if (iVar1 == -0x140003) {
        iVar1 = -7;
        goto LAB_35631944;
      }
    }
    iVar1 = -0x1b;
LAB_35631944:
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
    dlt_user_log_write_string
              (auStack_840,
               "pers_set_ConfigurableData: Could not set ConfigurableDefault data for Key: ");
    dlt_user_log_write_string(auStack_840,param_3);
    dlt_user_log_write_string(auStack_840,", Path: ");
    dlt_user_log_write_string(auStack_840,param_1);
    dlt_user_log_write_finish(auStack_840);
    return iVar1;
  }
  if (param_4[4] < 2) {
    iVar1 = database_get(param_4,param_1);
    if (iVar1 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"persistence_set_data ==> no resource config table")
          ;
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,param_2);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      return -6;
    }
    iVar1 = persComDbWriteKey(iVar1,param_2,param_5,param_6);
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
      dlt_user_log_write_string(auStack_840,"persistence_set_data ==> persComDbWriteKey() failure");
      dlt_user_log_write_finish(auStack_840);
      return iVar1;
    }
    if (param_4[4] != 1) {
      return iVar1;
    }
    iVar2 = FUN_3562fa48(param_2,param_4,2);
    if (-1 < iVar2) {
      return iVar1;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_840,"persistence_set_data ==> failed to send notification signal");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    goto LAB_356317d8;
  }
  if (param_4[4] != 2) {
    return -1;
  }
  iVar1 = custom_client_name_to_id(param_1,1);
  if (iVar1 < 7) {
    if (*(int *)(iVar1 * 0x44 + 0x6ac9ae78) != 0) {
LAB_35631714:
      iVar2 = iVar1 * 0x44;
      iVar5 = *(int *)((undefined *)0x6ac9ae40 + iVar2);
      if (iVar5 == 0) {
        iVar5 = init_custom_library(iVar1);
        if (iVar5 < 0) {
          iVar5 = *(int *)((undefined *)0x6ac9ae40 + iVar2);
          goto LAB_35631728;
        }
        *(undefined4 *)((undefined *)0x6ac9ae40 + iVar2) = 1;
      }
      else {
LAB_35631728:
        if (iVar5 != 1) {
          return -1;
        }
      }
      memset(acStack_940,0,0x80);
      if ((char)param_4[0x28] == '\0') {
        snprintf(acStack_940,0x80,"0x%08X/%s/%s",*param_4,(char *)(param_4 + 0x18),param_2);
      }
      else {
        snprintf(acStack_940,0x80,"0x%08X/%s",*param_4,(char *)(param_4 + 0x28));
      }
      (**(code **)(iVar1 * 0x44 + 0x6ac9ae78))(acStack_940,param_5,param_6);
      iVar1 = get_pcl_error_from_pccl();
      if (iVar1 < 1 || iVar1 != param_6) {
        return iVar1;
      }
      if (*param_4 == 0xff) {
        return iVar1;
      }
      iVar2 = FUN_3562fa48(param_2,param_4,2);
      if (-1 < iVar2) {
        return iVar1;
      }
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_840,"persistence_set_data - failed to send notification signal");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356317d8;
    }
    iVar2 = check_valid_idx();
    if (iVar2 != -1) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"OnDemandLoading of plugin:");
          uVar3 = get_custom_client_lib_name(iVar1);
          dlt_user_log_write_string(auStack_840,uVar3);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar2 = load_custom_library(iVar1,(undefined *)0x6ac9ae40 + iVar1 * 0x44);
      if ((iVar2 == 1) && (*(int *)(iVar1 * 0x44 + 0x6ac9ae78) != 0)) goto LAB_35631714;
    }
  }
  iVar2 = -0x18;
LAB_356317d8:
  return iVar2;
}



//==== persistence_get_data_size @ 35631c1c size=1232

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persistence_get_data_size(char *param_1,char *param_2,undefined4 param_3,uint *param_4)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  int iVar5;
  char *param0;
  char acStack_940 [256];
  char acStack_840 [2076];
  
  if (param_4[1] == 0xffffffff) {
    uVar4 = param_4[4];
    if (uVar4 == 2) {
      param_4[3] = 1;
      param_4[5] = 0;
      get_db_path_and_key(param_4,param_3,param_2,param_1);
      uVar4 = param_4[4];
    }
    else if (param_4[3] == 0) {
      snprintf(acStack_940,0xff,"%s",param_1);
      pclGetPathWtForCache(acStack_940);
      uVar4 = param_4[4];
      param_1 = acStack_940;
    }
    iVar1 = FUN_3562fc0c(*param_4,uVar4,param_1,0,0);
    if (-1 < iVar1) {
      iVar1 = persComDbGetKeySize(iVar1,param_2);
      if (-1 < iVar1) {
        return iVar1;
      }
      if (iVar1 == -0x140003) {
        iVar1 = -7;
        goto LAB_35631e28;
      }
    }
    iVar1 = -0x1b;
LAB_35631e28:
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar1;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar1;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_840,2);
    if (iVar2 < 1) {
      return iVar1;
    }
    dlt_user_log_write_string
              (acStack_840,
               "pers_get_ConfigurableDataSize: Could not read ConfigurableDefault size for Key: ");
    dlt_user_log_write_string(acStack_840,param_3);
    dlt_user_log_write_string(acStack_840,", Path: ");
    dlt_user_log_write_string(acStack_840,param_1);
    dlt_user_log_write_finish(acStack_840);
    return iVar1;
  }
  if (param_4[4] < 2) {
    iVar1 = database_get(param_4,param_1);
    if (iVar1 < 0) {
      return -1;
    }
    iVar1 = persComDbGetKeySize(iVar1,param_2);
    if (-1 < iVar1) {
      return iVar1;
    }
    param0 = param_1;
    if (param_4[3] == 0) {
      param0 = acStack_840;
      snprintf(param0,0xff,"%s",param_1);
      pclGetPathWtForCache(param0);
    }
    iVar1 = pers_get_defaults(param0,param_3,param_4,0,0,1);
    return iVar1;
  }
  if (param_4[4] != 2) {
    return -1;
  }
  iVar1 = custom_client_name_to_id(param_1,1);
  if (6 < iVar1) {
    iVar1 = -0x18;
    goto LAB_35631ccc;
  }
  if (*(int *)(iVar1 * 0x44 + 0x6ac9ae58) == 0) {
    iVar2 = check_valid_idx();
    if (iVar2 != -1) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_840,4), 0 < iVar2)) {
        dlt_user_log_write_string(acStack_840,"OnDemandLoading of plugin:");
        uVar3 = get_custom_client_lib_name(iVar1);
        dlt_user_log_write_string(acStack_840,uVar3);
        dlt_user_log_write_finish(acStack_840);
      }
      iVar2 = load_custom_library(iVar1,(undefined *)0x6ac9ae40 + iVar1 * 0x44);
      if ((iVar2 == 1) && (*(int *)(iVar1 * 0x44 + 0x6ac9ae58) != 0)) goto LAB_35631c94;
    }
    iVar1 = -0x18;
    goto LAB_35631ccc;
  }
LAB_35631c94:
  iVar2 = iVar1 * 0x44;
  iVar5 = *(int *)((undefined *)0x6ac9ae40 + iVar2);
  if (iVar5 == 0) {
    iVar5 = init_custom_library(iVar1);
    if (iVar5 < 9) {
      iVar5 = *(int *)((undefined *)0x6ac9ae40 + iVar2);
      goto LAB_35631ca8;
    }
    *(undefined4 *)((undefined *)0x6ac9ae40 + iVar2) = 1;
  }
  else {
LAB_35631ca8:
    if (iVar5 != 1) {
      iVar1 = -1;
      goto LAB_35631ccc;
    }
  }
  memset(acStack_840,0,0x80);
  if ((char)param_4[0x28] == '\0') {
    snprintf(acStack_840,0x80,"0x%08X/%s/%s",*param_4,(char *)(param_4 + 0x18),param_2);
  }
  else {
    snprintf(acStack_840,0x80,"0x%08X/%s",*param_4,(char *)(param_4 + 0x28));
  }
  (**(code **)(iVar1 * 0x44 + 0x6ac9ae58))(acStack_840);
  iVar1 = get_pcl_error_from_pccl();
  if (0 < iVar1) {
    return iVar1;
  }
LAB_35631ccc:
  param_4[5] = 0;
  param_4[3] = 1;
  get_db_path_and_key(param_4,param_2,0,param_1);
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_840,4);
    if (0 < iVar2) {
      dlt_user_log_write_string
                (acStack_840,"Plugin data not available. Try to get size of default data for key:");
      dlt_user_log_write_string(acStack_840,param_2);
      dlt_user_log_write_finish(acStack_840);
    }
  }
  iVar2 = pers_get_defaults(param_1,param_3,param_4,0,0,1);
  if (0 < iVar2) {
    iVar1 = iVar2;
  }
  return iVar1;
}



//==== persistence_delete_data @ 35632118 size=1224

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persistence_delete_data(char *param_1,char *param_2,undefined4 param_3,uint *param_4)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  int iVar5;
  char acStack_938 [256];
  undefined1 auStack_838 [2072];
  
  if (param_4[1] == 0xffffffff) {
    uVar4 = param_4[4];
    if (uVar4 == 2) {
      param_4[3] = 1;
      param_4[5] = 0;
      get_db_path_and_key(param_4,param_3,param_2,param_1);
      uVar4 = param_4[4];
    }
    else if (param_4[3] == 0) {
      snprintf(acStack_938,0xff,"%s",param_1);
      pclGetPathWtForCache(acStack_938);
      uVar4 = param_4[4];
      param_1 = acStack_938;
    }
    iVar1 = FUN_3562fc0c(*param_4,uVar4,param_1,0,1);
    if (-1 < iVar1) {
      iVar1 = persComDbDeleteKey(iVar1,param_2);
      if (-1 < iVar1) {
        return iVar1;
      }
      if (iVar1 == -0x140003) {
        iVar1 = -7;
        goto LAB_3563241c;
      }
    }
    iVar1 = -0x1b;
LAB_3563241c:
    if (_DAT_6ac9b200 == (char *)0x0) {
      return iVar1;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return iVar1;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
    if (iVar2 < 1) {
      return iVar1;
    }
    dlt_user_log_write_string
              (auStack_838,
               "pers_delete_ConfigurableData: Could not delete ConfigurableDefault value for Key: ")
    ;
    dlt_user_log_write_string(auStack_838,param_3);
    dlt_user_log_write_string(auStack_838,", Path: ");
    dlt_user_log_write_string(auStack_838,param_1);
    dlt_user_log_write_finish(auStack_838);
    return iVar1;
  }
  if (param_4[4] != 2) {
    iVar1 = database_get(param_4,param_1);
    if (iVar1 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_838,"persistence_delete_data ==> no resource config table");
          dlt_user_log_write_string(auStack_838,param_1);
          dlt_user_log_write_string(auStack_838,param_2);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      return -6;
    }
    iVar1 = persComDbDeleteKey(iVar1,param_2);
    if (iVar1 < 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_838,"persistence_delete_data => persComDbDeleteKey failed: ");
          dlt_user_log_write_string(auStack_838,param_2);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      if (iVar1 == -0x140003) {
        iVar1 = -7;
      }
      else {
        iVar1 = -0x1b;
      }
    }
    if (param_4[4] == 1) {
      FUN_3562fa48(param_2,param_4,3);
      return iVar1;
    }
    return iVar1;
  }
  iVar1 = custom_client_name_to_id(param_1,1);
  if (6 < iVar1) {
    return -0x18;
  }
  if (*(int *)(iVar1 * 0x44 + 0x6ac9ae50) == 0) {
    iVar2 = check_valid_idx();
    if (iVar2 == -1) {
      return -0x18;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"OnDemandLoading of plugin:");
        uVar3 = get_custom_client_lib_name(iVar1);
        dlt_user_log_write_string(auStack_838,uVar3);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    iVar2 = load_custom_library(iVar1,(undefined *)0x6ac9ae40 + iVar1 * 0x44);
    if (iVar2 != 1) {
      return -0x18;
    }
    if (*(int *)(iVar1 * 0x44 + 0x6ac9ae50) == 0) {
      return -0x18;
    }
  }
  iVar2 = iVar1 * 0x44;
  iVar5 = *(int *)((undefined *)0x6ac9ae40 + iVar2);
  if (iVar5 == 0) {
    iVar5 = init_custom_library(iVar1);
    if (-1 < iVar5) {
      *(undefined4 *)((undefined *)0x6ac9ae40 + iVar2) = 1;
      goto LAB_35632258;
    }
    iVar5 = *(int *)((undefined *)0x6ac9ae40 + iVar2);
  }
  if (iVar5 != 1) {
    return 0;
  }
LAB_35632258:
  memset(acStack_938,0,0x80);
  if ((char)param_4[0x28] == '\0') {
    snprintf(acStack_938,0x80,"0x%08X/%s/%s",*param_4,(char *)(param_4 + 0x18),param_2);
  }
  else {
    snprintf(acStack_938,0x80,"0x%08X/%s",*param_4,(char *)(param_4 + 0x28));
  }
  (**(code **)(iVar1 * 0x44 + 0x6ac9ae50))(acStack_938);
  iVar1 = get_pcl_error_from_pccl();
  if (iVar1 < 0) {
    return iVar1;
  }
  if (*param_4 == 0xff) {
    return iVar1;
  }
  iVar1 = FUN_3562fa48(param_2,param_4,3);
  if (-1 < iVar1) {
    return iVar1;
  }
  if (_DAT_6ac9b200 == (char *)0x0) {
    return iVar1;
  }
  if (*_DAT_6ac9b200 < '\x02') {
    return iVar1;
  }
  iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
  if (iVar2 < 1) {
    return iVar1;
  }
  dlt_user_log_write_string
            (auStack_838,"persistence_delete_data - failed to send notification signal");
  dlt_user_log_write_finish(auStack_838);
  return iVar1;
}



//==== persistence_notify_on_change @ 35632610 size=3008

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4
persistence_notify_on_change
          (char *param_1,int param_2,int param_3,int param_4,int param_5,int param_6)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  size_t sVar4;
  int iVar5;
  int *piVar6;
  int *piVar7;
  int *piVar8;
  uint uVar9;
  char *pcVar10;
  void *__ptr;
  uint uVar11;
  undefined1 auStack_840 [2076];
  
  if (param_6 != 0) {
    if (param_6 != 1) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_840,"persistence_notify_on_change => Invalid policy specified :");
          dlt_user_log_write_int(auStack_840,param_6);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      return 0xffffffff;
    }
    iVar3 = pthread_mutex_lock((pthread_mutex_t *)&DAT_35645478);
    uVar11 = DAT_35645490;
    if (iVar3 == 0) {
      if (DAT_35645490 != 0) {
        uVar9 = 0;
        piVar8 = DAT_35645494;
        do {
          piVar7 = (int *)*piVar8;
          if (piVar7 != (int *)0x0) {
            pcVar10 = (char *)piVar7[1];
            iVar3 = strcmp(param_1,pcVar10);
            if ((((iVar3 == 0) && (param_2 == *piVar7)) && (param_3 == piVar7[2])) &&
               ((param_4 == piVar7[3] && (param_5 == piVar7[4])))) {
              if (uVar9 < uVar11) {
                if (pcVar10 != (char *)0x0) {
                  free(pcVar10);
                  piVar7 = (int *)*piVar8;
                }
                free(piVar7);
                *piVar8 = 0;
                if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
                  iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
                  if (0 < iVar3) {
                    dlt_user_log_write_string
                              (auStack_840,
                               "pers_remove_change_notif_item => Unregistered change notification callback for:"
                              );
                    dlt_user_log_write_string(auStack_840,param_1);
                    dlt_user_log_write_string(auStack_840,"ldbid :");
                    dlt_user_log_write_uint(auStack_840,param_2);
                    dlt_user_log_write_string(auStack_840,"user_no:");
                    dlt_user_log_write_uint(auStack_840,param_3);
                    dlt_user_log_write_string(auStack_840,"seat_no:");
                    dlt_user_log_write_uint(auStack_840,param_4);
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
                iVar3 = persIpcUnRegisterSpecificNotifyOnChange(param_1);
                pthread_mutex_unlock((pthread_mutex_t *)&DAT_35645478);
                if (iVar3 == 0) {
                  iVar3 = pthread_mutex_lock((pthread_mutex_t *)&DAT_35645478);
                  if (iVar3 != 0) {
                    if (_DAT_6ac9b200 == (char *)0x0) {
                      return 0;
                    }
                    if (*_DAT_6ac9b200 < '\x02') {
                      return 0;
                    }
                    iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                    if (iVar3 < 1) {
                      return 0;
                    }
                    dlt_user_log_write_string
                              (auStack_840,
                               "pers_get_change_notif_item_list_size => Failed to lock mutex on change notification item list."
                              );
                    dlt_user_log_write_finish(auStack_840);
                    return 0;
                  }
                  if ((DAT_35645494 == (int *)0x0) || (DAT_35645490 == 0)) {
                    pthread_mutex_unlock((pthread_mutex_t *)&DAT_35645478);
                  }
                  else {
                    iVar3 = 0;
                    piVar8 = DAT_35645494;
                    do {
                      piVar7 = piVar8 + 1;
                      if (*piVar8 != 0) {
                        iVar3 = iVar3 + 1;
                      }
                      piVar8 = piVar7;
                    } while (piVar7 != DAT_35645494 + DAT_35645490);
                    pthread_mutex_unlock((pthread_mutex_t *)&DAT_35645478);
                    if (iVar3 != 0) {
                      return 0;
                    }
                  }
                  iVar3 = pthread_mutex_lock((pthread_mutex_t *)&DAT_35645478);
                  piVar8 = DAT_35645494;
                  uVar11 = DAT_35645490;
                  if (iVar3 == 0) {
                    if (DAT_35645494 != (int *)0x0) {
                      if (DAT_35645490 != 0) {
                        uVar9 = 0;
                        piVar7 = DAT_35645494;
                        do {
                          __ptr = (void *)*piVar7;
                          uVar9 = uVar9 + 1;
                          if (__ptr != (void *)0x0) {
                            if (*(void **)((int)__ptr + 4) != (void *)0x0) {
                              free(*(void **)((int)__ptr + 4));
                              __ptr = (void *)*piVar7;
                            }
                            free(__ptr);
                          }
                          piVar7 = piVar7 + 1;
                        } while (uVar9 != uVar11);
                      }
                      free(piVar8);
                      DAT_35645494 = (int *)0x0;
                      DAT_35645490 = 0;
                      DAT_3564b498 = 0;
                    }
                    pthread_mutex_unlock((pthread_mutex_t *)&DAT_35645478);
                    return 0;
                  }
                  if (_DAT_6ac9b200 == (char *)0x0) {
                    return 0;
                  }
                  if (*_DAT_6ac9b200 < '\x02') {
                    return 0;
                  }
                  iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
                  if (iVar3 < 1) {
                    return 0;
                  }
                  dlt_user_log_write_string
                            (auStack_840,
                             "pers_release_change_notif_item_list => Failed to lock mutex on change notification item list."
                            );
                  dlt_user_log_write_finish(auStack_840);
                  return 0;
                }
                goto LAB_356328a0;
              }
              break;
            }
          }
          uVar9 = uVar9 + 1;
          piVar8 = piVar8 + 1;
        } while (uVar9 != uVar11);
      }
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_840,
                     "pers_remove_change_notif_item => No change notification callback registered for:"
                    );
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"ldbid :");
          dlt_user_log_write_uint(auStack_840,param_2);
          dlt_user_log_write_string(auStack_840,"user_no:");
          dlt_user_log_write_uint(auStack_840,param_3);
          dlt_user_log_write_string(auStack_840,"seat_no:");
          dlt_user_log_write_uint(auStack_840,param_4);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_35645478);
    }
    else {
      if (_DAT_6ac9b200 == (char *)0x0) {
        return 0xfffffc16;
      }
      if ('\x01' < *_DAT_6ac9b200) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_840,
                     "pers_remove_change_notif_item => Failed to lock mutex on change notification item list."
                    );
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
LAB_356328a0:
    if (_DAT_6ac9b200 == (char *)0x0) {
      return 0xfffffc16;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return 0xfffffc16;
    }
    iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (iVar3 < 1) {
      return 0xfffffc16;
    }
    dlt_user_log_write_string
              (auStack_840,
               "persistence_notify_on_change => Failed to remove change notification context from the list."
              );
    dlt_user_log_write_finish(auStack_840);
    return 0xfffffc16;
  }
  iVar3 = pthread_mutex_lock((pthread_mutex_t *)&DAT_35645478);
  piVar8 = DAT_35645494;
  uVar11 = DAT_35645490;
  if (iVar3 != 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string
                  (auStack_840,
                   "pers_add_change_notif_item => Failed to lock mutex on change notification item list."
                  );
        dlt_user_log_write_finish(auStack_840);
      }
    }
    goto LAB_356327d0;
  }
  if (DAT_35645490 == 0) {
    if (DAT_3564b498 != 0) {
      uVar9 = 0;
      bVar1 = false;
      goto LAB_35632934;
    }
    sVar4 = 0x40;
    DAT_3564b498 = 0x10;
    uVar9 = 0;
    uVar11 = 0;
LAB_35632f1c:
    uVar2 = DAT_3564b498;
    DAT_35645494 = realloc(piVar8,sVar4);
    if (DAT_35645494 != (int *)0x0) {
      bVar1 = false;
      memset(DAT_35645494 + uVar11,0,(uVar2 - uVar11) * 4);
      goto LAB_35632934;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string
                  (auStack_840,
                   "pers_realloc_change_notif_item_list => Error re-allocating memory for change notification list."
                  );
        dlt_user_log_write_finish(auStack_840);
      }
    }
    DAT_3564b498 = uVar11;
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string
                  (auStack_840,
                   "pers_add_change_notif_item => Error reallocating change notification item list."
                  );
        dlt_user_log_write_finish(auStack_840);
      }
    }
LAB_35632e70:
    piVar8 = (int *)0xffffffff;
LAB_35632774:
    piVar7 = (int *)0x0;
  }
  else {
    piVar7 = DAT_35645494 + -1;
    uVar9 = 0;
    do {
      piVar7 = piVar7 + 1;
      piVar6 = (int *)*piVar7;
      uVar9 = uVar9 + 1;
      if ((((piVar6 != (int *)0x0) && (iVar3 = strcmp(param_1,(char *)piVar6[1]), iVar3 == 0)) &&
          (param_2 == *piVar6)) &&
         (((param_3 == piVar6[2] && (param_4 == piVar6[3])) && (param_5 == piVar6[4])))) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3);
          if (0 < iVar3) {
            dlt_user_log_write_string
                      (auStack_840,
                       "pers_add_change_notif_item => Callback already registered for resourceID:");
            dlt_user_log_write_string(auStack_840,param_1);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        piVar8 = (int *)0x0;
        goto LAB_35632774;
      }
    } while (uVar9 != uVar11);
    uVar9 = 0;
    if (*piVar8 != 0) {
      uVar9 = 0;
      piVar7 = piVar8;
      do {
        uVar9 = uVar9 + 1;
        if (uVar9 == uVar11) {
          if (DAT_3564b498 <= uVar9) {
            sVar4 = DAT_3564b498 << 3;
            uVar11 = DAT_3564b498;
            DAT_3564b498 = DAT_3564b498 << 1;
            goto LAB_35632f1c;
          }
          bVar1 = false;
          goto LAB_35632934;
        }
        piVar7 = piVar7 + 1;
      } while (*piVar7 != 0);
    }
    bVar1 = true;
LAB_35632934:
    piVar7 = malloc(0x14);
    if (piVar7 == (int *)0x0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_840,
                     "pers_add_change_notif_item => Error allocating memory for change notification context."
                    );
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_35632e70;
    }
    *piVar7 = 0;
    piVar7[1] = 0;
    piVar7[2] = 0;
    piVar7[3] = 0;
    piVar7[4] = 0;
    sVar4 = strlen(param_1);
    pcVar10 = malloc(sVar4 + 1);
    piVar7[1] = (int)pcVar10;
    if (pcVar10 == (char *)0x0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_840,
                     "pers_add_change_notif_item => Error allocating memory for change notification context info (resourceID)."
                    );
          dlt_user_log_write_finish(auStack_840);
        }
      }
LAB_35632a2c:
      piVar8 = (int *)0xffffffff;
    }
    else {
      snprintf(pcVar10,sVar4 + 1,"%s",param_1);
      piVar7[2] = param_3;
      *piVar7 = param_2;
      piVar7[3] = param_4;
      piVar7[4] = param_5;
      iVar3 = persIpcRegisterSpecificNotifyOnChange(FUN_3562ffb8,param_1);
      if (iVar3 != 0) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar5 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
          if (0 < iVar5) {
            dlt_user_log_write_string
                      (auStack_840,
                       "pers_add_change_notif_item => Failed to register for change notifications. Error:"
                      );
            dlt_user_log_write_int(auStack_840,iVar3);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_35632a2c;
      }
      if (!bVar1) {
        uVar9 = DAT_35645490;
        DAT_35645490 = DAT_35645490 + 1;
      }
      DAT_35645494[uVar9] = (int)piVar7;
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_840,
                     "pers_add_change_notif_item => Registered change notification callback for key :"
                    );
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"ldbid :");
          dlt_user_log_write_uint(auStack_840,param_2);
          dlt_user_log_write_string(auStack_840,"user_no:");
          dlt_user_log_write_uint(auStack_840,param_3);
          dlt_user_log_write_string(auStack_840,"seat_no:");
          dlt_user_log_write_uint(auStack_840,param_4);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      piVar7 = (int *)0x0;
      piVar8 = piVar7;
    }
  }
  pthread_mutex_unlock((pthread_mutex_t *)&DAT_35645478);
  if (piVar7 != (int *)0x0) {
    if ((void *)piVar7[1] != (void *)0x0) {
      free((void *)piVar7[1]);
    }
    free(piVar7);
  }
  if (piVar8 == (int *)0x0) {
    return 0;
  }
LAB_356327d0:
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
    if (0 < iVar3) {
      dlt_user_log_write_string
                (auStack_840,
                 "persistence_notify_on_change => Failed to add change notification context to the list."
                );
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return 0xfffffc16;
}



//==== pers_rct_close_all @ 35633288 size=180

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void pers_rct_close_all(void)

{
  int iVar1;
  int iVar2;
  int iVar3;
  undefined1 auStack_830 [2072];
  
  iVar3 = 0;
  do {
    iVar1 = get_resource_cfg_table_by_idx(iVar3);
    if (-1 < iVar1) {
      iVar1 = persComRctClose();
      if (iVar1 != 0) {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
           (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar2)) {
          dlt_user_log_write_string
                    (auStack_830,"pers_rct_close_all() => persComRctClose() call failed. Error :");
          dlt_user_log_write_int(auStack_830,iVar1);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      invalidate_resource_cfg_table(iVar3);
    }
    iVar3 = iVar3 + 1;
  } while (iVar3 != 0x400);
  return;
}



//==== get_persistence_handle_idx @ 35633348 size=236

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int get_persistence_handle_idx(void)

{
  int iVar1;
  undefined1 auStack_828 [2072];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)(undefined *)0x6ac96938);
  if (iVar1 == 0) {
    if (_DAT_6ac96968 < 1) {
      if (DAT_35640430 < 0xff) {
        iVar1 = DAT_35640430;
        DAT_35640430 = DAT_35640430 + 1;
      }
      else {
        if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
           (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar1)) {
          dlt_user_log_write_string
                    (auStack_828,"get_persistence_handle_idx => Reached maximum of open handles: ");
          dlt_user_log_write_int(auStack_828,0x100);
          dlt_user_log_write_finish(auStack_828);
        }
        iVar1 = -4;
      }
    }
    else {
      _DAT_6ac96968 = _DAT_6ac96968 + -1;
      iVar1 = *(int *)((undefined *)0x6ac96970 + _DAT_6ac96968 * 4);
    }
    pthread_mutex_unlock((pthread_mutex_t *)(undefined *)0x6ac96938);
  }
  else {
    iVar1 = 0;
  }
  return iVar1;
}



//==== set_persistence_handle_close_idx @ 35633450 size=92

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void set_persistence_handle_close_idx(undefined4 param_1)

{
  int iVar1;
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)(undefined *)0x6ac96938);
  if (iVar1 != 0) {
    return;
  }
  if (_DAT_6ac96968 < 0x100) {
    iVar1 = _DAT_6ac96968 * 4;
    _DAT_6ac96968 = _DAT_6ac96968 + 1;
    *(undefined4 *)((undefined *)0x6ac96970 + iVar1) = param_1;
  }
  pthread_mutex_unlock((pthread_mutex_t *)(undefined *)0x6ac96938);
  return;
}



//==== close_all_persistence_handle @ 356334bc size=136

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void close_all_persistence_handle(void)

{
  int iVar1;
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)(undefined *)0x6ac96938);
  if (iVar1 == 0) {
    memset((undefined *)0x6ac96970,0,0x400);
    memset((undefined *)0x6ac97170,0,0x400);
    memset(&DAT_6ac97970,0,0x400);
    DAT_35640430 = 1;
    _DAT_6ac96968 = 0;
    pthread_mutex_unlock((pthread_mutex_t *)(undefined *)0x6ac96938);
    return;
  }
  return;
}



//==== pcl_priv_LifecycleRequestCB @ 35633560 size=392

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 pcl_priv_LifecycleRequestCB(undefined4 param_1,uint param_2)

{
  int iVar1;
  undefined1 auStack_830 [2076];
  
  if ((param_2 & 3) == 0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_830,"pcl_priv_LifecycleRequestCB => Unknown lifecycle request :");
      dlt_user_log_write_int(auStack_830,param_2);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    if (DAT_3564c0b8 != 0) {
      pthread_join(DAT_3564c0b8,(void **)0x0);
      DAT_3564c0b8 = 0;
    }
    DAT_3564c0bc = param_1;
    DAT_3564c0c0 = param_2;
    iVar1 = pthread_create(&DAT_3564c0b8,(pthread_attr_t *)0x0,FUN_356338c8,(void *)0x0);
    if (iVar1 == 0) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
         (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,4), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_830,"pcl_priv_LifecycleRequestCB => Shutdown thread started...");
        dlt_user_log_write_finish(auStack_830);
      }
      return 7;
    }
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_830,"pcl_priv_LifecycleRequestCB => Failed to create shutdown thread.");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return 2;
}



//==== process_prepare_shutdown @ 35633708 size=424

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void process_prepare_shutdown(int param_1)

{
  bool bVar1;
  int iVar2;
  int *piVar3;
  char *pcVar4;
  int iVar5;
  int *piVar6;
  undefined4 *puVar7;
  undefined1 auStack_840 [2076];
  
  iVar5 = 0;
  piVar6 = (int *)0x6ac9796c;
  do {
    while (piVar6 = piVar6 + 1, *piVar6 != 1) {
LAB_35633744:
      iVar5 = iVar5 + 1;
      if (iVar5 == 0x100) goto LAB_356337f4;
    }
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,3), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_840,
                 "process_prepare_shutdown => File still opened ! Call pclFileClose() before calling process_prepare_shutdown()"
                );
      dlt_user_log_write_finish(auStack_840);
    }
    iVar2 = close(iVar5);
    if (iVar2 != -1) {
      DataMemoryBarrier(0xf);
      do {
        bVar1 = (bool)hasExclusiveAccess(piVar6);
      } while (!bVar1);
      *piVar6 = *piVar6 + -1;
      DataMemoryBarrier(0xf);
      goto LAB_35633744;
    }
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2), iVar2 < 1))
    goto LAB_35633744;
    dlt_user_log_write_string(auStack_840,"process_prepare_shutdown => failed to close file: ");
    iVar5 = iVar5 + 1;
    piVar3 = __errno_location();
    pcVar4 = strerror(*piVar3);
    dlt_user_log_write_string(auStack_840,pcVar4);
    dlt_user_log_write_finish(auStack_840);
  } while (iVar5 != 0x100);
LAB_356337f4:
  pers_rct_close_all();
  database_close_all();
  if (param_1 != 1) {
    return;
  }
  close_all_persistence_handle();
  iVar5 = 0;
  puVar7 = (undefined4 *)&DAT_6ac9ae4c;
  do {
    if ((code *)*puVar7 != (code *)0x0) {
      (*(code *)*puVar7)();
      dlclose(puVar7[-2]);
      invalidate_custom_plugin(iVar5);
    }
    iVar5 = iVar5 + 1;
    puVar7 = puVar7 + 0x11;
  } while (iVar5 != 7);
  return;
}



//==== FUN_356338c8 @ 356338c8 size=584

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356338c8(void)

{
  int iVar1;
  int iVar2;
  char *pcVar3;
  undefined1 auStack_828 [2072];
  
  prctl(0xf,"pcl_shutdn_req",0,0,0);
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"pers_shutdown_thread: Processing shutdown request =");
      dlt_user_log_write_uint(auStack_828,DAT_3564c0c0);
      dlt_user_log_write_string(auStack_828,"requestID =");
      dlt_user_log_write_uint(auStack_828,DAT_3564c0bc);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  iVar1 = pclLockOpMutex();
  if (iVar1 < 0) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return 0;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return 0;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
    if (iVar1 < 1) {
      return 0;
    }
    dlt_user_log_write_string
              (auStack_828,"pers_shutdown_thread: Failed to lock PCL operation mutex.");
    dlt_user_log_write_finish(auStack_828);
    return 0;
  }
  pers_lock_access(2);
  process_prepare_shutdown(1);
  iVar1 = persIpcLifecycleRequestComplete(DAT_3564c0bc,1);
  if (iVar1 == 1) {
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x04')) ||
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,4), iVar2 < 1))
    goto LAB_356339a8;
    pcVar3 = "pers_shutdown_thread: Successfully confirmed LifecycleRequest with status :";
  }
  else {
    if (((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) ||
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), iVar2 < 1))
    goto LAB_356339a8;
    pcVar3 = "pers_shutdown_thread: Failed to confirm LifecycleRequest with error :";
  }
  dlt_user_log_write_string(auStack_828,pcVar3);
  dlt_user_log_write_int(auStack_828,iVar1);
  dlt_user_log_write_finish(auStack_828);
LAB_356339a8:
  iVar1 = pclUnlockOpMutex();
  if (((iVar1 < 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,3);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_828,"pers_shutdown_thread: Failed to unlock PCL operation mutex.");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  return 0;
}



//==== pers_lock_access @ 35633b3c size=52

void pers_lock_access(uint param_1)

{
  bool bVar1;
  
  if ((param_1 & DAT_3564c0c4) != 0) {
    return;
  }
  DataMemoryBarrier(0xf);
  do {
    bVar1 = (bool)hasExclusiveAccess(0x3564c0c4);
  } while (!bVar1);
  DAT_3564c0c4 = DAT_3564c0c4 + param_1;
  DataMemoryBarrier(0xf);
  return;
}



//==== pers_unlock_access @ 35633b74 size=56

void pers_unlock_access(uint param_1)

{
  bool bVar1;
  
  if ((param_1 & DAT_3564c0c4) != param_1) {
    return;
  }
  DataMemoryBarrier(0xf);
  do {
    bVar1 = (bool)hasExclusiveAccess(0x3564c0c4);
  } while (!bVar1);
  DAT_3564c0c4 = DAT_3564c0c4 - (param_1 & DAT_3564c0c4);
  DataMemoryBarrier(0xf);
  return;
}



//==== isAccessLocked @ 35633bb0 size=20

bool isAccessLocked(void)

{
  return DAT_3564c0c4 != 0;
}



//==== pers_admin_service_init_ipc @ 35633ec8 size=180

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 pers_admin_service_init_ipc(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 *local_82c;
  undefined1 auStack_828 [2072];
  
  local_82c = &LAB_35633bc8;
  iVar1 = persIpcRegisterToPAS(&local_82c,(undefined *)0x6ac9a5a0,5,_DAT_6ac82870);
  if (iVar1 == 0) {
    uVar3 = 0;
  }
  else {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"Failed to register to PAS with error code");
        dlt_user_log_write_int(auStack_828,iVar1);
        dlt_user_log_write_finish(auStack_828);
      }
    }
    uVar3 = 0xffffffff;
  }
  return uVar3;
}



//==== pers_admin_service_deinit_ipc @ 35633f94 size=144

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 pers_admin_service_deinit_ipc(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 auStack_828 [2076];
  
  iVar1 = persIpcUnRegisterFromPAS(5);
  if (iVar1 == 0) {
    uVar3 = 0;
  }
  else {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_828,"Failed to unregister from PAS with error code");
      dlt_user_log_write_int(auStack_828,iVar1);
      dlt_user_log_write_finish(auStack_828);
    }
    uVar3 = 0xffffffff;
  }
  return uVar3;
}



//==== custom_client_name_to_id @ 35634030 size=592

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 custom_client_name_to_id(char *param_1,int param_2)

{
  int iVar1;
  char *pcVar2;
  undefined1 auStack_828 [2076];
  
  if (param_2 == 0) {
    iVar1 = strcmp(param_1,"early");
    if (iVar1 == 0) {
      return 0;
    }
    iVar1 = strcmp(param_1,"secure");
    if (iVar1 == 0) {
      return 1;
    }
    iVar1 = strcmp(param_1,"emergency");
    if (iVar1 == 0) {
      return 2;
    }
    iVar1 = strcmp(param_1,"hwinfo");
    if (iVar1 == 0) {
      return 3;
    }
    iVar1 = strcmp(param_1,"custom1");
    if (iVar1 == 0) {
      return 4;
    }
    iVar1 = strcmp(param_1,"custom2");
    if (iVar1 == 0) {
      return 5;
    }
    iVar1 = strcmp(param_1,"custom3");
    if (iVar1 == 0) {
      return 6;
    }
    if (_DAT_6ac9b200 == (char *)0x0) {
      return 7;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return 7;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
  }
  else {
    pcVar2 = strstr(param_1,"early");
    if (pcVar2 != (char *)0x0) {
      return 0;
    }
    pcVar2 = strstr(param_1,"secure");
    if (pcVar2 != (char *)0x0) {
      return 1;
    }
    pcVar2 = strstr(param_1,"emergency");
    if (pcVar2 != (char *)0x0) {
      return 2;
    }
    pcVar2 = strstr(param_1,"hwinfo");
    if (pcVar2 != (char *)0x0) {
      return 3;
    }
    pcVar2 = strstr(param_1,"custom1");
    if (pcVar2 != (char *)0x0) {
      return 4;
    }
    pcVar2 = strstr(param_1,"custom2");
    if (pcVar2 != (char *)0x0) {
      return 5;
    }
    pcVar2 = strstr(param_1,"custom3");
    if (pcVar2 != (char *)0x0) {
      return 6;
    }
    if (_DAT_6ac9b200 == (char *)0x0) {
      return 7;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return 7;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
  }
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_828,"custom_libname_to_id - error - id not found for lib:");
    dlt_user_log_write_string(auStack_828,param_1);
    dlt_user_log_write_finish(auStack_828);
  }
  return 7;
}



//==== get_custom_libraries @ 356342c8 size=1300

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 get_custom_libraries(void)

{
  char *pcVar1;
  int iVar2;
  char *pcVar3;
  int iVar4;
  int *piVar5;
  undefined4 uVar6;
  undefined4 *puVar7;
  stat sStack_890;
  undefined1 auStack_838 [2072];
  
  pcVar1 = getenv("PERS_CLIENT_LIB_CUSTOM_LOAD");
  if (pcVar1 == (char *)0x0) {
    pcVar1 = "/etc/pclCustomLibConfigFile.cfg";
  }
  else {
    iVar2 = __xstat(3,pcVar1,&sStack_890);
    if (iVar2 == 0) {
      if ((sStack_890.st_mode & 0xf000) != 0x4000) goto LAB_35634334;
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_838,"Custom PCL plugin config. file :");
          dlt_user_log_write_string(auStack_838,pcVar1);
          dlt_user_log_write_string(auStack_838,"is a directory. Using default config. settings...")
          ;
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
    else if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"Custom PCL plugin config. file :");
        dlt_user_log_write_string(auStack_838,pcVar1);
        dlt_user_log_write_string(auStack_838,"does not exist.  Using default config. settings...");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    pcVar1 = "/etc/pclCustomLibConfigFile.cfg";
  }
LAB_35634334:
  pcVar3 = _DAT_6ac9b200;
  puVar7 = (undefined4 *)&DAT_3564c0c8;
  do {
    puVar7[0x10] = 0xffffffff;
    puVar7 = puVar7 + 0x11;
  } while (puVar7 != &DAT_3564c2a4);
  if ((pcVar3 != (char *)0x0) && ('\x03' < *pcVar3)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_838,"Parsing plugin configuration file:");
      dlt_user_log_write_string(auStack_838,pcVar1);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  iVar2 = __xstat(3,pcVar1,&sStack_890);
  if (iVar2 == -1) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"lload config file error - can\'t stat config file:");
        dlt_user_log_write_string(auStack_838,pcVar1);
        piVar5 = __errno_location();
        pcVar1 = strerror(*piVar5);
        dlt_user_log_write_string(auStack_838,pcVar1);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    return 0xffffffeb;
  }
  if (sStack_890.st_size < 0x15) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,4);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_838,"Config file has <= 20 bytes. No plugin will be loaded");
        dlt_user_log_write_string(auStack_838,pcVar1);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    return 0;
  }
  iVar2 = open(pcVar1,0);
  if (iVar2 == -1) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_838,"load config file error - no file with plugins available:");
        dlt_user_log_write_string(auStack_838,pcVar1);
        piVar5 = __errno_location();
        pcVar1 = strerror(*piVar5);
        dlt_user_log_write_string(auStack_838,pcVar1);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    return 0xffffffec;
  }
  pcVar1 = mmap((void *)0x0,sStack_890.st_size,2,2,iVar2,0);
  if (pcVar1 == (char *)0xffffffff) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_838,"load config file error - mapping of file failed");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    uVar6 = 0xffffffed;
  }
  else {
    pcVar3 = strtok(pcVar1," \n");
    iVar4 = custom_client_name_to_id(pcVar3,0);
    if (6 < iVar4) {
      munmap(pcVar1,sStack_890.st_size);
      close(iVar2);
      return 0xffffffee;
    }
    (&DAT_3564c108)[iVar4 * 0x11] = 1;
    pcVar3 = strtok((char *)0x0," \n");
    strncpy(&DAT_3564c0c8 + iVar4 * 0x44,pcVar3,0x40);
    (&DAT_3564c107)[iVar4 * 0x44] = 0;
    if (pcVar3 != (char *)0x0) {
      while (pcVar3 = strtok((char *)0x0," \n"), pcVar3 != (char *)0x0) {
        iVar4 = custom_client_name_to_id();
        if (6 < iVar4) {
          uVar6 = 0xffffffee;
          goto LAB_35634628;
        }
        (&DAT_3564c108)[iVar4 * 0x11] = 1;
        pcVar3 = strtok((char *)0x0," \n");
        if (pcVar3 == (char *)0x0) break;
        strncpy(&DAT_3564c0c8 + iVar4 * 0x44,pcVar3,0x40);
        (&DAT_3564c107)[iVar4 * 0x44] = 0;
      }
    }
    uVar6 = 0;
LAB_35634628:
    munmap(pcVar1,sStack_890.st_size);
  }
  close(iVar2);
  return uVar6;
}



//==== get_custom_client_lib_name @ 35634824 size=36

undefined * get_custom_client_lib_name(int param_1)

{
  if (param_1 < 7) {
    return &DAT_3564c0c8 + param_1 * 0x44;
  }
  return (undefined *)0x0;
}



//==== init_custom_library @ 3563484c size=296

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 init_custom_library(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  code *pcVar3;
  undefined1 auStack_830 [2076];
  
  pcVar3 = *(code **)(param_1 * 0x44 + 0x6ac9ae70);
  if (pcVar3 == (code *)0x0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_830,"Function custom_plugin_init() not available for plugin:");
      uVar1 = get_custom_client_lib_name(param_1);
      dlt_user_log_write_string(auStack_830,uVar1);
      dlt_user_log_write_finish(auStack_830);
    }
    return 0xffffffea;
  }
  if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_830,"Initialize Plugin:");
      uVar1 = get_custom_client_lib_name(param_1);
      dlt_user_log_write_string(auStack_830,uVar1);
      dlt_user_log_write_finish(auStack_830);
    }
    pcVar3 = *(code **)(param_1 * 0x44 + 0x6ac9ae70);
  }
  uVar1 = (*pcVar3)();
  return uVar1;
}



//==== load_custom_library @ 35634988 size=2160

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 load_custom_library(uint param_1,int param_2)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  undefined1 auStack_838 [2072];
  
  if (param_1 < 7) {
    iVar1 = dlopen(&DAT_3564c0c8 + param_1 * 0x44,1);
    *(int *)(param_2 + 4) = iVar1;
    if (iVar1 != 0) {
      dlerror();
      uVar2 = dlsym(iVar1,"plugin_handle_close");
      *(undefined4 *)(param_2 + 0x20) = uVar2;
      iVar3 = dlerror();
      if ((((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) &&
         (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_delete_data");
      *(undefined4 *)(param_2 + 0x10) = uVar2;
      iVar3 = dlerror();
      if (((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)))) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_handle_get_data");
      *(undefined4 *)(param_2 + 0x24) = uVar2;
      iVar3 = dlerror();
      if (((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)))) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_get_data");
      *(undefined4 *)(param_2 + 0x1c) = uVar2;
      iVar3 = dlerror();
      if ((((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) &&
         (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_init");
      *(undefined4 *)(param_2 + 0x30) = uVar2;
      iVar3 = dlerror();
      if (((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)))) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_deinit");
      *(undefined4 *)(param_2 + 0xc) = uVar2;
      iVar3 = dlerror();
      if (((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)))) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_handle_open");
      *(undefined4 *)(param_2 + 0x28) = uVar2;
      iVar3 = dlerror();
      if ((((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) &&
         (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_handle_set_data");
      *(undefined4 *)(param_2 + 0x2c) = uVar2;
      iVar3 = dlerror();
      if (((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)))) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_set_data");
      *(undefined4 *)(param_2 + 0x38) = uVar2;
      iVar3 = dlerror();
      if (((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)))) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_handle_get_size");
      *(undefined4 *)(param_2 + 0x40) = uVar2;
      iVar3 = dlerror();
      if ((((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) &&
         (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_get_size");
      *(undefined4 *)(param_2 + 0x18) = uVar2;
      iVar3 = dlerror();
      if (((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)))) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_create_backup");
      *(undefined4 *)(param_2 + 8) = uVar2;
      iVar3 = dlerror();
      if (((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)))) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_restore_backup");
      *(undefined4 *)(param_2 + 0x34) = uVar2;
      iVar3 = dlerror();
      if ((((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x02' < *_DAT_6ac9b200)) &&
         (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_get_backup");
      *(undefined4 *)(param_2 + 0x14) = uVar2;
      iVar3 = dlerror();
      if (((iVar3 != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar4)))) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar3);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar2 = dlsym(iVar1,"plugin_get_status_notification_clbk");
      *(undefined4 *)(param_2 + 0x3c) = uVar2;
      iVar1 = dlerror();
      if (((iVar1 != 0) && (_DAT_6ac9b200 != (char *)0x0)) &&
         (('\x02' < *_DAT_6ac9b200 &&
          (iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3), 0 < iVar3)))) {
        dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
        dlt_user_log_write_string(auStack_838,iVar1);
        dlt_user_log_write_finish(auStack_838);
      }
      iVar1 = init_custom_library(param_1);
      if (iVar1 < 0) {
        *(undefined4 *)((undefined *)0x6ac9ae40 + param_1 * 0x44) = 0;
        return 1;
      }
      *(undefined4 *)((undefined *)0x6ac9ae40 + param_1 * 0x44) = 1;
      return 1;
    }
    uVar2 = dlerror();
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"load_custom_library - error:");
      dlt_user_log_write_string(auStack_838,uVar2);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  else if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
          (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_838,"load_custom_library - error: - customLib out of bounds");
    dlt_user_log_write_finish(auStack_838);
  }
  return 0xffffffe9;
}



//==== load_all_custom_libraries @ 35635288 size=64

void load_all_custom_libraries(void)

{
  int iVar1;
  int iVar2;
  undefined *puVar3;
  
  iVar2 = 0;
  puVar3 = (undefined *)0x6ac9ae40;
  do {
    iVar1 = load_custom_library(iVar2,puVar3);
    iVar2 = iVar2 + 1;
    puVar3 = puVar3 + 0x44;
    if (iVar1 < 0) {
      return;
    }
  } while (iVar2 != 7);
  return;
}



//==== check_valid_idx @ 356352d0 size=176

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 check_valid_idx(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_828 [2076];
  
  if (6 < param_1) {
    return 0xffffffff;
  }
  uVar2 = 1;
  if ((&DAT_3564c108)[param_1 * 0x11] != 1) {
    iVar1 = get_custom_libraries();
    if (iVar1 < 0) {
      if (_DAT_6ac9b200 == (char *)0x0) {
        return 0xffffffff;
      }
      if (*_DAT_6ac9b200 < '\x03') {
        return 0xffffffff;
      }
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,3);
      if (iVar1 < 1) {
        return 0xffffffff;
      }
      dlt_user_log_write_string(auStack_828,"get_custom_libraries() failed.");
      dlt_user_log_write_finish(auStack_828);
      return 0xffffffff;
    }
    uVar2 = (&DAT_3564c108)[param_1 * 0x11];
  }
  return uVar2;
}



//==== invalidate_custom_plugin @ 35635390 size=132

void invalidate_custom_plugin(int param_1)

{
  int iVar1;
  
  iVar1 = param_1 * 0x44;
  *(undefined4 *)((undefined *)0x6ac9ae40 + iVar1) = 0;
  (&DAT_3564c108)[param_1 * 0x11] = 0xffffffff;
  *(undefined4 *)(&DAT_6ac9ae44 + iVar1) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae70) = 0;
  *(undefined4 *)(&DAT_6ac9ae4c + iVar1) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae68) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae60) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae64) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae6c) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae5c) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae78) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae50) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae7c) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae80) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae58) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae48) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae54) = 0;
  *(undefined4 *)(iVar1 + 0x6ac9ae74) = 0;
  return;
}



//==== get_pcl_error_from_pccl @ 35635420 size=328

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int get_pcl_error_from_pccl(int param_1)

{
  int iVar1;
  int iVar2;
  char *pcVar3;
  undefined1 auStack_830 [2076];
  
  if (-0x410008 < param_1) {
    if (param_1 < -0x410005) {
      pcVar3 = "key not found";
      iVar2 = -7;
      goto LAB_35635464;
    }
    if (param_1 == -0x410001) {
      iVar2 = -0x20;
      pcVar3 = "not initialized";
      goto LAB_35635464;
    }
  }
  iVar2 = -1;
  pcVar3 = "generic error";
  if (-1 < param_1) {
    return param_1;
  }
LAB_35635464:
  if (((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) &&
     (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"get_pcl_error_from_pccl");
    dlt_user_log_write_string(auStack_830,&DAT_3563e12c);
    dlt_user_log_write_int(auStack_830,param_1);
    dlt_user_log_write_string(auStack_830,"> -> <");
    dlt_user_log_write_int(auStack_830,iVar2);
    dlt_user_log_write_string(auStack_830,&DAT_3563e138);
    dlt_user_log_write_string(auStack_830,pcVar3);
    dlt_user_log_write_string(auStack_830,")");
    dlt_user_log_write_finish(auStack_830);
  }
  return iVar2;
}



//==== get_table_id @ 35635590 size=40

undefined4 get_table_id(int param_1,int *param_2)

{
  undefined4 uVar1;
  
  if (0x7f < param_1) {
    *param_2 = 0;
    return 0;
  }
  *param_2 = param_1;
  if (param_1 == 0) {
    uVar1 = 1;
  }
  else {
    uVar1 = 2;
  }
  return uVar1;
}



//==== get_resource_cfg_table_by_idx @ 356355b8 size=24

undefined4 get_resource_cfg_table_by_idx(int param_1)

{
  return *(undefined4 *)((undefined *)0x6ac80868 + param_1 * 4);
}



//==== invalidate_resource_cfg_table @ 356355d8 size=52

void invalidate_resource_cfg_table(int param_1)

{
  *(undefined4 *)((undefined *)0x6ac80868 + param_1 * 4) = 0xffffffff;
  *(undefined4 *)((undefined *)0x6ac98550 + param_1 * 4) = 0;
  return;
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



//==== get_db_path_and_key @ 35635894 size=1036

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 get_db_path_and_key(uint *param_1,char *param_2,char *param_3,char *param_4)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  bool bVar4;
  
  uVar2 = param_1[1];
  if (uVar2 == 0xffffffff) {
    if (param_1[5] == 0) {
      snprintf(param_3,0x80,"%s",param_2);
      uVar3 = *param_1;
      uVar2 = param_1[3];
      goto LAB_35635924;
    }
    snprintf(param_3,0x80,"%s/%s","/configurableDefaultData",param_2);
    uVar3 = *param_1;
    param_1[3] = 1;
    if (uVar3 < 0x80) {
      if (uVar3 == 0) goto LAB_35635bdc;
      goto LAB_35635ac8;
    }
  }
  else {
    uVar3 = *param_1;
    bVar4 = 0xfe < uVar3;
    if (uVar3 != 0xff) {
      bVar4 = 0x7e < uVar3;
    }
    if (bVar4 && (uVar3 != 0xff && uVar3 != 0x7f)) {
      if (param_3 != (char *)0x0) {
LAB_35635990:
        if (param_1[2] != 0) {
          snprintf(param_3,0x80,"/%x%s%d%s%d/%s",uVar3,_DAT_6adc6b4c,uVar2,_DAT_6adc6bc0,param_1[2],
                   param_2);
          uVar3 = *param_1;
          uVar2 = param_1[3];
          goto LAB_35635924;
        }
        snprintf(param_3,0x80,"/%x%s%d/%s",uVar3,_DAT_6adc6b4c,uVar2,param_2);
        uVar3 = *param_1;
        goto LAB_35635920;
      }
      uVar2 = param_1[3];
    }
    else {
      if (param_3 != (char *)0x0) {
        uVar3 = param_1[2];
        if (uVar2 == 0) {
          if (uVar3 != 0) goto LAB_35635b3c;
          snprintf(param_3,0x80,"%s/%s",_DAT_6adc6c04,param_2);
        }
        else if (uVar3 == 0) {
          snprintf(param_3,0x80,"%s%d/%s",_DAT_6adc6b4c,uVar2,param_2);
        }
        else {
LAB_35635b3c:
          snprintf(param_3,0x80,"%s%d%s%d/%s",_DAT_6adc6b4c,uVar2,_DAT_6adc6bc0,uVar3,param_2);
        }
        uVar3 = *param_1;
        bVar4 = 0xfe < uVar3;
        if (uVar3 != 0xff) {
          bVar4 = 0x7e < uVar3;
        }
        if (bVar4 && (uVar3 != 0xff && uVar3 != 0x7f)) {
          uVar2 = param_1[1];
          goto LAB_35635990;
        }
      }
LAB_35635920:
      uVar2 = param_1[3];
LAB_35635924:
      if (uVar3 < 0x80) {
        if (uVar3 == 0) {
          if (uVar2 == 0) {
            uVar2 = param_1[5];
            iVar1 = 0x230;
            goto joined_r0x35635b10;
          }
          if (uVar2 != 1) {
            return 1;
          }
LAB_35635bdc:
          uVar2 = param_1[5];
          iVar1 = 600;
joined_r0x35635b10:
          if (uVar2 == 0) {
            snprintf(param_4,0xff,(char *)**(undefined4 **)((int)&__DT_PLTGOT + iVar1),
                     (undefined *)0x6ac9a5a0,"");
            return 1;
          }
          snprintf(param_4,0xff,(char *)**(undefined4 **)((int)&__DT_PLTGOT + iVar1),
                   (undefined *)0x6ac9a5a0,param_3);
          return 1;
        }
        if (uVar2 == 0) {
          uVar2 = param_1[5];
          iVar1 = 0x234;
          goto joined_r0x35635954;
        }
        if (uVar2 != 1) {
          return 1;
        }
LAB_35635ac8:
        uVar2 = param_1[5];
        iVar1 = 0x260;
joined_r0x35635954:
        if (uVar2 == 0) {
          snprintf(param_4,0xff,(char *)**(undefined4 **)((int)&__DT_PLTGOT + iVar1),
                   (undefined *)0x6ac9a5a0,uVar3,"");
          return 1;
        }
        snprintf(param_4,0xff,(char *)**(undefined4 **)((int)&__DT_PLTGOT + iVar1),
                 (undefined *)0x6ac9a5a0,uVar3,param_3);
        return 1;
      }
    }
    if (uVar2 == 0) {
      iVar1 = 0x2c0;
      if (param_1[5] == 0) {
        snprintf(param_4,0xff,_DAT_6ac828c8,(undefined *)0x6ac9a5a0,"");
        return 0;
      }
      goto LAB_35635a60;
    }
    if (uVar2 != 1) {
      return 0;
    }
  }
  iVar1 = 0x268;
  if (param_1[5] == 0) {
    snprintf(param_4,0xff,_DAT_6adc6b9c,(undefined *)0x6ac9a5a0,"");
    return 0;
  }
LAB_35635a60:
  snprintf(param_4,0xff,(char *)**(undefined4 **)((int)&__DT_PLTGOT + iVar1),(undefined *)0x6ac9a5a0
           ,param_3);
  return 0;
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



//==== pclCreateOpMutex @ 356362a4 size=168

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void pclCreateOpMutex(void)

{
  int iVar1;
  int iVar2;
  pthread_mutexattr_t pStack_82c;
  undefined1 auStack_828 [2072];
  
  pthread_mutexattr_init(&pStack_82c);
  pthread_mutexattr_settype(&pStack_82c,1);
  iVar1 = pthread_mutex_init((pthread_mutex_t *)&DAT_3564d2a8,&pStack_82c);
  if (iVar1 != 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_828,"pclCreateOpMutex: Failed to create gPclOpMtx. Error code: ");
        dlt_user_log_write_int(auStack_828,iVar1);
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  return;
}



//==== pclLockOpMutex @ 3563635c size=296

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 pclLockOpMutex(void)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_828 [2072];
  
  pthread_once((pthread_once_t *)&DAT_3564d2c0,(__init_routine *)(undefined *)0x6ac6c548);
  iVar1 = pthread_mutex_trylock((pthread_mutex_t *)&DAT_3564d2a8);
  if (iVar1 == 0) {
    return 0;
  }
  if (iVar1 == 0x10) {
    iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3564d2a8);
    if (iVar1 == 0) {
      return 0;
    }
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_828,
                 "pclLockOpMutex: pthread_mutex_lock call failed to lock PCL operation mutex. Error code: "
                );
      dlt_user_log_write_int(auStack_828,iVar1);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
          (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar2)) {
    dlt_user_log_write_string
              (auStack_828,
               "pclLockOpMutex: pthread_mutex_trylock call failed to lock PCL operation mutex. Error code: "
              );
    dlt_user_log_write_int(auStack_828,iVar1);
    dlt_user_log_write_finish(auStack_828);
  }
  return 0xffffffff;
}



//==== pclUnlockOpMutex @ 3563649c size=148

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 pclUnlockOpMutex(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 auStack_828 [2076];
  
  iVar1 = pthread_mutex_unlock((pthread_mutex_t *)&DAT_3564d2a8);
  if (iVar1 == 0) {
    uVar3 = 0;
  }
  else {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_828,"pclUnlockOpMutex: Failed to unlock PCL operation mutex. Error code: ")
      ;
      dlt_user_log_write_int(auStack_828,iVar1);
      dlt_user_log_write_finish(auStack_828);
    }
    uVar3 = 0xffffffff;
  }
  return uVar3;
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



//==== pclGetPathWtForCache @ 356366c8 size=340

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 pclGetPathWtForCache(char *param_1)

{
  int iVar1;
  char local_828 [4];
  char acStack_824 [4];
  char acStack_820 [4];
  undefined1 local_81c;
  
  if (param_1 == (char *)0x0) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,local_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(local_828,"pclGetPathWtForCache: Invalid parameters.");
      dlt_user_log_write_finish(local_828);
    }
  }
  else {
    iVar1 = strncmp("/Data/mnt-rd",param_1,0xc);
    if (iVar1 == 0) {
      local_828[0] = '/';
      local_828[1] = 'D';
      local_828[2] = 'a';
      local_828[3] = 't';
      acStack_824[0] = 'a';
      acStack_824[1] = '/';
      acStack_824[2] = 'm';
      acStack_824[3] = 'n';
      acStack_820[0] = 't';
      acStack_820[1] = '-';
      acStack_820[2] = 'w';
      acStack_820[3] = 't';
      local_81c = 0;
      strncat(local_828,param_1 + 0xc,0xf2);
      snprintf(param_1,0xff,"%s",local_828);
      return 0;
    }
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,local_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(local_828,"pclGetPathWtForCache: Not a cache path (");
      dlt_user_log_write_string(local_828,param_1);
      dlt_user_log_write_string(local_828,")");
      dlt_user_log_write_finish(local_828);
    }
  }
  return 0xfffffc15;
}



//==== key_val_cmp @ 3563683c size=44

undefined4 key_val_cmp(uint *param_1,uint *param_2)

{
  if (*param_2 == *param_1) {
    return 0;
  }
  if (*param_2 < *param_1) {
    return 0xffffffff;
  }
  return 1;
}



//==== key_val_rel @ 35636868 size=36

void key_val_rel(void *param_1)

{
  if (*(void **)((int)param_1 + 4) != (void *)0x0) {
    free(*(void **)((int)param_1 + 4));
  }
  free(param_1);
  return;
}



//==== key_val_dup @ 3563688c size=84

undefined4 * key_val_dup(undefined4 *param_1)

{
  size_t sVar1;
  undefined4 *puVar2;
  char *__dest;
  
  sVar1 = strlen((char *)param_1[1]);
  puVar2 = malloc(8);
  if (puVar2 != (undefined4 *)0x0) {
    *puVar2 = *param_1;
    __dest = malloc(sVar1 + 1);
    puVar2[1] = __dest;
    if (__dest != (char *)0x0) {
      strncpy(__dest,(char *)param_1[1],sVar1 + 1);
    }
  }
  return puVar2;
}



//==== fillCharTokenArray @ 356368e0 size=164

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void fillCharTokenArray(void)

{
  byte *pbVar1;
  uint uVar2;
  int iVar3;
  
  _DAT_6ac9a640 = _DAT_6ac9ae38;
  if (_DAT_6ac9a630 != 0) {
    uVar2 = 0;
    iVar3 = 1;
    pbVar1 = _DAT_6ac9ae38;
    do {
      uVar2 = uVar2 + 1;
      if ((*pbVar1 < 0x7f) && (((undefined *)0x6ac7cd18)[*pbVar1] != '\x01')) {
        *pbVar1 = 0;
        if (0xfe < iVar3) {
          return;
        }
        *(byte **)(&DAT_6ac9a640 + iVar3 * 4) = pbVar1 + 1;
        iVar3 = iVar3 + 1;
        _DAT_6ac9a638 = _DAT_6ac9a638 + 1;
      }
      pbVar1 = pbVar1 + 1;
    } while (uVar2 < _DAT_6ac9a630);
  }
  return;
}



//==== createAndStoreFileNames @ 3563699c size=200

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void createAndStoreFileNames(void)

{
  undefined4 *__ptr;
  size_t sVar1;
  undefined4 uVar2;
  int iVar3;
  char *__s;
  
  DAT_3564d314 = jsw_rbnew((undefined *)0x6ac6d078,(undefined *)0x6ac6d118,(undefined *)0x6ac6d0d0);
  if (DAT_3564d314 == 0) {
    return;
  }
  if (_DAT_6ac9a638 < 0) {
    return;
  }
  iVar3 = 0;
  do {
    __ptr = malloc(8);
    if (__ptr != (undefined4 *)0x0) {
      __s = *(char **)(&DAT_6ac9a640 + iVar3 * 4);
      sVar1 = strlen(__s);
      uVar2 = pclCrc32(0,__s,sVar1);
      __ptr[1] = "";
      *__ptr = uVar2;
      jsw_rbinsert(DAT_3564d314,__ptr);
      free(__ptr);
    }
    iVar3 = iVar3 + 1;
  } while (iVar3 <= _DAT_6ac9a638);
  return;
}



//==== readBlacklistConfigFile @ 35636a88 size=556

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 readBlacklistConfigFile(char *param_1)

{
  int iVar1;
  int *piVar2;
  int iVar3;
  char *pcVar4;
  stat sStack_890;
  undefined1 auStack_838 [2076];
  
  if (param_1 == (char *)0x0) {
    return 0xffffffff;
  }
  memset(&sStack_890,0,0x58);
  iVar1 = __xstat(3,param_1,&sStack_890);
  if (iVar1 != -1) {
    _DAT_6ac9a630 = sStack_890.st_size;
  }
  iVar1 = open(param_1,0);
  if (iVar1 == -1) {
    if (_DAT_6ac9b200 == (char *)0x0) {
      return 0xffffffff;
    }
    if (*_DAT_6ac9b200 < '\x03') {
      return 0xffffffff;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3);
    if (iVar1 < 1) {
      return 0xffffffff;
    }
    pcVar4 = "configReader::readConfigFile ==> Error file open";
  }
  else {
    if (_DAT_6ac9a630 == 0) {
      if ((_DAT_6ac9b200 != (char *)0x0) && ('\x02' < *_DAT_6ac9b200)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,3);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_838,"configReader::readConfigFile ==> Error file size is 0:");
          dlt_user_log_write_string(auStack_838,param_1);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      close(iVar1);
      return 0xffffffff;
    }
    _DAT_6ac9ae38 = mmap((void *)0x0,_DAT_6ac9a630,2,2,iVar1,0);
    if (_DAT_6ac9ae38 != (void *)0xffffffff) {
      _DAT_6ac9a638 = 0;
      fillCharTokenArray();
      createAndStoreFileNames();
      munmap(_DAT_6ac9ae38,_DAT_6ac9a630);
      close(iVar1);
      return 0;
    }
    _DAT_6ac9ae38 = (void *)0x0;
    close(iVar1);
    if (_DAT_6ac9b200 == (char *)0x0) {
      return 0xffffffff;
    }
    if (*_DAT_6ac9b200 < '\x02') {
      return 0xffffffff;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_838,2);
    if (iVar1 < 1) {
      return 0xffffffff;
    }
    pcVar4 = "configReader::readConfigFile ==> Error mapping the file:";
  }
  dlt_user_log_write_string(auStack_838,pcVar4);
  dlt_user_log_write_string(auStack_838,param_1);
  piVar2 = __errno_location();
  pcVar4 = strerror(*piVar2);
  dlt_user_log_write_string(auStack_838,pcVar4);
  dlt_user_log_write_finish(auStack_838);
  return 0xffffffff;
}



//==== need_backup_key @ 35636cd4 size=208

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int need_backup_key(undefined4 param_1)

{
  undefined4 *__ptr;
  uint uVar1;
  int iVar2;
  undefined1 auStack_828 [2072];
  
  __ptr = malloc(8);
  iVar2 = DAT_3564d314;
  if (__ptr != (undefined4 *)0x0) {
    if (DAT_3564d314 != 0) {
      *__ptr = param_1;
      uVar1 = jsw_rbfind(iVar2,__ptr);
      iVar2 = 1 - uVar1;
      if (1 < uVar1) {
        iVar2 = 0;
      }
      free(__ptr);
      return iVar2;
    }
    free(__ptr);
  }
  if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
     (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_828,"need_backup_key ==> item or gRb_tree_bl is NULL");
    dlt_user_log_write_finish(auStack_828);
  }
  return -1;
}



//==== pclBackupDoFileCopy @ 35636db4 size=100

ssize_t pclBackupDoFileCopy(int param_1,int param_2)

{
  ssize_t sVar1;
  stat sStack_68;
  
  memset(&sStack_68,0,0x58);
  __fxstat(3,param_1,&sStack_68);
  sVar1 = sendfile(param_2,param_1,(off_t *)0x0,sStack_68.st_size);
  lseek(param_2,0,0);
  return sVar1;
}



//==== pclCreateFile @ 35636e18 size=480

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclCreateFile(char *param_1)

{
  char *pcVar1;
  size_t sVar2;
  char **ppcVar3;
  int iVar4;
  int iVar5;
  char **ppcVar6;
  char *local_998 [24];
  char acStack_938 [256];
  char acStack_838 [2076];
  
  ppcVar6 = local_998;
  ppcVar3 = local_998;
  memset(acStack_938,0,0xff);
  strncpy(acStack_938,param_1,0xfe);
  local_998[0] = strtok(acStack_938,"/\n");
  if (local_998[0] == (char *)0x0) {
    iVar4 = 1;
  }
  else {
    iVar4 = 1;
    while( true ) {
      pcVar1 = strtok((char *)0x0,"/\n");
      ppcVar3 = ppcVar3 + 1;
      *ppcVar3 = pcVar1;
      if (pcVar1 == (char *)0x0) break;
      iVar4 = iVar4 + 1;
      if (iVar4 == 0x18) {
        if ((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) {
          iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_838,2);
          if (0 < iVar4) {
            dlt_user_log_write_string(acStack_838,"pclCreateFile ==> no valid path to create: ");
            dlt_user_log_write_string(acStack_838,param_1);
            dlt_user_log_write_finish(acStack_838);
          }
        }
        return -1;
      }
    }
  }
  iVar4 = iVar4 + -1;
  memset(acStack_838,0,0xff);
  snprintf(acStack_838,0xff,"/%s",local_998[0]);
  if (iVar4 < 2) {
    iVar4 = 1;
  }
  else {
    iVar5 = 1;
    do {
      iVar5 = iVar5 + 1;
      sVar2 = strlen(acStack_838);
      memcpy(acStack_838 + sVar2,"/",2);
      ppcVar6 = ppcVar6 + 1;
      strncat(acStack_838,*ppcVar6,0xfe);
      mkdir(acStack_838,0x1e4);
    } while (iVar4 != iVar5);
  }
  sVar2 = strlen(acStack_838);
  memcpy(acStack_838 + sVar2,"/",2);
  strncat(acStack_838,local_998[iVar4],0xfe);
  iVar4 = open(acStack_838,0x242,0x1b4);
  return iVar4;
}



//==== pclRecoverFromBackup @ 35637014 size=164

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclRecoverFromBackup(undefined4 param_1,char *param_2)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_828 [2072];
  
  iVar1 = open(param_2,0x202);
  if ((iVar1 != -1) && (iVar2 = pclBackupDoFileCopy(param_1,iVar1), iVar2 == -1)) {
    if ((_DAT_6ac9b200 != (char *)0x0) &&
       (('\x01' < *_DAT_6ac9b200 &&
        (iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar2)))) {
      dlt_user_log_write_string
                (auStack_828,
                 "pclRecoverFromBackup => failed to copy backup file content to original file");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  return iVar1;
}



//==== pclCreateBackup @ 356370c4 size=800

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclCreateBackup(char *param_1,int param_2,char *param_3,char *param_4)

{
  int iVar1;
  size_t __n;
  size_t sVar2;
  int iVar3;
  __off_t __offset;
  int *piVar4;
  char *pcVar5;
  int iVar6;
  char acStack_838 [2076];
  
  iVar1 = access(param_1,0);
  if (iVar1 != 0) {
    memset(acStack_838,0,0xff);
    strncpy(acStack_838,param_1,0xfe);
    iVar1 = pclCreateFile(acStack_838);
    close(iVar1);
  }
  iVar1 = open(param_3,0x241,0x1b4);
  if (iVar1 == -1) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_838,2), 0 < iVar1)) {
      dlt_user_log_write_string(acStack_838,"pclCreateBackup => failed to create checksum file:");
      piVar4 = __errno_location();
      pcVar5 = strerror(*piVar4);
      dlt_user_log_write_string(acStack_838,pcVar5);
      dlt_user_log_write_finish(acStack_838);
    }
  }
  else {
    __n = strlen(param_4);
    sVar2 = write(iVar1,param_4,__n);
    if (sVar2 != __n) {
      if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
         (iVar3 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_838,2), 0 < iVar3)) {
        dlt_user_log_write_string(acStack_838,"pclCreateBackup => failed to write checksum to file")
        ;
        dlt_user_log_write_finish(acStack_838);
      }
    }
    close(iVar1);
  }
  iVar1 = open(param_1,0x241,0x1b4);
  if (iVar1 == -1) {
    if ((_DAT_6ac9b200 == (char *)0x0) || (*_DAT_6ac9b200 < '\x02')) {
      return -1;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_838,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(acStack_838,"pclCreateBackup => failed to open backup file");
      dlt_user_log_write_string(acStack_838,param_1);
      piVar4 = __errno_location();
      pcVar5 = strerror(*piVar4);
      dlt_user_log_write_string(acStack_838,pcVar5);
      dlt_user_log_write_finish(acStack_838);
    }
    return -1;
  }
  __offset = lseek(param_2,0,1);
  lseek(param_2,0,0);
  iVar3 = pclBackupDoFileCopy(param_2,iVar1);
  if (iVar3 == -1) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar6 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_838,2), 0 < iVar6)) {
      dlt_user_log_write_string(acStack_838,"pclCreateBackup => error copying file");
      dlt_user_log_write_finish(acStack_838);
    }
  }
  iVar1 = close(iVar1);
  if (iVar1 == -1) {
    if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
       (iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,acStack_838,2), 0 < iVar1)) {
      dlt_user_log_write_string(acStack_838,"pclCreateBackup => error closing fd");
      dlt_user_log_write_finish(acStack_838);
    }
  }
  lseek(param_2,__offset,0);
  return iVar3;
}



//==== pclCalcCrc32Csum @ 35637400 size=220

ssize_t pclCalcCrc32Csum(int param_1,char *param_2)

{
  void *__buf;
  __off_t __offset;
  undefined4 uVar1;
  ssize_t sVar2;
  stat sStack_78;
  
  if (param_2 != (char *)0x0) {
    __fxstat(3,param_1,&sStack_78);
    __buf = malloc(sStack_78.st_size);
    if (__buf != (void *)0x0) {
      __offset = lseek(param_1,0,1);
      if (__offset != 0) {
        lseek(param_1,0,0);
      }
      while (sVar2 = read(param_1,__buf,sStack_78.st_size), 0 < sVar2) {
        uVar1 = pclCrc32(0,__buf,sStack_78.st_size);
        snprintf(param_2,0x3f,"%x",uVar1);
      }
      lseek(param_1,__offset,0);
      free(__buf);
      return sVar2;
    }
  }
  return 1;
}



//==== pclVerifyConsistency @ 356374e0 size=1020

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclVerifyConsistency(char *param_1,char *param_2,char *param_3,int param_4)

{
  int iVar1;
  int iVar2;
  ssize_t sVar3;
  int iVar4;
  int iVar5;
  char acStack_900 [64];
  char acStack_8c0 [64];
  char acStack_880 [64];
  undefined1 auStack_840 [2076];
  
  memset(acStack_900,0,0x40);
  memset(acStack_8c0,0,0x40);
  memset(acStack_880,0,0x40);
  iVar1 = access(param_2,0);
  iVar2 = access(param_3,0);
  if (iVar2 == 0 && iVar1 == 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_840,"pclVerifyConsistency => there is a backup file AND a checksum");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar1 = open(param_2,0);
    if (iVar1 != -1) {
      pclCalcCrc32Csum(iVar1,acStack_8c0);
      iVar2 = open(param_3,0);
      if (iVar2 != -1) {
        sVar3 = read(iVar2,acStack_880,0x40);
        if (sVar3 < 1) {
          iVar4 = 0;
LAB_35637874:
          close(iVar2);
          close(iVar1);
          return iVar4;
        }
        iVar4 = strcmp(acStack_880,acStack_8c0);
        if (iVar4 == 0) {
          iVar4 = pclRecoverFromBackup(iVar1,param_1);
          close(iVar2);
          close(iVar1);
          if (iVar4 != -1) {
            return iVar4;
          }
          goto LAB_35637770;
        }
        iVar4 = open(param_1,param_4);
        if (iVar4 == -1) {
          close(-1);
        }
        else {
          pclCalcCrc32Csum(iVar4,acStack_900);
          iVar5 = strcmp(acStack_880,acStack_900);
          if (iVar5 == 0) goto LAB_35637874;
          close(iVar4);
        }
      }
      close(iVar2);
    }
    close(iVar1);
    goto LAB_35637770;
  }
  if (iVar2 == 0) {
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_840,"pclVerifyConsistency => there is ONLY a checksum file");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar1 = open(param_3,0);
    if (iVar1 != -1) {
      sVar3 = read(iVar1,acStack_880,0x40);
      if (((sVar3 < 1) && (_DAT_6ac9b200 != (char *)0x0)) && ('\x01' < *_DAT_6ac9b200)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_840,"pclVerifyConsistency => read checksum: invalid readSize");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      close(iVar1);
      iVar1 = open(param_1,param_4);
      if (iVar1 != -1) {
        pclCalcCrc32Csum(iVar1,acStack_900);
        iVar2 = strcmp(acStack_880,acStack_900);
        if (iVar2 == 0) {
          return iVar1;
        }
LAB_356376a0:
        close(iVar1);
        goto LAB_35637770;
      }
    }
  }
  else {
    if (iVar1 != 0) {
      return 0;
    }
    if ((_DAT_6ac9b200 != (char *)0x0) && ('\x03' < *_DAT_6ac9b200)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"pclVerifyConsistency => there is ONLY a backup file")
        ;
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar1 = open(param_2,0);
    if (iVar1 != -1) {
      pclCalcCrc32Csum(iVar1,acStack_8c0);
      close(iVar1);
      iVar1 = open(param_1,param_4);
      if (iVar1 != -1) {
        pclCalcCrc32Csum(iVar1,acStack_900);
        iVar2 = strcmp(acStack_8c0,acStack_900);
        if (iVar2 == 0) {
          return iVar1;
        }
        goto LAB_356376a0;
      }
    }
  }
  close(-1);
LAB_35637770:
  remove(param_1);
  remove(param_2);
  remove(param_3);
  return -1;
}



//==== pclBackupNeeded @ 356378f4 size=48

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pclBackupNeeded(char *param_1)

{
  undefined4 *__ptr;
  uint uVar1;
  size_t sVar2;
  undefined4 uVar3;
  int iVar4;
  undefined1 auStack_828 [2076];
  
  sVar2 = strlen(param_1);
  uVar3 = pclCrc32(0,param_1,sVar2);
  __ptr = malloc(8);
  iVar4 = DAT_3564d314;
  if (__ptr != (undefined4 *)0x0) {
    if (DAT_3564d314 != 0) {
      *__ptr = uVar3;
      uVar1 = jsw_rbfind(iVar4,__ptr);
      iVar4 = 1 - uVar1;
      if (1 < uVar1) {
        iVar4 = 0;
      }
      free(__ptr);
      return iVar4;
    }
    free(__ptr);
  }
  if (((_DAT_6ac9b200 != (char *)0x0) && ('\x01' < *_DAT_6ac9b200)) &&
     (iVar4 = dlt_user_log_write_start((undefined *)0x6ac9b1f8,auStack_828,2), 0 < iVar4)) {
    dlt_user_log_write_string(auStack_828,"need_backup_key ==> item or gRb_tree_bl is NULL");
    dlt_user_log_write_finish(auStack_828);
  }
  return -1;
}



//==== pclGetPosixPermission @ 35637918 size=32

undefined4 pclGetPosixPermission(uint param_1)

{
  if (param_1 < 3) {
    return *(undefined4 *)(&DAT_3563e680 + param_1 * 4);
  }
  return 0;
}



//==== pclCrc32 @ 3563793c size=76

uint pclCrc32(uint param_1,byte *param_2,int param_3)

{
  byte *pbVar1;
  byte *pbVar2;
  uint uVar3;
  
  param_1 = ~param_1;
  if (param_2 == (byte *)0x0) {
    return 0;
  }
  pbVar2 = param_2;
  while (pbVar2 != param_2 + param_3) {
    pbVar1 = pbVar2 + 1;
    uVar3 = (*pbVar2 ^ param_1) & 0xff;
    pbVar2 = pbVar1;
    if (uVar3 != 0xff) {
      param_1 = *(uint *)(&DAT_3563ea28 + uVar3 * 4) ^ param_1 >> 8;
    }
  }
  return ~param_1;
}



//==== FUN_3563798c @ 3563798c size=132

undefined4 * FUN_3563798c(undefined4 *param_1,uint param_2)

{
  undefined4 *puVar1;
  uint uVar2;
  undefined4 *puVar3;
  
  uVar2 = 1 - param_2;
  if (1 < param_2) {
    uVar2 = 0;
  }
  puVar1 = (undefined4 *)param_1[uVar2 + 2];
  if (puVar1 == (undefined4 *)0x0) {
    puVar3 = (undefined4 *)0x0;
  }
  else {
    puVar3 = (undefined4 *)puVar1[(uVar2 ^ 1) + 2];
    puVar1[(uVar2 ^ 1) + 2] = puVar3[uVar2 + 2];
    puVar3[uVar2 + 2] = puVar1;
    *puVar1 = 1;
    *puVar3 = 0;
  }
  param_1[uVar2 + 2] = puVar3;
  param_1[uVar2 + 2] = puVar3[param_2 + 2];
  puVar3[param_2 + 2] = param_1;
  *param_1 = 1;
  *puVar3 = 0;
  return puVar3;
}



//==== FUN_35637ae0 @ 35637ae0 size=68

undefined4 * FUN_35637ae0(undefined4 *param_1,undefined4 param_2)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  code *pcVar3;
  
  puVar1 = malloc(0x10);
  if (puVar1 != (undefined4 *)0x0) {
    pcVar3 = (code *)*param_1;
    *puVar1 = 1;
    uVar2 = (*pcVar3)(param_2);
    puVar1[3] = 0;
    puVar1[1] = uVar2;
    puVar1[2] = 0;
  }
  return puVar1;
}



//==== jsw_rbnew @ 35637b24 size=60

void jsw_rbnew(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 *puVar1;
  
  puVar1 = malloc(0x14);
  if (puVar1 == (undefined4 *)0x0) {
    return;
  }
  puVar1[1] = param_1;
  puVar1[2] = param_2;
  puVar1[3] = param_3;
  *puVar1 = 0;
  puVar1[4] = 0;
  return;
}



//==== jsw_rbdelete @ 35637b60 size=96

void jsw_rbdelete(int *param_1)

{
  void *pvVar1;
  void *__ptr;
  
  __ptr = (void *)*param_1;
  if ((void *)*param_1 == (void *)0x0) {
LAB_35637bb4:
    free(param_1);
    return;
  }
  do {
    pvVar1 = *(void **)((int)__ptr + 8);
    if (pvVar1 == (void *)0x0) {
      pvVar1 = *(void **)((int)__ptr + 0xc);
      (*(code *)param_1[3])(*(undefined4 *)((int)__ptr + 4));
      free(__ptr);
      if (pvVar1 == (void *)0x0) goto LAB_35637bb4;
    }
    else {
      *(undefined4 *)((int)__ptr + 8) = *(undefined4 *)((int)pvVar1 + 0xc);
      *(void **)((int)pvVar1 + 0xc) = __ptr;
    }
    __ptr = pvVar1;
  } while( true );
}



//==== jsw_rbfind @ 35637bc0 size=88

undefined4 jsw_rbfind(int *param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  
  iVar2 = *param_1;
  while( true ) {
    if (iVar2 == 0) {
      return 0;
    }
    iVar1 = (*(code *)param_1[1])(*(undefined4 *)(iVar2 + 4),param_2);
    if (iVar1 == 0) break;
    iVar2 = *(int *)(iVar2 + (2 - (iVar1 >> 0x1f)) * 4);
  }
  return *(undefined4 *)(iVar2 + 4);
}



//==== jsw_rbinsert @ 35637c18 size=500

undefined4 jsw_rbinsert(undefined4 *param_1,undefined4 param_2)

{
  int iVar1;
  int *piVar2;
  undefined4 *puVar3;
  int *piVar4;
  int *piVar5;
  int *piVar6;
  int *piVar7;
  uint uVar8;
  int *piVar9;
  uint uVar10;
  int *piVar11;
  int local_38 [3];
  int *local_2c;
  
  if (param_1 == (undefined4 *)0x0) {
    return 0;
  }
  piVar5 = (int *)*param_1;
  if (piVar5 == (int *)0x0) {
    local_2c = (int *)FUN_35637ae0(param_1 + 2);
    *param_1 = local_2c;
    if (local_2c == (int *)0x0) {
      return 0;
    }
  }
  else {
    piVar7 = local_38;
    local_2c = piVar5;
    local_38[0] = 0;
    local_38[1] = 0;
    local_38[2] = 0;
    piVar2 = (int *)0x0;
    uVar8 = 0;
    piVar9 = (int *)0x0;
    uVar10 = 0;
    while( true ) {
      piVar6 = piVar2;
      if (piVar5 == (int *)0x0) {
        piVar2 = (int *)FUN_35637ae0(param_1 + 2,param_2);
        piVar6[uVar10 + 2] = (int)piVar2;
        if (piVar2 == (int *)0x0) {
          return 0;
        }
      }
      else {
        piVar4 = (int *)piVar5[2];
        piVar2 = piVar5;
        if ((((piVar4 != (int *)0x0) && (*piVar4 == 1)) &&
            (piVar11 = (int *)piVar5[3], piVar11 != (int *)0x0)) && (*piVar11 == 1)) {
          *piVar5 = 1;
          *piVar4 = 0;
          *piVar11 = 0;
        }
      }
      if (((*piVar2 == 1) && (piVar6 != (int *)0x0)) && (*piVar6 == 1)) {
        piVar5 = (int *)piVar7[3];
        if ((int *)piVar6[uVar8 + 2] == piVar2) {
          if (piVar9 == (int *)0x0) {
            puVar3 = (undefined4 *)0x0;
          }
          else {
            puVar3 = (undefined4 *)piVar9[uVar8 + 2];
            piVar9[uVar8 + 2] = puVar3[(uVar8 ^ 1) + 2];
            puVar3[(uVar8 ^ 1) + 2] = piVar9;
            *piVar9 = 1;
            *puVar3 = 0;
          }
          piVar7[(piVar5 == piVar9) + 2] = (int)puVar3;
        }
        else {
          iVar1 = FUN_3563798c(piVar9,uVar8 ^ 1);
          piVar7[(piVar5 == piVar9) + 2] = iVar1;
        }
      }
      iVar1 = (*(code *)param_1[1])(piVar2[1],param_2);
      if (iVar1 == 0) break;
      if (piVar9 != (int *)0x0) {
        piVar7 = piVar9;
      }
      iVar1 = (*(code *)param_1[1])(piVar2[1],param_2);
      piVar5 = (int *)piVar2[-(iVar1 >> 0x1f) + 2];
      uVar8 = uVar10;
      piVar9 = piVar6;
      uVar10 = -(iVar1 >> 0x1f);
    }
    *param_1 = local_2c;
  }
  iVar1 = param_1[4];
  *local_2c = 0;
  param_1[4] = iVar1 + 1;
  return 1;
}



//==== jsw_rberase @ 35637e0c size=712

undefined4 jsw_rberase(undefined4 *param_1,undefined4 param_2)

{
  uint uVar1;
  int iVar2;
  int iVar3;
  int *piVar4;
  int *piVar5;
  undefined4 *puVar6;
  int *__ptr;
  int *piVar7;
  int *piVar8;
  undefined4 *puVar9;
  undefined4 *puVar10;
  uint uVar11;
  uint uVar12;
  uint local_44;
  int *local_3c;
  int local_38;
  undefined4 local_34;
  undefined4 local_30;
  int *local_2c;
  
  local_2c = (int *)*param_1;
  if (local_2c == (int *)0x0) {
    return 1;
  }
  piVar7 = (int *)0x0;
  local_38 = 0;
  local_34 = 0;
  local_3c = (int *)0x0;
  local_30 = 0;
  piVar4 = local_2c;
  piVar8 = &local_38;
  uVar11 = 1;
  do {
    __ptr = piVar4;
    iVar2 = (*(code *)param_1[1])(__ptr[1],param_2);
    iVar2 = iVar2 >> 0x1f;
    uVar1 = -iVar2;
    iVar3 = (*(code *)param_1[1])(__ptr[1],param_2);
    if (iVar3 == 0) {
      piVar7 = __ptr;
    }
    if (*__ptr == 1) {
      piVar4 = (int *)__ptr[uVar1 + 2];
    }
    else {
      piVar4 = (int *)__ptr[2 - iVar2];
      if ((piVar4 == (int *)0x0) || (*piVar4 != 1)) {
        piVar5 = (int *)__ptr[(uVar1 ^ 1) + 2];
        if ((piVar5 == (int *)0x0) || (*piVar5 != 1)) {
          uVar12 = uVar11 ^ 1;
          puVar6 = (undefined4 *)piVar8[uVar12 + 2];
          if (puVar6 != (undefined4 *)0x0) {
            if (((int *)puVar6[uVar12 + 2] == (int *)0x0) || (*(int *)puVar6[uVar12 + 2] != 1)) {
              if (((int *)puVar6[uVar11 + 2] != (int *)0x0) && (*(int *)puVar6[uVar11 + 2] == 1)) {
                local_44 = (uint)(piVar8 == (int *)local_3c[3]);
                goto LAB_356380ac;
              }
              *piVar8 = 0;
              *puVar6 = 1;
              *__ptr = 1;
            }
            else {
              piVar4 = (int *)puVar6[uVar11 + 2];
              local_44 = (uint)(piVar8 == (int *)local_3c[3]);
              if ((piVar4 == (int *)0x0) || (*piVar4 != 1)) {
                piVar8[uVar12 + 2] = (int)piVar4;
                puVar6[uVar11 + 2] = piVar8;
                *piVar8 = 1;
                *puVar6 = 0;
                local_3c[local_44 + 2] = (int)puVar6;
                piVar4 = (int *)__ptr[2 - iVar2];
              }
              else {
LAB_356380ac:
                puVar6 = (undefined4 *)FUN_3563798c(piVar8,uVar11);
                local_3c[local_44 + 2] = (int)puVar6;
                piVar4 = (int *)__ptr[2 - iVar2];
              }
              puVar10 = (undefined4 *)puVar6[2];
              puVar9 = (undefined4 *)puVar6[3];
              *puVar6 = 1;
              *__ptr = 1;
              *puVar10 = 0;
              *puVar9 = 0;
            }
          }
        }
        else {
          __ptr[(uVar1 ^ 1) + 2] = piVar5[2 - iVar2];
          piVar5[2 - iVar2] = (int)__ptr;
          *__ptr = 1;
          *piVar5 = 0;
          piVar8[uVar11 + 2] = (int)piVar5;
          piVar4 = (int *)__ptr[2 - iVar2];
          piVar8 = piVar5;
        }
      }
    }
    local_3c = piVar8;
    if (piVar4 == (int *)0x0) {
      if (piVar7 != (int *)0x0) {
        (*(code *)param_1[3])(piVar7[1]);
        piVar4 = (int *)local_3c[3];
        if (__ptr[2] == 0) {
          iVar2 = 3;
        }
        else {
          iVar2 = 2;
        }
        iVar2 = __ptr[iVar2];
        piVar7[1] = __ptr[1];
        if (__ptr == piVar4) {
          iVar3 = 0xc;
        }
        else {
          iVar3 = 8;
        }
        *(int *)(iVar3 + (int)local_3c) = iVar2;
        free(__ptr);
      }
      iVar2 = param_1[4];
      *param_1 = local_2c;
      if (local_2c != (int *)0x0) {
        *local_2c = 0;
      }
      param_1[4] = iVar2 + -1;
      return 1;
    }
    piVar8 = __ptr;
    uVar11 = uVar1;
  } while( true );
}



//==== jsw_rbsize @ 356380d4 size=8

undefined4 jsw_rbsize(int param_1)

{
  return *(undefined4 *)(param_1 + 0x10);
}



//==== jsw_rbtnew @ 356380dc size=8

void jsw_rbtnew(void)

{
  malloc(0x40c);
  return;
}



//==== jsw_rbtdelete @ 356380e4 size=4

void jsw_rbtdelete(void *param_1)

{
  free(param_1);
  return;
}



//==== jsw_rbtfirst @ 356380e8 size=116

undefined4 jsw_rbtfirst(undefined4 *param_1,int *param_2)

{
  undefined4 uVar1;
  int *piVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  
  iVar5 = *param_2;
  *param_1 = param_2;
  param_1[0x102] = 0;
  param_1[1] = iVar5;
  if (iVar5 == 0) {
    uVar1 = 0;
  }
  else {
    if (*(int *)(iVar5 + 8) != 0) {
      piVar2 = param_1 + 1;
      iVar3 = *(int *)(iVar5 + 8);
      iVar4 = 1;
      iVar6 = iVar5;
      while( true ) {
        iVar5 = iVar3;
        iVar3 = *(int *)(iVar5 + 8);
        piVar2 = piVar2 + 1;
        *piVar2 = iVar6;
        if (iVar3 == 0) break;
        iVar4 = iVar4 + 1;
        iVar6 = iVar5;
      }
      param_1[0x102] = iVar4;
      param_1[1] = iVar5;
    }
    uVar1 = *(undefined4 *)(iVar5 + 4);
  }
  return uVar1;
}



//==== jsw_rbtlast @ 3563815c size=116

undefined4 jsw_rbtlast(undefined4 *param_1,int *param_2)

{
  undefined4 uVar1;
  int *piVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  
  iVar5 = *param_2;
  *param_1 = param_2;
  param_1[0x102] = 0;
  param_1[1] = iVar5;
  if (iVar5 == 0) {
    uVar1 = 0;
  }
  else {
    if (*(int *)(iVar5 + 0xc) != 0) {
      piVar2 = param_1 + 1;
      iVar3 = *(int *)(iVar5 + 0xc);
      iVar4 = 1;
      iVar6 = iVar5;
      while( true ) {
        iVar5 = iVar3;
        iVar3 = *(int *)(iVar5 + 0xc);
        piVar2 = piVar2 + 1;
        *piVar2 = iVar6;
        if (iVar3 == 0) break;
        iVar4 = iVar4 + 1;
        iVar6 = iVar5;
      }
      param_1[0x102] = iVar4;
      param_1[1] = iVar5;
    }
    uVar1 = *(undefined4 *)(iVar5 + 4);
  }
  return uVar1;
}



//==== jsw_rbtnext @ 356381d0 size=8

/* WARNING: Removing unreachable block (ram,0x35637a34) */

undefined4 jsw_rbtnext(int param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int *piVar6;
  bool bVar7;
  
  iVar1 = *(int *)(param_1 + 4);
  iVar3 = *(int *)(iVar1 + 0xc);
  if (iVar3 == 0) {
    iVar2 = *(int *)(param_1 + 0x408);
    piVar6 = (int *)(param_1 + (iVar2 + 2) * 4);
    do {
      bVar7 = iVar2 == 0;
      iVar2 = iVar2 + -1;
      if (bVar7) {
        *(undefined4 *)(param_1 + 4) = 0;
        return 0;
      }
      *(int *)(param_1 + 0x408) = iVar2;
      piVar6 = piVar6 + -1;
      iVar3 = *piVar6;
      iVar4 = *(int *)(iVar3 + 0xc);
      *(int *)(param_1 + 4) = iVar3;
      bVar7 = iVar4 == iVar1;
      iVar1 = iVar3;
    } while (bVar7);
  }
  else {
    iVar2 = *(int *)(iVar3 + 8);
    iVar5 = *(int *)(param_1 + 0x408) + 2;
    iVar4 = *(int *)(param_1 + 0x408) + 1;
    *(int *)(param_1 + 0x408) = iVar4;
    *(int *)(param_1 + iVar5 * 4) = iVar1;
    *(int *)(param_1 + 4) = iVar3;
    if (iVar2 != 0) {
      piVar6 = (int *)(param_1 + iVar5 * 4);
      iVar1 = iVar3;
      while( true ) {
        iVar3 = iVar2;
        iVar2 = *(int *)(iVar3 + 8);
        iVar4 = iVar4 + 1;
        piVar6 = piVar6 + 1;
        *piVar6 = iVar1;
        if (iVar2 == 0) break;
        iVar1 = iVar3;
      }
      *(int *)(param_1 + 0x408) = iVar4;
      *(int *)(param_1 + 4) = iVar3;
    }
  }
  return *(undefined4 *)(iVar3 + 4);
}



//==== jsw_rbtprev @ 356381d8 size=216

/* WARNING: Removing unreachable block (ram,0x35637a30) */

undefined4 jsw_rbtprev(int param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int *piVar6;
  bool bVar7;
  
  iVar1 = *(int *)(param_1 + 4);
  iVar3 = *(int *)(iVar1 + 8);
  if (iVar3 == 0) {
    iVar2 = *(int *)(param_1 + 0x408);
    piVar6 = (int *)(param_1 + (iVar2 + 2) * 4);
    do {
      bVar7 = iVar2 == 0;
      iVar2 = iVar2 + -1;
      if (bVar7) {
        *(undefined4 *)(param_1 + 4) = 0;
        return 0;
      }
      *(int *)(param_1 + 0x408) = iVar2;
      piVar6 = piVar6 + -1;
      iVar3 = *piVar6;
      iVar4 = *(int *)(iVar3 + 8);
      *(int *)(param_1 + 4) = iVar3;
      bVar7 = iVar4 == iVar1;
      iVar1 = iVar3;
    } while (bVar7);
  }
  else {
    iVar2 = *(int *)(iVar3 + 0xc);
    iVar5 = *(int *)(param_1 + 0x408) + 2;
    iVar4 = *(int *)(param_1 + 0x408) + 1;
    *(int *)(param_1 + 0x408) = iVar4;
    *(int *)(param_1 + iVar5 * 4) = iVar1;
    *(int *)(param_1 + 4) = iVar3;
    if (iVar2 != 0) {
      piVar6 = (int *)(param_1 + iVar5 * 4);
      iVar1 = iVar3;
      while( true ) {
        iVar3 = iVar2;
        iVar2 = *(int *)(iVar3 + 0xc);
        iVar4 = iVar4 + 1;
        piVar6 = piVar6 + 1;
        *piVar6 = iVar1;
        if (iVar2 == 0) break;
        iVar1 = iVar3;
      }
      *(int *)(param_1 + 0x408) = iVar4;
      *(int *)(param_1 + 4) = iVar3;
    }
  }
  return *(undefined4 *)(iVar3 + 4);
}



//==== _fini @ 356381e0 size=8

void _fini(void)

{
  return;
}



