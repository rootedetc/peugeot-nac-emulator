// decompiled from: DiagSvcPlfCoding arch=ARM/little/32/v8
//==== _init @ 00012524 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_000133b0();
  return iVar1;
}



//==== main @ 00012980 size=2288

void main(void)

{
  int iVar1;
  ssize_t sVar2;
  undefined4 uVar3;
  __pid_t _Var4;
  size_t sVar5;
  size_t sVar6;
  int iVar7;
  int iVar8;
  char *pcVar9;
  undefined4 local_8b4;
  stat sStack_8b0;
  undefined1 auStack_858 [2072];
  char acStack_40 [12];
  char acStack_34 [16];
  int local_24;
  
  local_8b4 = 0;
  local_24 = __stack_chk_guard;
  iVar1 = chdir("/");
  if (iVar1 != -1) {
    iVar1 = __xstat(3,"/tmp/diag_svc_plf_coding.pid",&sStack_8b0);
    if (iVar1 == -1) {
LAB_00012aa8:
      dlt_check_library_version(&DAT_0001b588,&DAT_0001b58c);
      dlt_register_app(&DAT_0001b590,"Diagnostic Service Platform Coding Application");
      dlt_register_context
                (diagSvcPlfCodingDLTCtx,&DAT_0001b5c8,"Diagnostic Service Platform Coding Context");
      DAT_00023cb0 = open("/tmp/diag_svc_plf_coding.pid",0x42,0x1a0);
      if (DAT_00023cb0 == -1) {
        if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)
            ) && (iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,2), 0 < iVar1)
           ) {
          pcVar9 = "Failed to create PID file:";
LAB_00012c60:
          dlt_user_log_write_string(auStack_858,pcVar9);
          dlt_user_log_write_string(auStack_858,"/tmp/diag_svc_plf_coding.pid");
          dlt_user_log_write_finish(auStack_858);
        }
      }
      else {
        iVar1 = lockf(DAT_00023cb0,2,0);
        if (iVar1 == -1) {
          if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
              ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) &&
             (iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,2), 0 < iVar1)) {
            pcVar9 = "Failed to lock PID file:";
            goto LAB_00012c60;
          }
        }
        else {
          if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
             ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
            iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,4);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_858,"Locked PID file:");
              dlt_user_log_write_string(auStack_858,"/tmp/diag_svc_plf_coding.pid");
              dlt_user_log_write_finish(auStack_858);
            }
          }
          _Var4 = getpid();
          __snprintf_chk(acStack_34,10,1,10,&DAT_0001b358,_Var4);
          sVar5 = strlen(acStack_34);
          sVar5 = write(DAT_00023cb0,acStack_34,sVar5);
          sVar6 = strlen(acStack_34);
          if (sVar5 == sVar6) {
            iVar1 = sswDiagSvcInitialize
                              ("com.contiautomotive.diagnostic.service.plfcoding",FUN_00015f6c);
            if (iVar1 == 0) {
              if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                 ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,4);
                if (0 < iVar8) {
                  dlt_user_log_write_string(auStack_858,"DBus initialization successful.");
                  dlt_user_log_write_finish(auStack_858);
                }
              }
              g_main_loop_new(0,0);
              g_main_loop_run();
              if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                 ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,4);
                if (0 < iVar8) {
                  dlt_user_log_write_string(auStack_858,"DBus main loop finished.\n");
                  dlt_user_log_write_finish(auStack_858);
                }
              }
            }
            else if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                    ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
              iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,2);
              if (0 < iVar8) {
                dlt_user_log_write_string(auStack_858,"DBus initialization failed with error code ")
                ;
                dlt_user_log_write_int(auStack_858,iVar1);
                dlt_user_log_write_finish(auStack_858);
              }
            }
            if ((DAT_00023cd8 != 0) && (DAT_00023cdc != '\0')) {
              dbus_error_init(&sStack_8b0);
              iVar8 = dbus_bus_release_name
                                (DAT_00023cd8,
                                 "com.contiautomotive.diagnostic.service.plfcoding.notif",
                                 &sStack_8b0);
              iVar7 = dbus_error_is_set(&sStack_8b0);
              if (iVar7 == 0) {
                if (((iVar1 == 1 && iVar8 != 1) && (diagSvcPlfCodingDLTCtx._8_4_ != 0)) &&
                   ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                  iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,2);
                  if (0 < iVar1) {
                    dlt_user_log_write_string
                              (auStack_858,
                               "Failed to release DBus name used for coding notifications.Unknown error."
                              );
                    dlt_user_log_write_finish(auStack_858);
                  }
                }
              }
              else {
                if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                   ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                  iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,4);
                  if (0 < iVar1) {
                    dlt_user_log_write_string(auStack_858,"Failed to release DBus name \"");
                    dlt_user_log_write_string
                              (auStack_858,"com.contiautomotive.diagnostic.service.plfcoding.notif")
                    ;
                    dlt_user_log_write_string
                              (auStack_858,"\"used for coding notifications. Error : ");
                    dlt_user_log_write_string(auStack_858,sStack_8b0.st_dev._4_4_);
                    dlt_user_log_write_finish(auStack_858);
                  }
                }
                dbus_error_free(&sStack_8b0);
              }
            }
            if (DAT_00023cb0 != -1) {
              iVar1 = lockf(DAT_00023cb0,0,0);
              if (iVar1 == -1) {
                if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                   ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                  iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,2);
                  if (0 < iVar1) {
                    dlt_user_log_write_string(auStack_858,"Failed to unlock PID file:");
                    dlt_user_log_write_string(auStack_858,"/tmp/diag_svc_plf_coding.pid");
                    dlt_user_log_write_finish(auStack_858);
                  }
                }
              }
              else if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                      ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,4);
                if (0 < iVar1) {
                  dlt_user_log_write_string(auStack_858,"Unlocked PID file:");
                  dlt_user_log_write_string(auStack_858,"/tmp/diag_svc_plf_coding.pid");
                  dlt_user_log_write_finish(auStack_858);
                }
              }
            }
            iVar1 = close(DAT_00023cb0);
            if (((iVar1 == -1) && (diagSvcPlfCodingDLTCtx._8_4_ != 0)) &&
               ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
              iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,2);
              if (0 < iVar1) {
                dlt_user_log_write_string(auStack_858,"Failed to close PID file:");
                dlt_user_log_write_string(auStack_858,"/tmp/diag_svc_plf_coding.pid");
                dlt_user_log_write_finish(auStack_858);
              }
            }
            DAT_00023cb0 = -1;
            iVar1 = remove("/tmp/diag_svc_plf_coding.pid");
            if (((iVar1 == -1) && (diagSvcPlfCodingDLTCtx._8_4_ != 0)) &&
               ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
              iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,2);
              if (0 < iVar1) {
                dlt_user_log_write_string(auStack_858,"Failed to remove PID file:");
                dlt_user_log_write_string(auStack_858,"/tmp/diag_svc_plf_coding.pid");
                dlt_user_log_write_finish(auStack_858);
              }
            }
            if (DAT_00023cd4 != '\0') {
              iVar1 = pclDeinitLibrary();
              if (((iVar1 < 0) && (diagSvcPlfCodingDLTCtx._8_4_ != 0)) &&
                 ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,2);
                if (0 < iVar8) {
                  dlt_user_log_write_string
                            (auStack_858,"DeinitPersistency :pclDeinitLibrary error: ");
                  dlt_user_log_write_int(auStack_858,iVar1);
                  dlt_user_log_write_finish(auStack_858);
                }
              }
              g_free(DAT_00023cd0);
              DAT_00023cd4 = '\0';
            }
            dlt_unregister_context(diagSvcPlfCodingDLTCtx);
            dlt_unregister_app();
            uVar3 = 0;
            goto LAB_00012a8c;
          }
          if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
             ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
            iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,4);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_858,"Failed to write PID file:");
              dlt_user_log_write_string(auStack_858,"/tmp/diag_svc_plf_coding.pid");
              dlt_user_log_write_finish(auStack_858);
            }
          }
        }
      }
      if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
        iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_858,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_858,"Failed to lock the PID file.");
          dlt_user_log_write_finish(auStack_858);
        }
      }
    }
    else {
      iVar1 = open("/tmp/diag_svc_plf_coding.pid",0);
      if (iVar1 != -1) {
        memset(acStack_40,0,10);
        sVar2 = read(iVar1,acStack_40,9);
        if (sVar2 != 0) {
          sscanf(acStack_40,"%d",&local_8b4);
        }
        close(iVar1);
        __snprintf_chk(acStack_34,0xf,1,0x10,"%s/%d","/proc",local_8b4);
        iVar1 = __xstat(3,acStack_34,&sStack_8b0);
        if (iVar1 == -1) goto LAB_00012aa8;
      }
    }
  }
  uVar3 = 1;
LAB_00012a8c:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar3);
  }
  return;
}



//==== entry @ 00013358 size=72

void processEntry entry(undefined4 param_1,undefined4 param_2,undefined1 param_3)

{
  __libc_start_main(main,param_2,&param_3,__libc_csu_init,__libc_csu_fini,param_1);
                    /* WARNING: Subroutine does not return */
  abort();
}



//==== FUN_000133b0 @ 000133b0 size=40

/* WARNING: Removing unreachable block (ram,0x000133c4) */

void FUN_000133b0(void)

{
  __gmon_start__();
  return;
}



//==== FUN_000133d4 @ 000133d4 size=68

/* WARNING: Removing unreachable block (ram,0x00013400) */
/* WARNING: Removing unreachable block (ram,0x0001340c) */
/* WARNING: Removing unreachable block (ram,0x00013410) */

void FUN_000133d4(void)

{
  return;
}



//==== _FINI_0 @ 00013484 size=84

void _FINI_0(void)

{
  if (_edata == '\0') {
    __cxa_finalize(DAT_00023ca0);
    FUN_000133d4();
    _edata = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 000134ec size=136

/* WARNING: Removing unreachable block (ram,0x00013458) */
/* WARNING: Removing unreachable block (ram,0x00013464) */
/* WARNING: Removing unreachable block (ram,0x00013468) */

void _INIT_0(void)

{
  if (DAT_000238e4 != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



//==== FUN_00013534 @ 00013534 size=2004

void FUN_00013534(CFileParser *param_1)

{
  char cVar1;
  int *__s;
  int iVar2;
  int iVar3;
  size_t sVar4;
  void *pvVar5;
  byte bVar6;
  char *pcVar7;
  int iVar8;
  undefined1 auStack_984 [2072];
  char acStack_16c [64];
  char acStack_12c [256];
  int local_2c;
  
  pcVar7 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
  local_2c = __stack_chk_guard;
  if (diagSvcPlfCodingDLTCtx._8_4_ == 0) {
    __s = malloc(0x14);
    if (__s == (int *)0x0) goto LAB_00013654;
    memset(__s,0,0x14);
    iVar8 = *(int *)(param_1 + 0x34);
    if (iVar8 != 0) {
LAB_000136c4:
      while (pcVar7 = (char *)diagSvcPlfCodingDLTCtx._8_4_, *(int *)(iVar8 + 0x10) != 0) {
        iVar8 = *(int *)(iVar8 + 0x10);
      }
      *(int **)(iVar8 + 0x10) = __s;
      goto LAB_000136d8;
    }
  }
  else {
    if (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x05') {
      __s = malloc(0x14);
      if (__s == (int *)0x0) {
LAB_00013614:
        if ('\x01' < *pcVar7) {
          iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,2);
          if (0 < iVar8) {
            dlt_user_log_write_string
                      (auStack_984,
                       "ParseSectionCodingNotificationClient(): Error allocating memory for client info data."
                      );
            dlt_user_log_write_finish(auStack_984);
          }
        }
LAB_00013654:
        iVar8 = 0;
LAB_00013658:
        if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
          __stack_chk_fail(iVar8);
        }
        return;
      }
      memset(__s,0,0x14);
      iVar8 = *(int *)(param_1 + 0x34);
      if (iVar8 != 0) {
LAB_000136b0:
        if ('\x05' < *pcVar7) {
          iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,6);
          if (0 < iVar8) {
            dlt_user_log_write_string
                      (auStack_984,
                       "ParseSectionCodingNotificationClient(): Put to end of client list");
            dlt_user_log_write_finish(auStack_984);
          }
          iVar8 = *(int *)(param_1 + 0x34);
        }
        goto LAB_000136c4;
      }
    }
    else {
      iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,5);
      if (0 < iVar8) {
        dlt_user_log_write_string
                  (auStack_984,"ParseSectionCodingNotificationClient():Create new client entry.");
        dlt_user_log_write_finish(auStack_984);
      }
      pcVar7 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
      __s = malloc(0x14);
      if (__s == (int *)0x0) {
        if (pcVar7 == (char *)0x0) goto LAB_00013654;
        goto LAB_00013614;
      }
      *__s = 0;
      __s[1] = 0;
      __s[2] = 0;
      __s[3] = 0;
      __s[4] = 0;
      iVar8 = *(int *)(param_1 + 0x34);
      if (iVar8 != 0) {
        if (pcVar7 == (char *)0x0) goto LAB_000136c4;
        goto LAB_000136b0;
      }
    }
    if ((pcVar7 != (char *)0x0) && ('\x05' < *pcVar7)) {
      iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,6);
      if (0 < iVar8) {
        dlt_user_log_write_string
                  (auStack_984,"ParseSectionCodingNotificationClient(): Put to begin of client list"
                  );
        dlt_user_log_write_finish(auStack_984);
      }
      pcVar7 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
    }
  }
  *(int **)(param_1 + 0x34) = __s;
LAB_000136d8:
  bVar6 = 1;
  do {
    if ((pcVar7 != (char *)0x0) && ('\x05' < *pcVar7)) {
      iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,6);
      if (0 < iVar8) {
        dlt_user_log_write_string
                  (auStack_984,"ParseSectionCodingNotificationClient(): Parse(): line=");
        dlt_user_log_write_string(auStack_984,*(undefined4 *)(param_1 + 0x2c));
        dlt_user_log_write_finish(auStack_984);
      }
    }
    iVar8 = CFileParser::ParseScan((char *)param_1,"n = n",acStack_16c,0x40,acStack_12c,0x100);
    if (iVar8 == 0) {
      iVar8 = 1;
      if (bVar6 < 4) {
        iVar3 = 1;
      }
      else {
        iVar3 = 0;
      }
LAB_0001374c:
      if (diagSvcPlfCodingDLTCtx._8_4_ != 0) {
        cVar1 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
joined_r0x00013760:
        if ('\x05' < cVar1) {
          iVar2 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,6);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_984,"ParseSectionCodingNotificationClient(): NofParsedLines=");
            dlt_user_log_write_int(auStack_984,bVar6);
            dlt_user_log_write_finish(auStack_984);
          }
        }
      }
    }
    else {
      if ((*__s == 0) && (iVar8 = strncmp(acStack_16c,"BusName",7), iVar8 == 0)) {
        sVar4 = strlen(acStack_12c);
        pvVar5 = malloc(sVar4 + 1);
        *__s = (int)pvVar5;
        if (pvVar5 == (void *)0x0) {
          if (diagSvcPlfCodingDLTCtx._8_4_ == 0) {
            iVar8 = 0;
          }
          else {
            iVar8 = 0;
            if ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_) {
              iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,2);
              if (0 < iVar8) {
                dlt_user_log_write_string
                          (auStack_984,
                           "ParseSectionCodingNotificationClient(): Error allocating memory for client info data (busName)."
                          );
                dlt_user_log_write_finish(auStack_984);
              }
              iVar8 = 0;
            }
          }
        }
        else {
          memset(pvVar5,0,sVar4 + 1);
          iVar8 = 1;
          memcpy(pvVar5,acStack_12c,sVar4);
        }
      }
      else {
        iVar8 = 1;
      }
      pcVar7 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
      if ((__s[1] == 0) && (iVar3 = strncmp(acStack_16c,"ObjectName",10), iVar3 == 0)) {
        sVar4 = strlen(acStack_12c);
        pvVar5 = malloc(sVar4 + 1);
        __s[1] = (int)pvVar5;
        if (pvVar5 == (void *)0x0) {
          if (pcVar7 != (char *)0x0) {
            if (*pcVar7 < '\x02') {
              iVar8 = 0;
              goto LAB_000137e4;
            }
            iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,2);
            if (0 < iVar8) {
              dlt_user_log_write_string
                        (auStack_984,
                         "ParseSectionCodingNotificationClient(): Error allocating memory for client info data (objName)."
                        );
              dlt_user_log_write_finish(auStack_984);
            }
            pcVar7 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
          }
          iVar8 = 0;
        }
        else {
          memset(pvVar5,0,sVar4 + 1);
          memcpy(pvVar5,acStack_12c,sVar4);
        }
      }
LAB_000137e4:
      if ((__s[2] == 0) && (iVar3 = strncmp(acStack_16c,"InterfaceName",0xd), iVar3 == 0)) {
        sVar4 = strlen(acStack_12c);
        pvVar5 = malloc(sVar4 + 1);
        __s[2] = (int)pvVar5;
        if (pvVar5 == (void *)0x0) {
          if (pcVar7 != (char *)0x0) {
            if (*pcVar7 < '\x02') {
              iVar8 = 0;
              goto LAB_000137f0;
            }
            iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,2);
            if (0 < iVar8) {
              dlt_user_log_write_string
                        (auStack_984,
                         "ParseSectionCodingNotificationClient(): Error allocating memory for client info data (ifName)."
                        );
              dlt_user_log_write_finish(auStack_984);
            }
            pcVar7 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
          }
          iVar8 = 0;
        }
        else {
          memset(pvVar5,0,sVar4 + 1);
          memcpy(pvVar5,acStack_12c,sVar4);
        }
      }
LAB_000137f0:
      if ((__s[3] == 0) && (iVar3 = strncmp(acStack_16c,"MethodName",10), iVar3 == 0)) {
        sVar4 = strlen(acStack_12c);
        pvVar5 = malloc(sVar4 + 1);
        __s[3] = (int)pvVar5;
        if (pvVar5 != (void *)0x0) {
          memset(pvVar5,0,sVar4 + 1);
          memcpy(pvVar5,acStack_12c,sVar4);
          goto LAB_000137fc;
        }
        if (pcVar7 != (char *)0x0) {
          if ('\x01' < *pcVar7) {
            iVar8 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,2);
            if (0 < iVar8) {
              dlt_user_log_write_string
                        (auStack_984,
                         "ParseSectionCodingNotificationClient(): Error allocating memory for client info data (methodName)."
                        );
              dlt_user_log_write_finish(auStack_984);
            }
            iVar3 = 0;
            iVar8 = 0;
            pcVar7 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
            goto LAB_00013808;
          }
          iVar8 = 0;
          iVar3 = 0;
          goto LAB_0001381c;
        }
        iVar8 = 0;
        iVar3 = 0;
      }
      else {
LAB_000137fc:
        if (bVar6 < 4) {
          iVar3 = iVar8;
        }
        else {
          iVar3 = 0;
        }
LAB_00013808:
        if (pcVar7 != (char *)0x0) {
          if ('\x04' < *pcVar7) {
            iVar2 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_984,5);
            if (0 < iVar2) {
              dlt_user_log_write_string
                        (auStack_984,"ParseSectionCodingNotificationClient(): Parsed property : ");
              dlt_user_log_write_string(auStack_984,acStack_16c);
              dlt_user_log_write_string(auStack_984,"=");
              dlt_user_log_write_string(auStack_984,acStack_12c);
              dlt_user_log_write_finish(auStack_984);
            }
            goto LAB_0001374c;
          }
LAB_0001381c:
          cVar1 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
          goto joined_r0x00013760;
        }
      }
    }
    if (bVar6 != 4) {
      CFileParser::ParseNewLine(param_1);
    }
    bVar6 = bVar6 + 1;
    if (iVar3 == 0) goto LAB_00013658;
    pcVar7 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
  } while( true );
}



//==== FUN_00013d58 @ 00013d58 size=1504

void FUN_00013d58(char *param_1)

{
  int iVar1;
  undefined4 *__ptr;
  size_t __n;
  void *__s;
  char cVar2;
  size_t __size;
  char *pcVar3;
  undefined4 uVar4;
  int local_950;
  char *local_94c [2];
  undefined1 auStack_944 [2072];
  char acStack_12c [256];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  memset(acStack_12c,0,0x100);
  local_94c[1] = (char *)0x0;
  local_94c[0] = "LibName";
  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x04' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
    iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_944,5);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_944,"CodingNotifConfParser(): ParseSectionCodingLibraries()");
      dlt_user_log_write_finish(auStack_944);
    }
  }
  iVar1 = CFileParser::ParseScan(param_1," s = n ",local_94c,&local_950,acStack_12c,0x100);
  if (iVar1 == 0) {
    if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00013ff4;
    cVar2 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
    if ('\x02' < cVar2) {
      iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_944,3);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_944,"CodingNotifConfParser():ParseSectionCodingLibraries():Parse Error");
        dlt_user_log_write_finish(auStack_944);
      }
LAB_00013fdc:
      uVar4 = 0;
      pcVar3 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
      goto LAB_00013fe4;
    }
LAB_00013ee4:
    uVar4 = 0;
  }
  else {
    if (diagSvcPlfCodingDLTCtx._8_4_ == 0) {
      if (local_950 == 0) {
LAB_00014224:
        __ptr = malloc(8);
        if (__ptr != (undefined4 *)0x0) {
          pcVar3 = (char *)0x0;
          *__ptr = 0;
          __ptr[1] = 0;
          __n = strlen(acStack_12c);
          __size = __n + 1;
          __s = malloc(__size);
          *__ptr = __s;
          if (__s != (void *)0x0) {
LAB_0001408c:
            memset(__s,0,__size);
            memcpy(__s,acStack_12c,__n);
            iVar1 = *(int *)(param_1 + 0x30);
            if (*(int *)(param_1 + 0x30) != 0) {
              while (*(int *)(iVar1 + 4) != 0) {
                iVar1 = *(int *)(iVar1 + 4);
              }
              *(undefined4 **)(iVar1 + 4) = __ptr;
              if (pcVar3 == (char *)0x0) goto LAB_000142c4;
              if ('\x05' < *pcVar3) {
                iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_944,6);
                if (0 < iVar1) {
                  dlt_user_log_write_string
                            (auStack_944,
                             "CodingNotifConfParser():ParseSectionCodingLibraries() CodingInstallLib ="
                            );
                  dlt_user_log_write_string(auStack_944,*__ptr);
                  dlt_user_log_write_finish(auStack_944);
                }
                goto LAB_000142b8;
              }
              uVar4 = 1;
              cVar2 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
              goto LAB_00013ee8;
            }
            *(undefined4 **)(param_1 + 0x30) = __ptr;
            if (pcVar3 == (char *)0x0) {
LAB_000142c4:
              uVar4 = 1;
              goto LAB_00013ef4;
            }
            cVar2 = *pcVar3;
            if (cVar2 < '\x06') {
              uVar4 = 1;
              goto LAB_00013ee8;
            }
            iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_944,6);
            if (0 < iVar1) {
              dlt_user_log_write_string
                        (auStack_944,
                         "CodingNotifConfParser():ParseSectionCodingLibraries() CodingInstallLib =")
              ;
              dlt_user_log_write_string(auStack_944,**(undefined4 **)(param_1 + 0x30));
              dlt_user_log_write_finish(auStack_944);
            }
LAB_000142b8:
            uVar4 = 1;
            pcVar3 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
            goto LAB_00013fe4;
          }
          pcVar3 = (char *)0x0;
          goto LAB_00013eb8;
        }
      }
LAB_00013ff4:
      uVar4 = 0;
      goto LAB_00013ef4;
    }
    if (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x06') {
      if (local_950 != 0) {
LAB_00013f98:
        cVar2 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
        if (cVar2 < '\x03') goto LAB_00013ee4;
        iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_944,3);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_944,
                     "CodingNotifConfParser():ParseSectionCodingLibraries():Wrong value parsed");
          dlt_user_log_write_finish(auStack_944);
        }
        goto LAB_00013fdc;
      }
      if (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x06') goto LAB_00013e28;
LAB_00013ffc:
      iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_944,6);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_944,"CodingNotifConfParser():ParseSectionCodingLibraries() LibraryName ="
                  );
        dlt_user_log_write_string(auStack_944,acStack_12c);
        dlt_user_log_write_finish(auStack_944);
      }
      pcVar3 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
      __ptr = malloc(8);
      if (__ptr == (undefined4 *)0x0) {
        if (pcVar3 == (char *)0x0) goto LAB_00013ff4;
        goto LAB_000140f8;
      }
      *__ptr = 0;
      __ptr[1] = 0;
      __n = strlen(acStack_12c);
      __size = __n + 1;
      __s = malloc(__size);
      *__ptr = __s;
      if (__s != (void *)0x0) goto LAB_0001408c;
      if (pcVar3 == (char *)0x0) goto LAB_00013eb8;
    }
    else {
      iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_944,6);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_944,"CodingNotifConfParser():ParseSectionCodingLibraries():Parsed Line:")
        ;
        dlt_user_log_write_string(auStack_944,local_94c[local_950]);
        dlt_user_log_write_string(auStack_944,"=");
        dlt_user_log_write_string(auStack_944,acStack_12c);
        dlt_user_log_write_finish(auStack_944);
      }
      if (local_950 != 0) {
        if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00013ff4;
        goto LAB_00013f98;
      }
      if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00014224;
      if ('\x05' < *(char *)diagSvcPlfCodingDLTCtx._8_4_) goto LAB_00013ffc;
LAB_00013e28:
      pcVar3 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
      __ptr = malloc(8);
      if (__ptr == (undefined4 *)0x0) {
LAB_000140f8:
        cVar2 = *pcVar3;
        if (cVar2 < '\x03') goto LAB_00013ee4;
        iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_944,3);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_944,
                     "CodingNotifConfParser():ParseSectionCodingLibraries():Cannot allocate memory")
          ;
          dlt_user_log_write_finish(auStack_944);
        }
        goto LAB_00013fdc;
      }
      *__ptr = 0;
      __ptr[1] = 0;
      __n = strlen(acStack_12c);
      __size = __n + 1;
      __s = malloc(__size);
      *__ptr = __s;
      if (__s != (void *)0x0) goto LAB_0001408c;
    }
    if ('\x02' < *pcVar3) {
      iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_944,3);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_944,
                   "CodingNotifConfParser():ParseSectionCodingLibraries():Cannot allocate memory");
        dlt_user_log_write_finish(auStack_944);
      }
      pcVar3 = (char *)diagSvcPlfCodingDLTCtx._8_4_;
    }
LAB_00013eb8:
    uVar4 = 0;
    free(__ptr);
LAB_00013fe4:
    if (pcVar3 == (char *)0x0) goto LAB_00013ef4;
    cVar2 = *pcVar3;
  }
LAB_00013ee8:
  if ('\x05' < cVar2) {
    iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_944,6);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_944,"CodingNotifConfParser():ParseSectionCodingLibraries() returns");
      dlt_user_log_write_int(auStack_944,uVar4);
      dlt_user_log_write_finish(auStack_944);
    }
  }
LAB_00013ef4:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar4);
  }
  return;
}



//==== FUN_000147d4 @ 000147d4 size=1028

void FUN_000147d4(int param_1)

{
  undefined4 *puVar1;
  char *pcVar2;
  size_t sVar3;
  void *pvVar4;
  int iVar5;
  undefined4 *puVar6;
  undefined4 *puVar7;
  undefined4 *puVar8;
  bool bVar9;
  undefined1 auStack_844 [2072];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  pthread_mutex_lock((pthread_mutex_t *)(param_1 + 0x38));
  puVar6 = *(undefined4 **)(param_1 + 0x34);
  if (puVar6 == (undefined4 *)0x0) {
    puVar8 = (undefined4 *)0x0;
  }
  else {
    puVar8 = (undefined4 *)0x0;
    puVar7 = (undefined4 *)0x0;
    while (puVar1 = malloc(0x14), puVar1 != (undefined4 *)0x0) {
      *puVar1 = 0;
      puVar1[1] = 0;
      bVar9 = puVar8 == (undefined4 *)0x0;
      puVar1[2] = 0;
      puVar1[3] = 0;
      if (bVar9) {
        puVar8 = puVar1;
      }
      puVar1[4] = 0;
      pcVar2 = (char *)*puVar6;
      if (!bVar9) {
        puVar7[4] = puVar1;
      }
      if (pcVar2 != (char *)0x0) {
        sVar3 = strlen(pcVar2);
        pvVar4 = malloc(sVar3 + 1);
        *puVar1 = pvVar4;
        if (pvVar4 == (void *)0x0) {
          if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
              ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) &&
             (iVar5 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,2), 0 < iVar5)) {
            dlt_user_log_write_string
                      (auStack_844,"Error allocating memory for client info data (busName).");
            dlt_user_log_write_finish(auStack_844);
          }
        }
        else {
          sVar3 = strlen((char *)*puVar6);
          memset(pvVar4,0,sVar3 + 1);
          pcVar2 = (char *)*puVar6;
          sVar3 = strlen(pcVar2);
          memcpy(pvVar4,pcVar2,sVar3);
        }
      }
      if ((char *)puVar6[1] != (char *)0x0) {
        sVar3 = strlen((char *)puVar6[1]);
        pvVar4 = malloc(sVar3 + 1);
        puVar1[1] = pvVar4;
        if (pvVar4 == (void *)0x0) {
          if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
              ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) &&
             (iVar5 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,2), 0 < iVar5)) {
            dlt_user_log_write_string
                      (auStack_844,"Error allocating memory for client info data (objName).");
            dlt_user_log_write_finish(auStack_844);
          }
        }
        else {
          sVar3 = strlen((char *)puVar6[1]);
          memset(pvVar4,0,sVar3 + 1);
          pcVar2 = (char *)puVar6[1];
          sVar3 = strlen(pcVar2);
          memcpy(pvVar4,pcVar2,sVar3);
        }
      }
      if ((char *)puVar6[2] != (char *)0x0) {
        sVar3 = strlen((char *)puVar6[2]);
        pvVar4 = malloc(sVar3 + 1);
        puVar1[2] = pvVar4;
        if (pvVar4 == (void *)0x0) {
          if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
              ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) &&
             (iVar5 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,2), 0 < iVar5)) {
            dlt_user_log_write_string
                      (auStack_844,"Error allocating memory for client info data (ifName).");
            dlt_user_log_write_finish(auStack_844);
          }
        }
        else {
          sVar3 = strlen((char *)puVar6[2]);
          memset(pvVar4,0,sVar3 + 1);
          pcVar2 = (char *)puVar6[2];
          sVar3 = strlen(pcVar2);
          memcpy(pvVar4,pcVar2,sVar3);
        }
      }
      if ((char *)puVar6[3] == (char *)0x0) {
LAB_000149a0:
        puVar6 = (undefined4 *)puVar6[4];
      }
      else {
        sVar3 = strlen((char *)puVar6[3]);
        pvVar4 = malloc(sVar3 + 1);
        puVar1[3] = pvVar4;
        if (pvVar4 != (void *)0x0) {
          sVar3 = strlen((char *)puVar6[3]);
          memset(pvVar4,0,sVar3 + 1);
          pcVar2 = (char *)puVar6[3];
          sVar3 = strlen(pcVar2);
          memcpy(pvVar4,pcVar2,sVar3);
          goto LAB_000149a0;
        }
        if (((diagSvcPlfCodingDLTCtx._8_4_ == 0) || (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x02')
            ) || (iVar5 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,2), iVar5 < 1)
           ) goto LAB_000149a0;
        dlt_user_log_write_string
                  (auStack_844,"Error allocating memory for client info data (methodName).");
        dlt_user_log_write_finish(auStack_844);
        puVar6 = (undefined4 *)puVar6[4];
      }
      if (puVar6 == (undefined4 *)0x0) goto LAB_00014b00;
      puVar7 = puVar1;
    }
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar5 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,2);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_844,"Error allocating memory for client info data.");
        dlt_user_log_write_finish(auStack_844);
      }
    }
  }
LAB_00014b00:
  pthread_mutex_unlock((pthread_mutex_t *)(param_1 + 0x38));
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(puVar8);
  }
  return;
}



//==== FUN_00014bf8 @ 00014bf8 size=252

void FUN_00014bf8(undefined4 param_1,undefined4 *param_2)

{
  int iVar1;
  undefined4 *__ptr;
  undefined1 auStack_82c [2072];
  int local_14;
  
  local_14 = __stack_chk_guard;
  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
    iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_82c,4);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_82c,"CodingNotifConfParser::ReleaseCodingNotifClientsInfo()");
      dlt_user_log_write_finish(auStack_82c);
    }
  }
  if (param_2 != (undefined4 *)0x0) {
    while (__ptr = (undefined4 *)*param_2, __ptr != (undefined4 *)0x0) {
      if ((void *)*__ptr != (void *)0x0) {
        free((void *)*__ptr);
      }
      if ((void *)__ptr[1] != (void *)0x0) {
        free((void *)__ptr[1]);
      }
      if ((void *)__ptr[2] != (void *)0x0) {
        free((void *)__ptr[2]);
      }
      if ((void *)__ptr[3] != (void *)0x0) {
        free((void *)__ptr[3]);
      }
      *param_2 = __ptr[4];
      free(__ptr);
    }
  }
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_00014d04 @ 00014d04 size=268

void FUN_00014d04(int param_1)

{
  int iVar1;
  undefined4 *__ptr;
  undefined4 *__ptr_00;
  undefined1 auStack_834 [2072];
  int local_1c;
  
  local_1c = __stack_chk_guard;
  if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_834,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_834,"CodingNotifConfParser::ReleaseCodingLibraries()");
    dlt_user_log_write_finish(auStack_834);
  }
  __ptr = *(undefined4 **)(param_1 + 0x30);
  if (__ptr != (undefined4 *)0x0) {
    __ptr_00 = (undefined4 *)__ptr[1];
    if ((undefined4 *)__ptr[1] == (undefined4 *)0x0) {
      __ptr_00 = __ptr;
    }
    else {
      while( true ) {
        if ((void *)*__ptr != (void *)0x0) {
          free((void *)*__ptr);
        }
        free(__ptr);
        if ((undefined4 *)__ptr_00[1] == (undefined4 *)0x0) break;
        __ptr = __ptr_00;
        __ptr_00 = (undefined4 *)__ptr_00[1];
      }
    }
    if ((void *)*__ptr_00 != (void *)0x0) {
      free((void *)*__ptr_00);
    }
    free(__ptr_00);
    *(undefined4 *)(param_1 + 0x30) = 0;
  }
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~CodingNotifConfParser @ 00014e20 size=108

/* CodingNotifConfParser::~CodingNotifConfParser() */

void __thiscall CodingNotifConfParser::~CodingNotifConfParser(CodingNotifConfParser *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR__CodingNotifConfParser_000238f0;
  FUN_00014bf8(this,this + 0x34);
  FUN_00014d04(this);
  CFileParser::~CFileParser((CFileParser *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== FUN_00014efc @ 00014efc size=912

void FUN_00014efc(CFileParser *param_1)

{
  FILE *__stream;
  uint uVar1;
  int iVar2;
  size_t sVar3;
  uint uVar4;
  bool bVar5;
  uchar *__s;
  undefined1 auStack_844 [2072];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
    iVar2 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_844,"CodingNotifConfParser::LoadConfiguration()");
      dlt_user_log_write_finish(auStack_844);
    }
  }
  pthread_mutex_lock((pthread_mutex_t *)(param_1 + 0x38));
  FUN_00014bf8(param_1,param_1 + 0x34);
  FUN_00014d04(param_1);
  __stream = fopen("/etc/diag-svc-plf-coding.conf","rb");
  if (__stream == (FILE *)0x0) {
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar2 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,2);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_844,"Cannot open conf file with clients registered for coding :");
        dlt_user_log_write_string(auStack_844,"/etc/diag-svc-plf-coding.conf");
        dlt_user_log_write_finish(auStack_844);
      }
    }
    uVar4 = 1;
    uVar1 = 0;
    goto LAB_0001507c;
  }
  fseek(__stream,0,2);
  uVar1 = ftell(__stream);
  rewind(__stream);
  if (uVar1 < 0x8001) {
    __s = malloc(uVar1 + 1);
    if (__s == (uchar *)0x0) {
      if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
        iVar2 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_844,"Error allocating memory for coding notification conf file.");
          dlt_user_log_write_finish(auStack_844);
        }
      }
      goto LAB_00015014;
    }
    memset(__s,0,uVar1 + 1);
    sVar3 = fread(__s,1,uVar1,__stream);
    if ((int)uVar1 < 0 || uVar1 != sVar3) {
      if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
        iVar2 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_844,"Error reading coding notification conf file.");
          dlt_user_log_write_finish(auStack_844);
        }
      }
      uVar4 = 1;
      bVar5 = true;
    }
    else {
      uVar4 = 0;
      bVar5 = false;
    }
  }
  else {
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar2 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,2);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_844,"Coding notification conf file is too large. File size limit : ");
        dlt_user_log_write_int(auStack_844,0x8000);
        dlt_user_log_write_finish(auStack_844);
      }
    }
LAB_00015014:
    uVar4 = 1;
    __s = (uchar *)0x0;
    bVar5 = true;
  }
  fclose(__stream);
  if (bVar5) {
    uVar1 = 0;
  }
  else {
    uVar1 = CFileParser::ParseFile(param_1,__s,uVar1,1,0);
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x05' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar2 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_844,6);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_844,"ParseFile returns");
        dlt_user_log_write_int(auStack_844,uVar1);
        dlt_user_log_write_finish(auStack_844);
      }
    }
    uVar1 = uVar1 >> 0x1f;
  }
  if (__s != (uchar *)0x0) {
    free(__s);
  }
LAB_0001507c:
  pthread_mutex_unlock((pthread_mutex_t *)(param_1 + 0x38));
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail((uVar1 | uVar4) ^ 1);
  }
  return;
}



//==== FUN_00015794 @ 00015794 size=196

void FUN_00015794(void)

{
  int iVar1;
  undefined4 *puVar2;
  undefined1 auStack_82c [2072];
  int local_14;
  
  puVar2 = DAT_00023ccc;
  local_14 = __stack_chk_guard;
  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
    iVar1 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_82c,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_82c,"FreeListsOfResourceIds");
      dlt_user_log_write_finish(auStack_82c);
    }
  }
  for (; puVar2 != (undefined4 *)0x0; puVar2 = (undefined4 *)puVar2[1]) {
    g_free(*puVar2);
  }
  g_slist_free(DAT_00023ccc);
  DAT_00023ccc = (undefined4 *)0x0;
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0001586c @ 0001586c size=844

void FUN_0001586c(void)

{
  char *pcVar1;
  __pid_t _Var2;
  int iVar3;
  size_t sVar4;
  undefined4 uVar5;
  int iVar6;
  char *local_830;
  undefined1 auStack_82c [2072];
  int local_14;
  
  local_830 = (char *)0x0;
  local_14 = __stack_chk_guard;
  _Var2 = getpid();
  iVar3 = sd_pid_get_unit(_Var2,&local_830);
  if (iVar3 < 0) {
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar6 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_82c,2);
      if (0 < iVar6) {
        dlt_user_log_write_string(auStack_82c,"NSM: Failed to retrieve systemd unit name.");
        dlt_user_log_write_string(auStack_82c,"Error: Systemd returned invalid.");
        dlt_user_log_write_string(auStack_82c,"Sd return:");
        dlt_user_log_write_int(auStack_82c,iVar3);
        dlt_user_log_write_finish(auStack_82c);
      }
    }
    DAT_00023cd0 = 0;
LAB_00015958:
    DAT_00023cd0 = g_strdup("diag-svc-plf-coding-daemon");
    if ((diagSvcPlfCodingDLTCtx._8_4_ == 0) || (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x04'))
    goto LAB_00015a34;
    iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_82c,4);
    if (0 < iVar3) {
      dlt_user_log_write_string
                (auStack_82c,"InitPersistency: Could not read app. name, falling back to default: ")
      ;
      dlt_user_log_write_string(auStack_82c,DAT_00023cd0);
      dlt_user_log_write_finish(auStack_82c);
    }
  }
  else {
    iVar3 = g_str_has_suffix(local_830,".service");
    pcVar1 = local_830;
    if (iVar3 == 0) {
      if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
        iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_82c,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_82c,"NSM: Failed to retrieve systemd unit name.");
          dlt_user_log_write_string(auStack_82c,"Error: Did not receive a valid service name.");
          dlt_user_log_write_string(auStack_82c,"Sd unit:");
          dlt_user_log_write_string(auStack_82c,local_830);
          dlt_user_log_write_finish(auStack_82c);
        }
      }
      free(local_830);
      DAT_00023cd0 = 0;
      goto LAB_00015958;
    }
    sVar4 = strlen(local_830);
    iVar3 = g_strndup(pcVar1,sVar4 - 8);
    free(local_830);
    DAT_00023cd0 = iVar3;
    if (iVar3 == 0) goto LAB_00015958;
  }
  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
    iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_82c,4);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_82c,"InitPersistency: Coding app unit name = ");
      dlt_user_log_write_string(auStack_82c,DAT_00023cd0);
      dlt_user_log_write_finish(auStack_82c);
    }
  }
LAB_00015a34:
  iVar3 = pclInitLibrary();
  if (iVar3 < 0) {
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar6 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_82c,2);
      if (0 < iVar6) {
        dlt_user_log_write_string(auStack_82c,"InitPersistency :pclInitLibrary error: ");
        dlt_user_log_write_int(auStack_82c,iVar3);
        dlt_user_log_write_finish(auStack_82c);
      }
    }
    uVar5 = 0;
  }
  else {
    uVar5 = 1;
    DAT_00023cd4 = 1;
  }
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar5);
  }
  return;
}



//==== FUN_00015c18 @ 00015c18 size=792

void FUN_00015c18(undefined1 *param_1,uint param_2,undefined1 *param_3,undefined2 *param_4)

{
  undefined1 uVar1;
  undefined1 uVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  undefined1 auStack_83c [2072];
  int local_24;
  
  local_24 = __stack_chk_guard;
  if (param_1 == (undefined1 *)0x0) {
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_83c,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_83c,"Invalid argument in DiagSvcFctCodingWrite call.");
        dlt_user_log_write_finish(auStack_83c);
      }
    }
    uVar4 = 0xfdfffffd;
  }
  else if (param_2 < 2) {
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_83c,2);
      if (0 < iVar3) {
        dlt_user_log_write_string
                  (auStack_83c,"Input buffer is too small in DiagSvcFctCodingWrite call.");
        dlt_user_log_write_finish(auStack_83c);
      }
    }
    uVar4 = 0xfdfffffb;
  }
  else if ((DAT_00023cd4 == '\0') && (iVar3 = FUN_0001586c(), iVar3 == 0)) {
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_83c,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_83c,"Failed to init persistency before coding!");
        dlt_user_log_write_finish(auStack_83c);
      }
    }
    uVar4 = 0xfdfffff6;
  }
  else {
    uVar1 = *param_1;
    uVar2 = param_1[1];
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_83c,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_83c,"Calling SysCfg coding with codingBlockID = ");
        dlt_user_log_write_uint16(auStack_83c,CONCAT11(uVar1,uVar2));
        dlt_user_log_write_string(auStack_83c," and coding data buffer size = ");
        dlt_user_log_write_uint32(auStack_83c,param_2 - 2);
        dlt_user_log_write_finish(auStack_83c);
      }
    }
    iVar3 = sswSysCfg_PerformCustomerCoding(0,0,CONCAT11(uVar1,uVar2),param_1 + 2,param_2 - 2);
    if (iVar3 == 0) {
      uVar4 = 1;
    }
    else {
      if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
        iVar5 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_83c,2);
        if (0 < iVar5) {
          dlt_user_log_write_string
                    (auStack_83c,"sswSysCfg_PerformCustomerCoding call failed. Error code ");
          dlt_user_log_write_int32(auStack_83c,iVar3);
          dlt_user_log_write_finish(auStack_83c);
        }
        if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)
            ) && (iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_83c,2), 0 < iVar3)
           ) {
          dlt_user_log_write_string
                    (auStack_83c,"Notification of clients registered for coding failed. Error code "
                    );
          dlt_user_log_write_int(auStack_83c,0xfdfffff6);
          dlt_user_log_write_finish(auStack_83c);
        }
      }
      if (param_3 == (undefined1 *)0x0 || param_4 == (undefined2 *)0x0) {
        uVar4 = 0;
      }
      else {
        uVar4 = 0;
        *param_3 = 0x22;
        *param_4 = 1;
      }
    }
  }
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar4);
  }
  return;
}



//==== FUN_00015f6c @ 00015f6c size=7352

void FUN_00015f6c(int param_1,int param_2,undefined4 param_3)

{
  bool bVar1;
  char cVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  code *pcVar6;
  int iVar7;
  char *pcVar8;
  uint uVar9;
  int *piVar10;
  undefined4 *puVar11;
  uint *puVar12;
  undefined4 uVar13;
  undefined4 *puVar14;
  undefined1 *puVar15;
  int local_8c0;
  int local_8b4;
  undefined2 local_89a;
  int local_898;
  int *local_894;
  undefined1 auStack_890 [4];
  undefined4 local_88c;
  undefined1 auStack_888 [8];
  undefined1 auStack_880 [56];
  undefined1 auStack_848 [2072];
  undefined1 local_30 [4];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  local_89a = 0;
  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
    iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_848,"DiagSvcEntryFunction() Begin");
      dlt_user_log_write_finish(auStack_848);
    }
  }
  if (param_1 == 2) {
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_848,"Performing CODING_INSTALL request...");
        dlt_user_log_write_finish(auStack_848);
      }
    }
    if ((DAT_00023cd4 == '\0') && (iVar3 = FUN_0001586c(), iVar3 == 0)) {
      if (diagSvcPlfCodingDLTCtx._8_4_ == 0) {
        local_8b4 = -0x200000a;
        goto LAB_00016014;
      }
      cVar2 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
      if (cVar2 < '\x03') {
        local_8b4 = -0x200000a;
      }
      else {
        iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_848,"Failed to init persistency before coding!");
          dlt_user_log_write_finish(auStack_848);
        }
        local_8b4 = -0x200000a;
LAB_00016a10:
        if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00016014;
        cVar2 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
      }
LAB_00016550:
      if ('\x01' < cVar2) {
        iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_848,
                     "CODING_INSTALL: DiagSvcFctCodingWrite call function failed. Error code :");
          dlt_user_log_write_int(auStack_848,local_8b4);
          dlt_user_log_write_finish(auStack_848);
        }
LAB_000165a0:
        if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00016014;
      }
    }
    else {
      puVar12 = &CodingNotifConfParser::getInstance()::instance;
      if (((CodingNotifConfParser::getInstance()::instance & 1) == 0) &&
         (iVar3 = __cxa_guard_acquire(&CodingNotifConfParser::getInstance()::instance), iVar3 != 0))
      {
        CFileParser::CFileParser((CFileParser *)CodingNotifConfParser::getInstance()::instance);
        CodingNotifConfParser::getInstance()::instance._52_4_ = 0;
        CodingNotifConfParser::getInstance()::instance._0_4_ = &PTR__CodingNotifConfParser_000238f0;
        pthread_mutex_init((pthread_mutex_t *)
                           (CodingNotifConfParser::getInstance()::instance + 0x38),
                           (pthread_mutexattr_t *)0x0);
        CodingNotifConfParser::getInstance()::instance._48_4_ = 0;
        __cxa_guard_release(puVar12);
        __aeabi_atexit(CodingNotifConfParser::getInstance()::instance,
                       CodingNotifConfParser::~CodingNotifConfParser,&DAT_00023ca0);
      }
      if (CodingNotifConfParser::getInstance()::instance._48_4_ != 0) {
LAB_00016438:
        puVar11 = DAT_00023ccc;
        if (DAT_00023ccc == (undefined4 *)0x0) {
          if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
             ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
            iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_848,"ResourceIdList empty - Full coding expected");
              dlt_user_log_write_finish(auStack_848);
            }
            goto LAB_00016bac;
          }
LAB_0001738c:
          uVar5 = 0;
          local_8c0 = 0;
        }
        else {
          if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
             ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
            iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_848,"ResourceIdList: Nof Elements in list:");
              uVar13 = g_slist_length(DAT_00023ccc);
              dlt_user_log_write_int(auStack_848,uVar13);
              dlt_user_log_write_string(auStack_848,"Elements:");
              dlt_user_log_write_finish(auStack_848);
            }
          }
          puVar15 = diagSvcPlfCodingDLTCtx;
          do {
            uVar13 = *puVar11;
            if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                ('\x04' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) &&
               (iVar3 = dlt_user_log_write_start(puVar15,auStack_848,5), 0 < iVar3)) {
              dlt_user_log_write_string(auStack_848,uVar13);
              dlt_user_log_write_finish(auStack_848);
            }
            puVar11 = (undefined4 *)puVar11[1];
          } while (puVar11 != (undefined4 *)0x0);
LAB_00016bac:
          puVar11 = DAT_00023ccc;
          if (DAT_00023ccc == (undefined4 *)0x0) goto LAB_0001738c;
          if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
             ('\x04' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
            iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,5);
            if (0 < iVar3) {
              dlt_user_log_write_string
                        (auStack_848,
                         "DiagSvcFctCodingDataInstall(): Prepare list of written resourceids");
              dlt_user_log_write_finish(auStack_848);
            }
          }
          uVar5 = g_slist_length(DAT_00023ccc);
          local_8c0 = g_malloc0(uVar5 << 2);
          if (local_8c0 == 0) {
            if ((diagSvcPlfCodingDLTCtx._8_4_ == 0) ||
               (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x03')) goto LAB_0001738c;
            iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
            if (0 < iVar3) {
              dlt_user_log_write_string
                        (auStack_848,"DiagSvcFctCodingDataInstall(): Cannot allocate memory");
              dlt_user_log_write_finish(auStack_848);
            }
            uVar5 = 0;
          }
          else if (uVar5 != 0) {
            puVar14 = (undefined4 *)(local_8c0 + -4);
            uVar9 = 0;
            do {
              uVar9 = uVar9 + 1;
              puVar14 = puVar14 + 1;
              *puVar14 = *puVar11;
              puVar11 = (undefined4 *)puVar11[1];
            } while ((puVar11 == (undefined4 *)0x0 || uVar9 <= uVar5) &&
                     (puVar11 != (undefined4 *)0x0 && uVar5 != uVar9));
          }
        }
        if (((*puVar12 & 1) == 0) && (iVar3 = __cxa_guard_acquire(puVar12), iVar3 != 0)) {
          CFileParser::CFileParser((CFileParser *)CodingNotifConfParser::getInstance()::instance);
          CodingNotifConfParser::getInstance()::instance._52_4_ = 0;
          CodingNotifConfParser::getInstance()::instance._0_4_ =
               &PTR__CodingNotifConfParser_000238f0;
          pthread_mutex_init((pthread_mutex_t *)
                             (CodingNotifConfParser::getInstance()::instance + 0x38),
                             (pthread_mutexattr_t *)0x0);
          CodingNotifConfParser::getInstance()::instance._48_4_ = 0;
          __cxa_guard_release(puVar12);
          __aeabi_atexit(CodingNotifConfParser::getInstance()::instance,
                         CodingNotifConfParser::~CodingNotifConfParser,&DAT_00023ca0);
        }
        if (CodingNotifConfParser::getInstance()::instance._48_4_ == 0) {
          local_8b4 = 1;
        }
        else {
          local_8b4 = 1;
          puVar11 = (undefined4 *)CodingNotifConfParser::getInstance()::instance._48_4_;
          do {
            if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
               ('\x04' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
              iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,5);
              if (0 < iVar3) {
                dlt_user_log_write_string(auStack_848,"DiagSvcFctCodingDataInstall(): Open Library")
                ;
                dlt_user_log_write_string(auStack_848,*puVar11);
                dlt_user_log_write_finish(auStack_848);
              }
            }
            iVar3 = dlopen(*puVar11,1);
            if (iVar3 == 0) {
              if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                 ('\x02' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
                if (0 < iVar3) {
                  dlt_user_log_write_string
                            (auStack_848,"DiagSvcFctCodingDataInstall(): Cannot open");
                  dlt_user_log_write_string(auStack_848,*puVar11);
                  dlt_user_log_write_finish(auStack_848);
                }
              }
            }
            else {
              if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                 ('\x04' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                iVar4 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,5);
                if (0 < iVar4) {
                  dlt_user_log_write_string
                            (auStack_848,"DiagSvcFctCodingDataInstall(): Find symbol");
                  dlt_user_log_write_string(auStack_848,"InstallCodingData");
                  dlt_user_log_write_finish(auStack_848);
                }
              }
              dlerror();
              pcVar6 = (code *)dlsym(iVar3,"InstallCodingData");
              iVar4 = dlerror();
              if (iVar4 == 0) {
                if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                   ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                  iVar4 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
                  if (0 < iVar4) {
                    dlt_user_log_write_string
                              (auStack_848,"DiagSvcFctCodingDataInstall(): execute function");
                    dlt_user_log_write_string(auStack_848,"InstallCodingData");
                    dlt_user_log_write_string(auStack_848,"of library");
                    dlt_user_log_write_string(auStack_848,*puVar11);
                    dlt_user_log_write_finish(auStack_848);
                  }
                }
                if (pcVar6 == (code *)0x0) {
                  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                     ('\x02' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                    iVar4 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
                    if (0 < iVar4) {
                      dlt_user_log_write_string
                                (auStack_848,"DiagSvcFctCodingDataInstall(): Cannot call function");
                      dlt_user_log_write_string(auStack_848,"InstallCodingData");
                      dlt_user_log_write_string(auStack_848," - NULL pointer");
                      dlt_user_log_write_finish(auStack_848);
                    }
                  }
                }
                else {
                  iVar4 = (*pcVar6)(local_8c0,uVar5);
                  if (iVar4 != 0) {
                    local_8b4 = 0;
                    local_30[0] = 0x22;
                    local_89a = 1;
                  }
                  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                     ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                    iVar7 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
                    if (0 < iVar7) {
                      dlt_user_log_write_string(auStack_848,"DiagSvcFctCodingDataInstall()");
                      dlt_user_log_write_string(auStack_848,"InstallCodingData");
                      dlt_user_log_write_string(auStack_848,"returns");
                      dlt_user_log_write_int(auStack_848,iVar4);
                      dlt_user_log_write_finish(auStack_848);
                    }
                  }
                }
              }
              else if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                      ('\x02' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                iVar7 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
                if (0 < iVar7) {
                  dlt_user_log_write_string
                            (auStack_848,"DiagSvcFctCodingDataInstall(): Cannot find function");
                  dlt_user_log_write_string(auStack_848,"InstallCodingData");
                  dlt_user_log_write_string(auStack_848,&DAT_0001ac04);
                  dlt_user_log_write_string(auStack_848,*puVar11);
                  dlt_user_log_write_string(auStack_848,"Error=");
                  dlt_user_log_write_string(auStack_848,iVar4);
                  dlt_user_log_write_finish(auStack_848);
                }
              }
              dlclose(iVar3);
            }
            puVar11 = (undefined4 *)puVar11[1];
          } while (puVar11 != (undefined4 *)0x0);
        }
        if (local_8c0 != 0) {
          g_free();
        }
        if (DAT_00023ccc != (undefined4 *)0x0) {
          FUN_00015794();
        }
        sswSysCfg_RegisterFctGetWrittenResourceId(0);
        if (local_8b4 != 1) {
          if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00016014;
          cVar2 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
          if ('\x02' < cVar2) {
            iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
            if (0 < iVar3) {
              dlt_user_log_write_string
                        (auStack_848,
                         "DiagSvcFctCodingDataInstall(): No Notification of clients due to coding error"
                        );
              dlt_user_log_write_finish(auStack_848);
            }
            goto LAB_00016a10;
          }
          goto LAB_00016550;
        }
        local_898 = -0x2000001;
        local_894 = (int *)0x0;
        if (((*puVar12 & 1) == 0) && (iVar3 = __cxa_guard_acquire(puVar12), iVar3 != 0)) {
          CFileParser::CFileParser((CFileParser *)CodingNotifConfParser::getInstance()::instance);
          CodingNotifConfParser::getInstance()::instance._52_4_ = 0;
          CodingNotifConfParser::getInstance()::instance._0_4_ =
               &PTR__CodingNotifConfParser_000238f0;
          pthread_mutex_init((pthread_mutex_t *)
                             (CodingNotifConfParser::getInstance()::instance + 0x38),
                             (pthread_mutexattr_t *)0x0);
          CodingNotifConfParser::getInstance()::instance._48_4_ = 0;
          __cxa_guard_release(puVar12);
          __aeabi_atexit(CodingNotifConfParser::getInstance()::instance,
                         CodingNotifConfParser::~CodingNotifConfParser,&DAT_00023ca0);
        }
        local_894 = (int *)FUN_000147d4(CodingNotifConfParser::getInstance()::instance);
        if (local_894 == (int *)0x0) {
          if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
             ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
            iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_848,"No client notified about coding.");
              dlt_user_log_write_finish(auStack_848);
            }
          }
        }
        else {
          puVar15 = auStack_888;
          dbus_error_init(auStack_890);
          if (DAT_00023cd8 == 0) {
            dbus_threads_init_default();
            DAT_00023cd8 = dbus_bus_get(1,auStack_890);
            iVar3 = dbus_error_is_set(auStack_890);
            if (iVar3 == 0) {
              if (DAT_00023cd8 == 0) {
                if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                   ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                  iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
                  if (0 < iVar3) {
                    dlt_user_log_write_string
                              (auStack_848,
                               "Failed to connect to DBus for coding notifications.Unknown error.");
                    dlt_user_log_write_finish(auStack_848);
                  }
                }
              }
              else {
                iVar3 = dbus_bus_request_name
                                  (DAT_00023cd8,
                                   "com.contiautomotive.diagnostic.service.plfcoding.notif",3,
                                   auStack_890,puVar12,puVar15);
                iVar4 = dbus_error_is_set(auStack_890);
                if (iVar4 != 0) {
                  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                     ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                    iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
                    if (0 < iVar3) {
                      dlt_user_log_write_string(auStack_848,"Failed to obtain DBus name \"");
                      dlt_user_log_write_string
                                (auStack_848,
                                 "com.contiautomotive.diagnostic.service.plfcoding.notif");
                      pcVar8 = "\"for coding notifications. Error : ";
                      goto LAB_00017ae4;
                    }
                  }
                  goto LAB_00017afc;
                }
                if ((iVar3 == 1) || (iVar3 == 4)) {
                  DAT_00023cdc = 1;
                  goto LAB_00017528;
                }
                if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                   ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                  iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
                  if (0 < iVar3) {
                    dlt_user_log_write_string
                              (auStack_848,
                               "Failed to obtain DBus name for coding notifications.Unknown error.")
                    ;
                    dlt_user_log_write_finish(auStack_848);
                  }
                }
              }
            }
            else {
              if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                  ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) &&
                 (iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2), 0 < iVar3)
                 ) {
                pcVar8 = "Failed to connect to DBus for coding notifications. Error : ";
LAB_00017ae4:
                dlt_user_log_write_string(auStack_848,pcVar8);
                dlt_user_log_write_string(auStack_848,local_88c);
                dlt_user_log_write_finish(auStack_848);
              }
LAB_00017afc:
              dbus_error_free(auStack_890);
            }
          }
          else {
LAB_00017528:
            if (local_894 != (int *)0x0) {
              piVar10 = local_894;
LAB_00017654:
              if (((*piVar10 == 0) || (piVar10[1] == 0)) || ((piVar10[2] == 0 || (piVar10[3] == 0)))
                 ) {
                if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                   ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                  iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
                  if (0 < iVar3) {
                    dlt_user_log_write_string
                              (auStack_848,
                               "Invalid info for client registered to coding notifications.Skipping client."
                              );
                    dlt_user_log_write_finish(auStack_848);
                  }
                }
              }
              else {
                iVar3 = dbus_message_new_method_call();
                if (iVar3 == 0) {
                  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                     ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                    iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
                    if (0 < iVar3) {
                      dlt_user_log_write_string
                                (auStack_848,"Cannot create message for registered client callback."
                                );
                      dlt_user_log_write_finish(auStack_848);
                    }
                    if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                        ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) &&
                       (iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2),
                       0 < iVar3)) {
                      dlt_user_log_write_string
                                (auStack_848,"Wrong BDus identification info or client not found.");
                      dlt_user_log_write_string(auStack_848,"DBus Name : ");
                      dlt_user_log_write_string(auStack_848,*piVar10);
                      dlt_user_log_write_finish(auStack_848);
                    }
                  }
                  goto LAB_00017648;
                }
                iVar4 = dbus_connection_send_with_reply_and_block
                                  (DAT_00023cd8,iVar3,0xffffffff,auStack_890);
                if (iVar4 == 0) {
                  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                     ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                    iVar4 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
                    if (0 < iVar4) {
                      dlt_user_log_write_string
                                (auStack_848,
                                 "Method call failed for registered client (DBus Name): ");
                      dlt_user_log_write_string(auStack_848,*piVar10);
                      dlt_user_log_write_finish(auStack_848);
                    }
                  }
                  iVar4 = dbus_error_is_set(auStack_890);
                  if (iVar4 != 0) {
                    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                       ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                      iVar4 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
                      if (0 < iVar4) {
                        dlt_user_log_write_string
                                  (auStack_848,"Registered client callback failed. Error : ");
                        dlt_user_log_write_string(auStack_848,local_88c);
                        dlt_user_log_write_finish(auStack_848);
                      }
                    }
                    dbus_error_free(auStack_890);
                  }
                  dbus_message_unref(iVar3);
                  piVar10 = (int *)piVar10[4];
                  goto LAB_0001764c;
                }
                dbus_message_unref(iVar3);
                iVar3 = dbus_message_iter_init(iVar4,auStack_880);
                if (iVar3 == 0) {
                  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                     ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                    iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
                    if (0 < iVar3) {
                      dlt_user_log_write_string
                                (auStack_848,
                                 "Method call failed for registered client (DBus Name): ");
                      dlt_user_log_write_string(auStack_848,*piVar10);
                      dlt_user_log_write_string(auStack_848,"No arguments.");
                      dlt_user_log_write_finish(auStack_848);
                    }
                  }
                }
                else {
                  iVar3 = dbus_message_iter_get_arg_type(auStack_880);
                  if (iVar3 == 0x69) {
                    dbus_message_iter_get_basic(auStack_880,&local_898);
                    if (local_898 == 1) {
                      dbus_message_unref(iVar4);
                      goto LAB_00017648;
                    }
                    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                       ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
                      if (0 < iVar3) {
                        dlt_user_log_write_string
                                  (auStack_848,
                                   "Error returned by registered client callback (DBus Name): ");
                        dlt_user_log_write_string(auStack_848,*piVar10);
                        dlt_user_log_write_string(auStack_848,"Error code : ");
                        dlt_user_log_write_int32(auStack_848,local_898);
                        dlt_user_log_write_finish(auStack_848);
                      }
                    }
                    bVar1 = false;
                    goto LAB_00017b28;
                  }
                  if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
                     ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
                    iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
                    if (0 < iVar3) {
                      dlt_user_log_write_string
                                (auStack_848,
                                 "Method call failed for registered client (DBus Name): ");
                      dlt_user_log_write_string(auStack_848,*piVar10);
                      dlt_user_log_write_string(auStack_848,"Wrong argument type.");
                      dlt_user_log_write_finish(auStack_848);
                    }
                  }
                }
              }
LAB_00017648:
              piVar10 = (int *)piVar10[4];
LAB_0001764c:
              if (piVar10 == (int *)0x0) goto LAB_00017b04;
              goto LAB_00017654;
            }
          }
LAB_00017b04:
          if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) &&
             ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
            iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
            if (0 < iVar3) {
              dlt_user_log_write_string
                        (auStack_848,"Notified clients registered to receive coding notifications.")
              ;
              dlt_user_log_write_finish(auStack_848);
            }
          }
          bVar1 = true;
LAB_00017b28:
          if (((*puVar12 & 1) == 0) && (iVar3 = __cxa_guard_acquire(), iVar3 != 0)) {
            CFileParser::CFileParser((CFileParser *)CodingNotifConfParser::getInstance()::instance);
            CodingNotifConfParser::getInstance()::instance._52_4_ = 0;
            CodingNotifConfParser::getInstance()::instance._0_4_ =
                 &PTR__CodingNotifConfParser_000238f0;
            pthread_mutex_init((pthread_mutex_t *)
                               (CodingNotifConfParser::getInstance()::instance + 0x38),
                               (pthread_mutexattr_t *)0x0);
            CodingNotifConfParser::getInstance()::instance._48_4_ = 0;
            __cxa_guard_release(puVar12);
            __aeabi_atexit(CodingNotifConfParser::getInstance()::instance,
                           CodingNotifConfParser::~CodingNotifConfParser,&DAT_00023ca0);
          }
          FUN_00014bf8(CodingNotifConfParser::getInstance()::instance,&local_894);
          if (!bVar1) {
            if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00016a2c;
            if (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x03') goto LAB_00016948;
            iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
            if (0 < iVar3) {
              dlt_user_log_write_string
                        (auStack_848,
                         "DiagSvcFctCodingDataInstall(): Notification of clients registered for coding failed. Error code "
                        );
              dlt_user_log_write_int(auStack_848,1);
              dlt_user_log_write_finish(auStack_848);
            }
          }
        }
LAB_000173cc:
        if (diagSvcPlfCodingDLTCtx._8_4_ == 0) {
LAB_00016a2c:
          local_8b4 = 1;
          goto LAB_00016014;
        }
        if (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x04') goto LAB_00016948;
        iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_848,"CODING_INSTALL request performed successfully.");
          dlt_user_log_write_finish(auStack_848);
        }
        local_8b4 = 1;
        goto LAB_000165a0;
      }
      if (((*puVar12 & 1) == 0) && (iVar3 = __cxa_guard_acquire(puVar12), iVar3 != 0)) {
        CFileParser::CFileParser((CFileParser *)CodingNotifConfParser::getInstance()::instance);
        CodingNotifConfParser::getInstance()::instance._52_4_ = 0;
        CodingNotifConfParser::getInstance()::instance._0_4_ = &PTR__CodingNotifConfParser_000238f0;
        pthread_mutex_init((pthread_mutex_t *)
                           (CodingNotifConfParser::getInstance()::instance + 0x38),
                           (pthread_mutexattr_t *)0x0);
        CodingNotifConfParser::getInstance()::instance._48_4_ = 0;
        __cxa_guard_release(puVar12);
        __aeabi_atexit(CodingNotifConfParser::getInstance()::instance,
                       CodingNotifConfParser::~CodingNotifConfParser,&DAT_00023ca0);
      }
      iVar3 = FUN_00014efc(CodingNotifConfParser::getInstance()::instance);
      if (iVar3 != 0) goto LAB_00016438;
      if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00016a2c;
      if ('\x02' < *(char *)diagSvcPlfCodingDLTCtx._8_4_) {
        iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_848,
                     "DiagSvcFctCodingDataInstall(): Cannot read configuration file before coding!")
          ;
          dlt_user_log_write_finish(auStack_848);
        }
        goto LAB_000173cc;
      }
LAB_00016948:
      local_8b4 = 1;
    }
    if (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x05') {
      cVar2 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
      goto LAB_00016008;
    }
    iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,5);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_848,"CODING_INSTALL response buffer size =");
      dlt_user_log_write_uint16(auStack_848,local_89a);
      dlt_user_log_write_string(auStack_848,"buffer content =");
      dlt_user_log_write_raw(auStack_848,local_30,local_89a);
      dlt_user_log_write_finish(auStack_848);
    }
LAB_00016200:
    if ((diagSvcPlfCodingDLTCtx._8_4_ == 0) || (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x04'))
    goto LAB_00016014;
LAB_00016224:
    iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_848,"Sending the response... Response code=");
      dlt_user_log_write_int(auStack_848,local_8b4);
      dlt_user_log_write_finish(auStack_848);
    }
  }
  else if (param_1 == 3) {
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_848,"Performing CODING_PARTIAL_WRITE request...");
        dlt_user_log_write_finish(auStack_848);
      }
      if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x04' < *(char *)diagSvcPlfCodingDLTCtx._8_4_))
         && (iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,5), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_848,"CODING_PARTIAL_WRITE request content : data size =");
        dlt_user_log_write_uint16(auStack_848,param_3);
        dlt_user_log_write_finish(auStack_848);
      }
    }
    if (((param_2 != 0) && (diagSvcPlfCodingDLTCtx._8_4_ != 0)) &&
       ('\x04' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,5);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_848,"data buffer =");
        dlt_user_log_write_raw(auStack_848,param_2,param_3);
        dlt_user_log_write_finish(auStack_848);
      }
    }
    iVar3 = sswSysCfg_RegisterFctGetWrittenResourceId(&LAB_000152b8);
    if (iVar3 == 0) {
      local_8b4 = FUN_00015c18(param_2,param_3,local_30,&local_89a);
      if (local_8b4 != 1) goto LAB_0001632c;
      if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00016014;
      if ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_) {
        iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_848,"CODING_PARTIAL_WRITE request performed successfully.");
          dlt_user_log_write_finish(auStack_848);
        }
        goto LAB_00016384;
      }
    }
    else {
      if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x02' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
        iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_848,
                     "CODING_PARTIAL_WRITE: Registration of GetWrittenResourceId Callback failed");
          dlt_user_log_write_finish(auStack_848);
        }
      }
      local_8b4 = -0x200000a;
LAB_0001632c:
      if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00016014;
      if ('\x01' < *(char *)diagSvcPlfCodingDLTCtx._8_4_) {
        iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_848,
                     "CODING_PARTIAL_WRITE: DiagSvcFctCodingWrite call function failed. Error code :"
                    );
          dlt_user_log_write_int(auStack_848,local_8b4);
          dlt_user_log_write_finish(auStack_848);
        }
LAB_00016384:
        if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00016014;
        if ('\x04' < *(char *)diagSvcPlfCodingDLTCtx._8_4_) {
          iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,5);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_848,"CODING_PARTIAL_WRITE response buffer size =");
            dlt_user_log_write_uint16(auStack_848,local_89a);
            goto LAB_000161e4;
          }
          goto LAB_00016200;
        }
      }
    }
    cVar2 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
LAB_00016008:
    if ('\x03' < cVar2) goto LAB_00016224;
  }
  else {
    if (param_1 != 1) {
      if (diagSvcPlfCodingDLTCtx._8_4_ == 0) {
        local_8b4 = -0x2000002;
        goto LAB_00016014;
      }
      cVar2 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
      if ('\x02' < cVar2) {
        iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_848,"Invalid function ID ");
          dlt_user_log_write_uint32(auStack_848,param_1);
          dlt_user_log_write_finish(auStack_848);
        }
        local_8b4 = -0x2000002;
        goto LAB_00016200;
      }
      local_8b4 = -0x2000002;
      goto LAB_00016008;
    }
    if ((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_848,"Performing CODING_WRITE request...");
        dlt_user_log_write_finish(auStack_848);
      }
      if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x04' < *(char *)diagSvcPlfCodingDLTCtx._8_4_))
         && (iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,5), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_848,"CODING_WRITE request content : data size =");
        dlt_user_log_write_uint16(auStack_848,param_3);
        dlt_user_log_write_finish(auStack_848);
      }
    }
    if (((param_2 != 0) && (diagSvcPlfCodingDLTCtx._8_4_ != 0)) &&
       ('\x04' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) {
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,5);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_848,"data buffer =");
        dlt_user_log_write_raw(auStack_848,param_2,param_3);
        dlt_user_log_write_finish(auStack_848);
      }
    }
    if (DAT_00023ccc != (undefined4 *)0x0) {
      FUN_00015794();
    }
    sswSysCfg_RegisterFctGetWrittenResourceId(0);
    local_8b4 = FUN_00015c18(param_2,param_3,local_30,&local_89a);
    if (local_8b4 != 1) {
      if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00016014;
      if (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x02') {
LAB_00016658:
        cVar2 = *(char *)diagSvcPlfCodingDLTCtx._8_4_;
        goto LAB_00016008;
      }
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,2);
      if (0 < iVar3) {
        dlt_user_log_write_string
                  (auStack_848,
                   "CODING_WRITE: DiagSvcFctCodingWrite call function failed. Error code :");
        dlt_user_log_write_int(auStack_848,local_8b4);
        dlt_user_log_write_finish(auStack_848);
      }
LAB_00016188:
      if (diagSvcPlfCodingDLTCtx._8_4_ == 0) goto LAB_00016014;
      if (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x05') goto LAB_00016658;
      iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,5);
      if (iVar3 < 1) goto LAB_00016200;
      dlt_user_log_write_string(auStack_848,"CODING_WRITE response buffer size =");
      dlt_user_log_write_uint16(auStack_848,local_89a);
LAB_000161e4:
      dlt_user_log_write_string(auStack_848,"buffer content =");
      dlt_user_log_write_raw(auStack_848,local_30,local_89a);
      dlt_user_log_write_finish(auStack_848);
      goto LAB_00016200;
    }
    if (diagSvcPlfCodingDLTCtx._8_4_ != 0) {
      if ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_) {
        iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_848,"CODING_WRITE request performed successfully.");
          dlt_user_log_write_finish(auStack_848);
        }
        goto LAB_00016188;
      }
      goto LAB_00016658;
    }
  }
LAB_00016014:
  iVar3 = sswDiagSvcSendResponse(local_8b4,local_30,local_89a);
  if (iVar3 < 0) {
    if ((diagSvcPlfCodingDLTCtx._8_4_ == 0) || (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x03'))
    goto LAB_0001604c;
    iVar4 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,3);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_848,"Failed to send the response. Error code :");
      dlt_user_log_write_int(auStack_848,iVar3);
      dlt_user_log_write_finish(auStack_848);
    }
  }
  else {
    if ((diagSvcPlfCodingDLTCtx._8_4_ == 0) || (*(char *)diagSvcPlfCodingDLTCtx._8_4_ < '\x04'))
    goto LAB_0001604c;
    iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_848,"Successfully sent the response.");
      dlt_user_log_write_finish(auStack_848);
    }
  }
  if (((diagSvcPlfCodingDLTCtx._8_4_ != 0) && ('\x03' < *(char *)diagSvcPlfCodingDLTCtx._8_4_)) &&
     (iVar3 = dlt_user_log_write_start(diagSvcPlfCodingDLTCtx,auStack_848,4), 0 < iVar3)) {
    dlt_user_log_write_string(auStack_848,"DiagSvcEntryFunction() End");
    dlt_user_log_write_finish(auStack_848);
  }
LAB_0001604c:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~CFileParser @ 00017e90 size=76

/* CFileParser::~CFileParser() */

void __thiscall CFileParser::~CFileParser(CFileParser *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR__CFileParser_00023918;
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Interim @ 00017ee8 size=64

/* WARNING: Removing unreachable block (ram,0x00017f24) */
/* CFileParser::Interim(unsigned int, unsigned int) */

void CFileParser::Interim(uint param_1,uint param_2)

{
  return;
}



//==== Error @ 00017f30 size=64

/* WARNING: Removing unreachable block (ram,0x00017f6c) */
/* CFileParser::Error(unsigned int, unsigned int, unsigned int) */

void CFileParser::Error(uint param_1,uint param_2,uint param_3)

{
  return;
}



//==== ~CFileParser @ 00017f78 size=88

/* CFileParser::~CFileParser() */

void __thiscall CFileParser::~CFileParser(CFileParser *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR__CFileParser_00023918;
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== CFileParser @ 00017fdc size=120

/* CFileParser::CFileParser() */

void __thiscall CFileParser::CFileParser(CFileParser *this)

{
  int iVar1;
  
  *(undefined4 *)(this + 0x24) = 0;
  *(undefined4 *)(this + 0x28) = 0;
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR__CFileParser_00023918;
  *(undefined4 *)(this + 0x2c) = 0;
  memcpy(this + 4,"=.,-+*:;\"",10);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== xstricmp @ 00018064 size=156

/* WARNING: Removing unreachable block (ram,0x000180fc) */
/* xstricmp(char const*, char const*) */

void xstricmp(char *param_1,char *param_2)

{
  uint uVar1;
  uint uVar2;
  
  if (param_1 != (char *)0x0 && param_2 != (char *)0x0) {
    do {
      uVar2 = (uint)(byte)*param_1;
      uVar1 = (uint)(byte)*param_2;
      if (uVar2 - 0x41 < 0x1a) {
        uVar2 = uVar2 + 0x20 & 0xff;
      }
      if (uVar1 - 0x41 < 0x1a) {
        uVar1 = uVar1 + 0x20 & 0xff;
      }
      param_1 = param_1 + 1;
      param_2 = param_2 + 1;
    } while (uVar2 != 0 && uVar2 == uVar1);
  }
  return;
}



//==== ParseNewLine @ 00018108 size=188

/* CFileParser::ParseNewLine() */

void __thiscall CFileParser::ParseNewLine(CFileParser *this)

{
  char cVar1;
  int iVar2;
  
  iVar2 = __stack_chk_guard;
  if (*(int *)(this + 0x2c) != 0) {
    cVar1 = **(char **)(this + 0x2c);
    while ((cVar1 != '\0' && (**(char **)(this + 0x2c) != '\r' && **(char **)(this + 0x2c) != '\n'))
          ) {
      *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
      cVar1 = **(char **)(this + 0x2c);
    }
    while ((**(char **)(this + 0x2c) != '\0' &&
           (**(char **)(this + 0x2c) == '\r' || **(char **)(this + 0x2c) == '\n'))) {
      *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
    }
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ParseEmptyLine @ 000181cc size=120

/* WARNING: Removing unreachable block (ram,0x00018240) */
/* CFileParser::ParseEmptyLine() const */

void __thiscall CFileParser::ParseEmptyLine(CFileParser *this)

{
  return;
}



//==== ParseWhitespace @ 0001824c size=108

/* CFileParser::ParseWhitespace() */

void __thiscall CFileParser::ParseWhitespace(CFileParser *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if (*(int *)(this + 0x2c) != 0) {
    while (**(char **)(this + 0x2c) == ' ' || **(char **)(this + 0x2c) == '\t') {
      *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ParseDec @ 000182c0 size=208

/* CFileParser::ParseDec(unsigned int&) */

void __thiscall CFileParser::ParseDec(CFileParser *this,uint *param_1)

{
  byte bVar1;
  int iVar2;
  undefined4 uVar3;
  byte *pbVar4;
  uint uVar5;
  uint uVar6;
  byte *pbVar7;
  
  iVar2 = __stack_chk_guard;
  uVar6 = 0;
  *param_1 = 0;
  if (*(int *)(this + 0x2c) == 0) {
    uVar3 = 0;
  }
  else if (**(byte **)(this + 0x2c) - 0x30 < 10) {
    bVar1 = **(byte **)(this + 0x2c);
    while (bVar1 - 0x30 < 10) {
      pbVar4 = *(byte **)(this + 0x2c);
      *param_1 = uVar6 * 10;
      *(byte **)(this + 0x2c) = pbVar4 + 1;
      pbVar7 = *(byte **)(this + 0x2c);
      uVar5 = *pbVar4 - 0x30;
      if (9 < (uVar5 & 0xff)) {
        uVar5 = 0;
      }
      uVar6 = uVar5 + uVar6 * 10;
      *param_1 = uVar6;
      bVar1 = *pbVar7;
    }
    uVar3 = 1;
  }
  else {
    uVar3 = 0;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar3);
  }
  return;
}



//==== ParseHex @ 00018398 size=328

/* CFileParser::ParseHex(unsigned int&, bool) */

void __thiscall CFileParser::ParseHex(CFileParser *this,uint *param_1,bool param_2)

{
  byte bVar1;
  int iVar2;
  ushort **ppuVar3;
  undefined4 uVar4;
  byte *pbVar5;
  uint uVar6;
  uint uVar7;
  uint uVar8;
  
  iVar2 = __stack_chk_guard;
  *param_1 = 0;
  if (*(int *)(this + 0x2c) != 0) {
    if ((**(char **)(this + 0x2c) == '\r' || **(char **)(this + 0x2c) == '\n') && (param_2)) {
      do {
        *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
      } while (**(char **)(this + 0x2c) == '\r' || **(char **)(this + 0x2c) == '\n');
    }
    bVar1 = **(byte **)(this + 0x2c);
    ppuVar3 = __ctype_b_loc();
    if (((*ppuVar3)[bVar1] & 0x1000) != 0) {
      if (((*ppuVar3)[**(byte **)(this + 0x2c)] & 0x1000) != 0) {
        uVar6 = 0;
        do {
          pbVar5 = *(byte **)(this + 0x2c);
          *param_1 = uVar6 * 0x10;
          *(byte **)(this + 0x2c) = pbVar5 + 1;
          uVar8 = (uint)*pbVar5;
          uVar7 = uVar8 - 0x30;
          if (9 < (uVar7 & 0xff)) {
            if (uVar8 - 0x61 < 6) {
              uVar7 = uVar8 - 0x57;
            }
            else if (uVar8 - 0x41 < 6) {
              uVar7 = uVar8 - 0x37;
            }
            else {
              uVar7 = 0;
            }
          }
          pbVar5 = *(byte **)(this + 0x2c);
          uVar6 = uVar7 + uVar6 * 0x10;
          *param_1 = uVar6;
        } while (((*ppuVar3)[*pbVar5] & 0x1000) != 0);
      }
      uVar4 = 1;
      goto LAB_000184bc;
    }
  }
  uVar4 = 0;
LAB_000184bc:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar4);
  }
  return;
}



//==== ParseNum @ 000184e8 size=232

/* CFileParser::ParseNum(unsigned int&, bool) */

void __thiscall CFileParser::ParseNum(CFileParser *this,uint *param_1,bool param_2)

{
  int iVar1;
  CFileParser *pCVar2;
  
  iVar1 = __stack_chk_guard;
  if (*(int *)(this + 0x2c) == 0) {
    return;
  }
  if (**(char **)(this + 0x2c) == '0') {
    *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
    if ((**(char **)(this + 0x2c) == 'x') || (**(char **)(this + 0x2c) == 'X')) {
      pCVar2 = (CFileParser *)(*(int *)(this + 0x2c) + 1);
      *(CFileParser **)(this + 0x2c) = pCVar2;
      if (iVar1 == __stack_chk_guard) {
        ParseHex(this,param_1,param_2);
        return;
      }
      goto LAB_000185cc;
    }
    *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + -1;
  }
  pCVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    ParseDec(this,param_1);
    return;
  }
LAB_000185cc:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pCVar2);
}



//==== ParseFloat @ 000185d8 size=476

/* CFileParser::ParseFloat(double&) */

void __thiscall CFileParser::ParseFloat(CFileParser *this,double *param_1)

{
  char cVar1;
  byte bVar2;
  int iVar3;
  ushort **ppuVar4;
  undefined4 uVar5;
  byte *pbVar6;
  char *pcVar7;
  byte *pbVar8;
  int iVar9;
  uint uVar10;
  uint in_fpscr;
  double dVar11;
  double dVar12;
  
  iVar3 = __stack_chk_guard;
  if (*(int *)(this + 0x2c) != 0) {
    pcVar7 = *(char **)(this + 0x2c);
    *(undefined4 *)param_1 = 0;
    *(undefined4 *)((int)param_1 + 4) = 0;
    cVar1 = *pcVar7;
    if (cVar1 == '-') {
      *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
    }
    bVar2 = **(byte **)(this + 0x2c);
    ppuVar4 = __ctype_b_loc();
    if (((*ppuVar4)[bVar2] & 0x1000) != 0) {
      if (**(byte **)(this + 0x2c) - 0x30 < 10) {
        dVar11 = 0.0;
        do {
          pbVar6 = *(byte **)(this + 0x2c);
          *param_1 = dVar11 * 10.0;
          *(byte **)(this + 0x2c) = pbVar6 + 1;
          pbVar8 = *(byte **)(this + 0x2c);
          uVar10 = *pbVar6 - 0x30;
          if ((uVar10 & 0xff) < 10) {
            dVar12 = (double)VectorSignedToFloat(uVar10,(byte)(in_fpscr >> 0x16) & 3);
          }
          else {
            dVar12 = 0.0;
          }
          dVar11 = dVar11 * 10.0 + dVar12;
          *param_1 = dVar11;
        } while (*pbVar8 - 0x30 < 10);
      }
      if ((**(char **)(this + 0x2c) == '.') || (**(char **)(this + 0x2c) == ',')) {
        dVar11 = *param_1;
        *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
        if (**(byte **)(this + 0x2c) - 0x30 < 10) {
          iVar9 = 1;
          do {
            pbVar6 = *(byte **)(this + 0x2c);
            iVar9 = iVar9 * 10;
            *param_1 = dVar11 * 10.0;
            *(byte **)(this + 0x2c) = pbVar6 + 1;
            pbVar8 = *(byte **)(this + 0x2c);
            uVar10 = *pbVar6 - 0x30;
            if ((uVar10 & 0xff) < 10) {
              dVar12 = (double)VectorSignedToFloat(uVar10,(byte)(in_fpscr >> 0x16) & 3);
            }
            else {
              dVar12 = 0.0;
            }
            dVar11 = dVar11 * 10.0 + dVar12;
            *param_1 = dVar11;
          } while (*pbVar8 - 0x30 < 10);
          dVar12 = (double)VectorUnsignedToFloat(iVar9,(byte)(in_fpscr >> 0x16) & 3);
        }
        else {
          dVar12 = 1.0;
        }
        *param_1 = dVar11 / dVar12;
      }
      if (cVar1 == '-') {
        uVar5 = 1;
        *param_1 = -*param_1;
      }
      else {
        uVar5 = 1;
      }
      goto LAB_000186f8;
    }
  }
  uVar5 = 0;
LAB_000186f8:
  if (iVar3 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar5);
  }
  return;
}



//==== ParseExist @ 000187c8 size=180

/* CFileParser::ParseExist(char*) */

void __thiscall CFileParser::ParseExist(CFileParser *this,char *param_1)

{
  bool bVar1;
  int iVar2;
  
  iVar2 = __stack_chk_guard;
  if (*(int *)(this + 0x2c) == 0) {
LAB_00018830:
    if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
      __stack_chk_fail();
    }
    return;
  }
  do {
    bVar1 = true;
    while( true ) {
      if ((((*(int *)(this + 0x2c) == 0) || (**(char **)(this + 0x2c) == '\0')) ||
          (param_1 + 1 == (char *)0x1)) || ((*param_1 == '\0' || (!bVar1)))) goto LAB_00018830;
      if (**(char **)(this + 0x2c) == *param_1) break;
      bVar1 = false;
    }
    *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
    param_1 = param_1 + 1;
  } while( true );
}



//==== ParseExist @ 00018884 size=112

/* CFileParser::ParseExist(char) */

void __thiscall CFileParser::ParseExist(CFileParser *this,char param_1)

{
  byte bVar1;
  int iVar2;
  bool bVar3;
  
  iVar2 = __stack_chk_guard;
  if (*(int *)(this + 0x2c) == 0) {
    bVar3 = false;
  }
  else {
    bVar1 = **(byte **)(this + 0x2c);
    *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
    bVar3 = (uint)bVar1 == (int)param_1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(bVar3);
  }
  return;
}



//==== ParseName @ 000188fc size=408

/* CFileParser::ParseName(char*, unsigned int, bool) */

void __thiscall CFileParser::ParseName(CFileParser *this,char *param_1,uint param_2,bool param_3)

{
  int iVar1;
  char *pcVar2;
  undefined4 uVar3;
  uint __n;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    uVar3 = 0;
  }
  else {
    uVar3 = 0;
    if (*(int *)(this + 0x2c) != 0) {
      if (**(char **)(this + 0x2c) == '\"') {
        *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
        pcVar2 = strchr(*(char **)(this + 0x2c),0x22);
        __n = (int)pcVar2 - *(int *)(this + 0x2c);
        if (__n < param_2) {
          memcpy(param_1,*(void **)(this + 0x2c),__n);
          param_2 = __n;
        }
        else {
          memcpy(param_1,*(void **)(this + 0x2c),param_2);
        }
        param_1[param_2] = '\0';
        uVar3 = 1;
        *(uint *)(this + 0x2c) = *(int *)(this + 0x2c) + __n + 1;
      }
      else {
        while (((**(char **)(this + 0x2c) == '\r' || **(char **)(this + 0x2c) == '\n' ||
                (**(char **)(this + 0x2c) == ' ' || **(char **)(this + 0x2c) == '\t')) && (param_3))
              ) {
          *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
        }
        while (((**(char **)(this + 0x2c) != '\0' &&
                (**(char **)(this + 0x2c) != ' ' && **(char **)(this + 0x2c) != '\t')) &&
               ((**(char **)(this + 0x2c) != '\r' && **(char **)(this + 0x2c) != '\n' &&
                (pcVar2 = strchr(",-=",(uint)**(byte **)(this + 0x2c)), pcVar2 == (char *)0x0))))) {
          param_2 = param_2 - 1;
          if (param_2 != 0) {
            pcVar2 = *(char **)(this + 0x2c);
            *(char **)(this + 0x2c) = pcVar2 + 1;
            *param_1 = *pcVar2;
            param_1 = param_1 + 1;
          }
        }
        uVar3 = 1;
        *param_1 = '\0';
      }
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar3);
  }
  return;
}



//==== ParseText @ 00018aa0 size=188

/* CFileParser::ParseText(char*, unsigned int) */

void __thiscall CFileParser::ParseText(CFileParser *this,char *param_1,uint param_2)

{
  int iVar1;
  undefined4 uVar2;
  char *pcVar3;
  char *pcVar4;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    uVar2 = 0;
  }
  else if (*(int *)(this + 0x2c) == 0) {
    uVar2 = 0;
  }
  else {
    while (pcVar3 = param_1, **(char **)(this + 0x2c) != '\0') {
      while( true ) {
        pcVar3 = param_1;
        if (**(char **)(this + 0x2c) == '\r' || **(char **)(this + 0x2c) == '\n') goto LAB_00018b2c;
        param_2 = param_2 - 1;
        if (param_2 == 0) break;
        pcVar4 = *(char **)(this + 0x2c);
        pcVar3 = param_1 + 1;
        *(char **)(this + 0x2c) = pcVar4 + 1;
        *param_1 = *pcVar4;
        param_1 = pcVar3;
        if (**(char **)(this + 0x2c) == '\0') goto LAB_00018b2c;
      }
    }
LAB_00018b2c:
    uVar2 = 1;
    *pcVar3 = '\0';
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar2);
  }
  return;
}



//==== ParseExclude @ 00018b64 size=224

/* CFileParser::ParseExclude(char*, unsigned int, char*) */

void __thiscall
CFileParser::ParseExclude(CFileParser *this,char *param_1,uint param_2,char *param_3)

{
  int iVar1;
  char *pcVar2;
  undefined4 uVar3;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0 || param_3 == (char *)0x0) {
    uVar3 = 0;
  }
  else {
    uVar3 = 0;
    if (*(int *)(this + 0x2c) != 0) {
      while (((**(char **)(this + 0x2c) != '\0' &&
              (**(char **)(this + 0x2c) != '\r' && **(char **)(this + 0x2c) != '\n')) &&
             (pcVar2 = strchr(param_3,(uint)**(byte **)(this + 0x2c)), pcVar2 == (char *)0x0))) {
        param_2 = param_2 - 1;
        if (param_2 != 0) {
          pcVar2 = *(char **)(this + 0x2c);
          *(char **)(this + 0x2c) = pcVar2 + 1;
          *param_1 = *pcVar2;
          param_1 = param_1 + 1;
        }
      }
      uVar3 = 1;
      *param_1 = '\0';
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar3);
  }
  return;
}



//==== ParseExclude @ 00018c4c size=204

/* CFileParser::ParseExclude(char*, unsigned int, char) */

void __thiscall CFileParser::ParseExclude(CFileParser *this,char *param_1,uint param_2,char param_3)

{
  int iVar1;
  undefined4 uVar2;
  char *pcVar3;
  char *pcVar4;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    uVar2 = 0;
  }
  else if (*(int *)(this + 0x2c) == 0) {
    uVar2 = 0;
  }
  else {
    while (pcVar3 = param_1, **(char **)(this + 0x2c) != '\0') {
      while( true ) {
        pcVar3 = param_1;
        if ((**(char **)(this + 0x2c) == '\r' || **(char **)(this + 0x2c) == '\n') ||
           ((uint)**(byte **)(this + 0x2c) == (int)param_3)) goto LAB_00018ce8;
        param_2 = param_2 - 1;
        if (param_2 == 0) break;
        pcVar4 = *(char **)(this + 0x2c);
        pcVar3 = param_1 + 1;
        *(char **)(this + 0x2c) = pcVar4 + 1;
        *param_1 = *pcVar4;
        param_1 = pcVar3;
        if (**(char **)(this + 0x2c) == '\0') goto LAB_00018ce8;
      }
    }
LAB_00018ce8:
    uVar2 = 1;
    *pcVar3 = '\0';
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar2);
  }
  return;
}



//==== ParseComment @ 00018e14 size=296

/* CFileParser::ParseComment(char*, unsigned int, char) */

void __thiscall CFileParser::ParseComment(CFileParser *this,char *param_1,uint param_2,char param_3)

{
  char cVar1;
  int iVar2;
  undefined4 uVar3;
  char *pcVar4;
  char *pcVar5;
  
  iVar2 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    uVar3 = 0;
  }
  else if (*(int *)(this + 0x2c) == 0) {
    uVar3 = 0;
  }
  else {
    cVar1 = **(char **)(this + 0x2c);
    while (((cVar1 != '\0' && (**(char **)(this + 0x2c) != '\r' && **(char **)(this + 0x2c) != '\n')
            ) && ((uint)**(byte **)(this + 0x2c) != (int)param_3))) {
      *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
      cVar1 = **(char **)(this + 0x2c);
    }
    pcVar4 = param_1;
    if ((uint)**(byte **)(this + 0x2c) == (int)param_3) {
      *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
      while (pcVar4 = param_1, **(char **)(this + 0x2c) != '\0') {
        while( true ) {
          pcVar4 = param_1;
          if (**(char **)(this + 0x2c) == '\r' || **(char **)(this + 0x2c) == '\n')
          goto LAB_00018eb0;
          param_2 = param_2 - 1;
          if (param_2 == 0) break;
          pcVar5 = *(char **)(this + 0x2c);
          pcVar4 = param_1 + 1;
          *(char **)(this + 0x2c) = pcVar5 + 1;
          *param_1 = *pcVar5;
          param_1 = pcVar4;
          if (**(char **)(this + 0x2c) == '\0') goto LAB_00018eb0;
        }
      }
    }
LAB_00018eb0:
    uVar3 = 1;
    *pcVar4 = '\0';
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar3);
  }
  return;
}



//==== ParseToken @ 00018f44 size=280

/* CFileParser::ParseToken(char**, char*, bool, bool) */

void __thiscall
CFileParser::ParseToken(CFileParser *this,char **param_1,char *param_2,bool param_3,bool param_4)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  char *__s2;
  undefined4 uVar4;
  char acStack_64 [64];
  int local_24;
  
  local_24 = __stack_chk_guard;
  uVar4 = *(undefined4 *)(this + 0x2c);
  if (param_2 == (char *)0x0) {
    iVar1 = ParseName(this,acStack_64,0x40,param_4);
  }
  else {
    iVar1 = ParseExclude(this,acStack_64,0x40,param_2);
  }
  if (iVar1 == 0) {
    iVar1 = -1;
  }
  else {
    if ((param_1 != (char **)0x0) && (__s2 = *param_1, __s2 != (char *)0x0)) {
      iVar1 = 0;
      if (!param_3) goto LAB_00019048;
      do {
        uVar2 = strcmp(acStack_64,__s2);
        iVar3 = 1 - uVar2;
        if (1 < uVar2) {
          iVar3 = 0;
        }
        while( true ) {
          if (iVar3 != 0) {
            if ((param_1[1] != (char *)0x0) || (iVar1 != -1)) goto LAB_00018fa4;
            goto LAB_00019020;
          }
          param_1 = param_1 + 1;
          __s2 = *param_1;
          iVar1 = iVar1 + 1;
          if (__s2 == (char *)0x0) goto LAB_00019020;
          if (param_3) break;
LAB_00019048:
          uVar2 = xstricmp(acStack_64,__s2);
          iVar3 = 1 - uVar2;
          if (1 < uVar2) {
            iVar3 = 0;
          }
        }
      } while( true );
    }
LAB_00019020:
    iVar1 = -1;
    *(undefined4 *)(this + 0x2c) = uVar4;
  }
LAB_00018fa4:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar1);
  }
  return;
}



//==== ParseSection @ 00019064 size=296

/* CFileParser::ParseSection(char**, bool) */

void __thiscall CFileParser::ParseSection(CFileParser *this,char **param_1,bool param_2)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  char *__s2;
  undefined4 uVar4;
  char acStack_64 [64];
  int local_24;
  
  local_24 = __stack_chk_guard;
  uVar4 = *(undefined4 *)(this + 0x2c);
  if ((*(int *)(this + 0x2c) != 0) && (**(char **)(this + 0x2c) == '[')) {
    *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
    iVar2 = ParseExclude(this,acStack_64,0x40,"]");
    if (iVar2 != 0) {
      if ((param_1 == (char **)0x0) || (__s2 = *param_1, __s2 == (char *)0x0)) {
LAB_0001917c:
        iVar1 = -1;
        *(undefined4 *)(this + 0x2c) = uVar4;
      }
      else {
        iVar2 = 0;
        do {
          if (param_2) {
            uVar3 = strcmp(acStack_64,__s2);
            iVar1 = 1 - uVar3;
            if (1 < uVar3) {
              iVar1 = 0;
            }
          }
          else {
            uVar3 = xstricmp(acStack_64,__s2);
            iVar1 = 1 - uVar3;
            if (1 < uVar3) {
              iVar1 = 0;
            }
          }
          if (iVar1 == 0) {
            iVar1 = -1;
          }
          else {
            *(int *)(this + 0x2c) = *(int *)(this + 0x2c) + 1;
            iVar1 = iVar2;
          }
          iVar2 = iVar2 + 1;
          if (iVar2 == 0x40) {
LAB_00019174:
            if (iVar1 == -1) goto LAB_0001917c;
            break;
          }
          param_1 = param_1 + 1;
          __s2 = *param_1;
          if (__s2 == (char *)0x0) goto LAB_00019174;
        } while (iVar1 == -1);
      }
      goto LAB_000190b4;
    }
  }
  iVar1 = -1;
LAB_000190b4:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar1);
  }
  return;
}



//==== IsEndOfText @ 00019198 size=96

/* WARNING: Removing unreachable block (ram,0x000191f4) */
/* CFileParser::IsEndOfText() const */

void __thiscall CFileParser::IsEndOfText(CFileParser *this)

{
  return;
}



//==== UnicodeToAnsi @ 00019200 size=108

/* CFileParser::UnicodeToAnsi(char*, unsigned short*) */

void __thiscall CFileParser::UnicodeToAnsi(CFileParser *this,char *param_1,ushort *param_2)

{
  ushort uVar1;
  int iVar2;
  
  iVar2 = __stack_chk_guard;
  if (param_1 != (char *)0x0 && param_2 != (ushort *)0x0) {
    uVar1 = *param_2;
    while (uVar1 != 0) {
      *param_1 = (char)uVar1;
      param_2 = param_2 + 1;
      param_1 = param_1 + 1;
      uVar1 = *param_2;
    }
    *param_1 = '\0';
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== AnsiToUnicode @ 00019274 size=108

/* CFileParser::AnsiToUnicode(unsigned short*, char*) */

void __thiscall CFileParser::AnsiToUnicode(CFileParser *this,ushort *param_1,char *param_2)

{
  byte bVar1;
  int iVar2;
  
  iVar2 = __stack_chk_guard;
  if (param_1 != (ushort *)0x0 && param_2 != (char *)0x0) {
    bVar1 = *param_2;
    while (bVar1 != 0) {
      *param_1 = (ushort)bVar1;
      param_2 = param_2 + 1;
      param_1 = param_1 + 1;
      bVar1 = *param_2;
    }
    *param_1 = 0;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ParseFile @ 000192e8 size=216

/* CFileParser::ParseFile(unsigned char*, unsigned int, unsigned int, unsigned int) */

void __thiscall
CFileParser::ParseFile(CFileParser *this,uchar *param_1,uint param_2,uint param_3,uint param_4)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (uchar *)0x0) {
    uVar3 = 0xfffffffe;
  }
  else {
    uVar4 = 0;
    *(undefined4 *)(this + 0x24) = 0;
    if (param_3 != 0) {
      do {
        *(uchar **)(this + 0x2c) = param_1;
        iVar2 = (**(code **)(*(int *)this + 8))(this,uVar4,param_4);
        if (iVar2 == 0) {
          uVar3 = 0xfffffffc;
          goto LAB_0001938c;
        }
        iVar2 = (**(code **)(*(int *)this + 0xc))(this,*(undefined4 *)(this + 0x24),param_4);
        if (iVar2 == 0) {
          uVar3 = 0xfffffffd;
          goto LAB_0001938c;
        }
        uVar4 = *(int *)(this + 0x24) + 1;
        *(uint *)(this + 0x24) = uVar4;
      } while (uVar4 < param_3);
    }
    uVar3 = 0;
  }
LAB_0001938c:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar3);
  }
  return;
}



//==== ParseScan @ 000193c8 size=1832

/* CFileParser::ParseScan(char*, ...) */

void CFileParser::ParseScan(char *param_1,...)

{
  uint *puVar1;
  byte bVar2;
  int iVar3;
  char *pcVar4;
  byte *in_r1;
  char **ppcVar5;
  int in_r2;
  byte *pbVar6;
  byte bVar7;
  undefined4 in_r3;
  uint uVar8;
  int *piVar9;
  int iVar10;
  uint uVar11;
  uint uVar12;
  byte *pbVar13;
  int iVar14;
  bool bVar15;
  uint uVar16;
  int *piVar17;
  undefined1 *puVar18;
  bool bVar19;
  bool bVar20;
  uint local_4c;
  int *local_48;
  int *local_44;
  double local_40;
  int local_34;
  int local_8;
  undefined4 local_4;
  
  local_48 = &local_8;
  local_34 = __stack_chk_guard;
  local_44 = local_48;
  local_8 = in_r2;
  local_4 = in_r3;
  if ((in_r1 == (byte *)0x0) || (uVar8 = (uint)*in_r1, uVar8 == 0)) {
    uVar12 = 1;
  }
  else {
    pbVar13 = (byte *)0x0;
    uVar16 = 0;
    iVar14 = 0;
    bVar15 = false;
    uVar11 = 0;
    bVar19 = true;
    do {
      switch(uVar8) {
      case 0x20:
        if ((*(int *)(param_1 + 0x2c) != 0) &&
           (**(char **)(param_1 + 0x2c) == '\t' || **(char **)(param_1 + 0x2c) == ' ')) {
          do {
            *(int *)(param_1 + 0x2c) = *(int *)(param_1 + 0x2c) + 1;
          } while (**(char **)(param_1 + 0x2c) == ' ' || **(char **)(param_1 + 0x2c) == '\t');
        }
        goto LAB_000195e4;
      case 0x21:
        pbVar6 = in_r1 + 1;
        piVar9 = local_48 + 1;
        if (!bVar19) {
          in_r1 = pbVar6;
        }
        puVar18 = (undefined1 *)*local_48;
        local_48 = piVar9;
        if (bVar19) {
          bVar7 = in_r1[1];
          bVar20 = false;
          if (*(int *)(param_1 + 0x2c) != 0) {
            bVar2 = **(byte **)(param_1 + 0x2c);
            *(int *)(param_1 + 0x2c) = *(int *)(param_1 + 0x2c) + 1;
            bVar20 = bVar2 == bVar7;
          }
          *puVar18 = bVar20;
          in_r1 = pbVar6;
        }
        goto LAB_000195e4;
      case 0x22:
        break;
      case 0x23:
        break;
      case 0x24:
        break;
      case 0x25:
        break;
      case 0x26:
        break;
      case 0x27:
        break;
      case 0x28:
        goto LAB_000195d0;
      case 0x29:
        goto LAB_00019834;
      case 0x2a:
        break;
      case 0x2b:
        break;
      case 0x2c:
        break;
      case 0x2d:
        break;
      case 0x2e:
        break;
      case 0x2f:
        break;
      case 0x30:
        break;
      case 0x31:
        break;
      case 0x32:
        break;
      case 0x33:
        break;
      case 0x34:
        break;
      case 0x35:
        break;
      case 0x36:
        break;
      case 0x37:
        break;
      case 0x38:
        break;
      case 0x39:
        break;
      case 0x3a:
        break;
      case 0x3b:
        break;
      case 0x3c:
        break;
      case 0x3d:
        break;
      case 0x3e:
        break;
      case 0x3f:
        break;
      case 0x40:
        break;
      case 0x41:
        break;
      case 0x42:
        goto LAB_000197e0;
      case 0x43:
        break;
      case 0x44:
        goto LAB_000197a8;
      case 0x45:
        goto LAB_00019760;
      case 0x46:
        goto LAB_0001971c;
      case 0x47:
        break;
      case 0x48:
        break;
      case 0x49:
        goto LAB_000196dc;
      case 0x4a:
        break;
      case 0x4b:
        break;
      case 0x4c:
        break;
      case 0x4d:
        break;
      case 0x4e:
        goto LAB_00019690;
      case 0x4f:
        break;
      case 0x50:
        break;
      case 0x51:
        break;
      case 0x52:
        break;
      case 0x53:
        goto LAB_00019638;
      case 0x54:
        goto LAB_000199bc;
      case 0x55:
        break;
      case 0x56:
        break;
      case 0x57:
        goto LAB_0001996c;
      case 0x58:
        goto LAB_000199f4;
      case 0x59:
        break;
      case 0x5a:
        break;
      case 0x5b:
        uVar11 = 1;
        goto LAB_000195e4;
      case 0x5c:
        break;
      case 0x5d:
        uVar11 = 0;
        bVar19 = true;
        goto LAB_000195e4;
      case 0x5e:
        break;
      case 0x5f:
        break;
      case 0x60:
        break;
      case 0x61:
        break;
      case 0x62:
LAB_000197e0:
        piVar9 = local_48 + 1;
        iVar10 = *local_48;
        local_48 = piVar9;
        if (!bVar19) goto LAB_000195e4;
        iVar3 = ParseHex((CFileParser *)param_1,&local_4c,bVar15);
        if (iVar3 == 0) goto LAB_00019714;
        if (local_4c < 0x100) {
          *(char *)(iVar10 + iVar14) = (char)local_4c;
          goto LAB_000195e4;
        }
LAB_00019828:
        uVar8 = 1;
        uVar12 = 0;
        goto LAB_00019a8c;
      case 99:
        break;
      case 100:
LAB_000197a8:
        piVar9 = local_48 + 1;
        iVar10 = *local_48;
        local_48 = piVar9;
        if (!bVar19) goto LAB_000195e4;
        iVar3 = ParseDec((CFileParser *)param_1,&local_4c);
joined_r0x00019a28:
        if (iVar3 != 0) {
          *(uint *)(iVar10 + iVar14 * 4) = local_4c;
          goto LAB_000195e4;
        }
        goto LAB_00019714;
      case 0x65:
LAB_00019760:
        bVar7 = in_r1[1];
        piVar9 = local_48 + 2;
        pcVar4 = (char *)*local_48;
        puVar1 = (uint *)(local_48 + 1);
        if ((bVar7 & 0xdf) == 0x5b) {
          bVar7 = in_r1[2];
        }
        local_48 = piVar9;
        if (!bVar19) goto LAB_000195e4;
        uVar12 = ParseExclude((CFileParser *)param_1,pcVar4,*puVar1,bVar7);
        uVar8 = (uVar12 ^ 1) & 0xff;
        goto LAB_00019a8c;
      case 0x66:
LAB_0001971c:
        piVar9 = local_48 + 1;
        iVar10 = *local_48;
        local_48 = piVar9;
        if (!bVar19) goto LAB_000195e4;
        iVar3 = ParseFloat((CFileParser *)param_1,&local_40);
        if (iVar3 != 0) {
          *(double *)(iVar10 + iVar14 * 8) = local_40;
          goto LAB_000195e4;
        }
        goto LAB_00019714;
      case 0x67:
        break;
      case 0x68:
        break;
      case 0x69:
LAB_000196dc:
        piVar9 = local_48 + 1;
        iVar10 = *local_48;
        local_48 = piVar9;
        if (!bVar19) goto LAB_000195e4;
        iVar3 = ParseNum((CFileParser *)param_1,&local_4c,bVar15);
        goto joined_r0x00019a28;
      case 0x6a:
        break;
      case 0x6b:
        break;
      case 0x6c:
        break;
      case 0x6d:
        break;
      case 0x6e:
LAB_00019690:
        puVar1 = (uint *)(local_48 + 1);
        piVar9 = local_48 + 2;
        pcVar4 = (char *)*local_48;
        local_48 = piVar9;
        if (!bVar19) goto LAB_000195e4;
        if (bVar15 != false) {
          pcVar4 = pcVar4 + *puVar1 * iVar14;
        }
        uVar12 = ParseName((CFileParser *)param_1,pcVar4,*puVar1,bVar15 != false);
        uVar8 = (uVar12 ^ 1) & 0xff;
        goto LAB_00019a8c;
      case 0x6f:
        break;
      case 0x70:
        break;
      case 0x71:
        break;
      case 0x72:
        break;
      case 0x73:
LAB_00019638:
        iVar10 = local_48[1];
        piVar9 = local_48 + 2;
        ppcVar5 = (char **)*local_48;
        local_48 = piVar9;
        if (!bVar19) goto LAB_000195e4;
        iVar3 = ParseToken((CFileParser *)param_1,ppcVar5,(char *)0x0,false,bVar15);
        *(int *)(iVar10 + iVar14 * 4) = iVar3;
        uVar12 = (uint)(iVar3 != -1);
        uVar8 = uVar12 ^ 1;
        goto LAB_00019a8c;
      case 0x74:
LAB_000199bc:
        puVar1 = (uint *)(local_48 + 1);
        piVar9 = local_48 + 2;
        pcVar4 = (char *)*local_48;
        local_48 = piVar9;
        if (!bVar19) goto LAB_000195e4;
        uVar12 = ParseText((CFileParser *)param_1,pcVar4,*puVar1);
        uVar8 = (uVar12 ^ 1) & 0xff;
        goto LAB_00019a8c;
      case 0x75:
        break;
      case 0x76:
        break;
      case 0x77:
LAB_0001996c:
        piVar9 = local_48 + 1;
        iVar10 = *local_48;
        local_48 = piVar9;
        if (!bVar19) goto LAB_000195e4;
        iVar3 = ParseHex((CFileParser *)param_1,&local_4c,bVar15);
        if (iVar3 != 0) {
          if (local_4c < 0x10000) {
            *(short *)(iVar10 + iVar14 * 2) = (short)local_4c;
            goto LAB_000195e4;
          }
          goto LAB_00019828;
        }
        goto LAB_00019714;
      case 0x78:
LAB_000199f4:
        piVar9 = local_48 + 1;
        iVar10 = *local_48;
        local_48 = piVar9;
        if (!bVar19) goto LAB_000195e4;
        iVar3 = ParseHex((CFileParser *)param_1,&local_4c,bVar15);
        goto joined_r0x00019a28;
      case 0x79:
        break;
      case 0x7a:
        break;
      case 0x7b:
LAB_000195d0:
        iVar14 = 0;
        bVar15 = true;
        local_44 = local_48;
        pbVar13 = in_r1;
        goto LAB_000195e4;
      case 0x7c:
        break;
      case 0x7d:
LAB_00019834:
        if (bVar15 != false) {
          iVar14 = iVar14 + 1;
        }
        piVar17 = local_48 + 1;
        piVar9 = (int *)*local_48;
        uVar8 = (uint)in_r1[1];
        local_48 = piVar17;
        if ((((uVar8 == 0) || (pcVar4 = strchr(param_1 + 4,uVar8), pcVar4 == (char *)0x0)) ||
            ((in_r1 = in_r1 + 1, *(int *)(param_1 + 0x2c) != 0 &&
             (bVar7 = **(byte **)(param_1 + 0x2c),
             *(int *)(param_1 + 0x2c) = *(int *)(param_1 + 0x2c) + 1, uVar8 == bVar7)))) &&
           ((iVar14 < *piVar9 && (bVar15 != false)))) {
          uVar16 = 1;
          local_48 = local_44;
          in_r1 = pbVar13;
        }
        else {
          *piVar9 = iVar14;
          iVar14 = 0;
          uVar16 = 0;
          bVar15 = false;
          bVar19 = true;
        }
        goto LAB_000195e4;
      }
      if ((bVar19) && (pcVar4 = strchr(param_1 + 4,uVar8), pcVar4 != (char *)0x0)) {
        if (*(int *)(param_1 + 0x2c) == 0) {
LAB_00019714:
          uVar12 = 0;
          uVar8 = 1;
        }
        else {
          bVar7 = **(byte **)(param_1 + 0x2c);
          *(int *)(param_1 + 0x2c) = *(int *)(param_1 + 0x2c) + 1;
          uVar12 = (uint)(bVar7 == uVar8);
          uVar8 = uVar12 ^ 1;
        }
LAB_00019a8c:
        if ((uVar8 & uVar11) == 0) {
          bVar19 = (uVar8 & uVar16) != 0;
          if (bVar19) {
            uVar12 = 1;
            bVar15 = false;
            uVar16 = uVar12;
          }
          bVar19 = !bVar19;
        }
        else {
          uVar12 = 1;
          bVar19 = false;
          uVar11 = uVar12;
        }
      }
      else {
LAB_000195e4:
        uVar12 = 1;
      }
    } while (((in_r1 + 1 != (byte *)0x0) && (uVar8 = (uint)in_r1[1], uVar8 != 0)) &&
            (in_r1 = in_r1 + 1, uVar12 != 0));
  }
  if (local_34 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar12);
  }
  return;
}



//==== __libc_csu_init @ 00019af8 size=92

/* WARNING: Removing unreachable block (ram,0x00019b24) */

void __libc_csu_init(EVP_PKEY_CTX *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 *puVar2;
  
  _init(param_1);
  puVar2 = (undefined4 *)0x238d8;
  iVar1 = 0;
  do {
    iVar1 = iVar1 + 1;
    puVar2 = puVar2 + 1;
    (*(code *)*puVar2)(param_1,param_2,param_3,(code *)*puVar2,param_4);
  } while (iVar1 != 1);
  return;
}



//==== __libc_csu_fini @ 00019b5c size=4

void __libc_csu_fini(void)

{
  return;
}



//==== _fini @ 00019b60 size=8

void _fini(void)

{
  return;
}



