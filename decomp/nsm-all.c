// decompiled from: NodeStateManager arch=ARM/little/32/v8
//==== _init @ 0000f7c8 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_00010a40();
  return iVar1;
}



//==== main @ 000103a0 size=1636

int main(void)

{
  int iVar1;
  ulong uVar2;
  undefined4 uVar3;
  char *pcVar4;
  undefined1 auStack_830 [2076];
  
  g_type_init();
  dlt_check_library_version(&DAT_00025f58,&DAT_00025fd4);
  dlt_register_app("NSM","Node State Manager");
  dlt_register_context(nsm_main_dlt_ctx,&DAT_00025f70,"Context for the NSM");
  dlt_register_context(nsm_nsma_dlt_ctx,&DAT_00025f88,"Context for the NSMA");
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"NSM: NodeStateManager started.");
    dlt_user_log_write_string(auStack_830,"Version:");
    dlt_user_log_write_string(auStack_830,&DAT_00025fd0);
    dlt_user_log_write_finish(auStack_830);
  }
  iVar1 = nsm_lc_init();
  if (iVar1 == 1) {
    iVar1 = nsm_nsmc_load_machine();
    if (iVar1 == 1) {
      nsm_session_init();
      nsm_states_init();
      DAT_00030ec0 = g_main_loop_new(0,0);
      nsm_main_consumer_obj = node_state_consumer_skeleton_new();
      nsm_main_lc_control_obj = node_state_lifecycle_control_skeleton_new();
      node_state_consumer_set_boot_mode(nsm_main_consumer_obj,0);
      node_state_consumer_set_restart_reason(nsm_main_consumer_obj,0);
      node_state_consumer_set_shutdown_reason(nsm_main_consumer_obj,0);
      node_state_consumer_set_wake_up_reason(nsm_main_consumer_obj,1);
      g_signal_connect_data
                (nsm_main_consumer_obj,"handle-get-interface-version",&LAB_0001ae48,0,0,0);
      nsm_states_connect_signals(nsm_main_lc_control_obj,nsm_main_consumer_obj);
      nsm_nsmc_connect_signals(nsm_main_lc_control_obj,nsm_main_consumer_obj);
      nsm_session_connect_signals(nsm_main_consumer_obj);
      nsm_app_status_connect_signals(nsm_main_lc_control_obj,nsm_main_consumer_obj);
      iVar1 = nsm_nsmc_init_machine();
      if (iVar1 == 1) {
        pcVar4 = (char *)g_getenv("WATCHDOG_USEC");
        if (pcVar4 == (char *)0x0) {
          if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
             (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
            dlt_user_log_write_string(auStack_830,"NSM: Daemon not observed by wdog");
            dlt_user_log_write_finish(auStack_830);
          }
        }
        else {
          uVar2 = strtoul(pcVar4,(char **)0x0,10);
          if (uVar2 < 1000000) {
            if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
               (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar1)) {
              dlt_user_log_write_string(auStack_830,"NSM: Error. Invalid wdog config.");
              dlt_user_log_write_string(auStack_830,"WATCHDOG_USEC:");
              dlt_user_log_write_string(auStack_830,pcVar4);
              dlt_user_log_write_finish(auStack_830);
            }
          }
          else {
            uVar3 = FUN_00023348(uVar2,2000);
            g_timeout_add(uVar3,FUN_0001b058,0);
            if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
               (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
              dlt_user_log_write_string(auStack_830,"NSM: Started wdog timer.");
              dlt_user_log_write_string(auStack_830,"Interval [ms]:");
              dlt_user_log_write_uint(auStack_830,uVar3);
              dlt_user_log_write_finish(auStack_830);
            }
          }
        }
        DAT_00030ed0 = g_bus_own_name(1,"org.genivi.NodeStateManager",0,FUN_0001ac50,FUN_0001afd0,
                                      &DAT_0001ab80,0,0);
        g_unix_signal_add(0xf,FUN_0001af54,0);
        g_unix_signal_add(2,&DAT_0001aaf4,0);
        g_main_loop_run(DAT_00030ec0);
        if (DAT_00030dc8 == 0) {
          if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
             (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
            pcVar4 = "NSM: Successfully canceled event loop.";
LAB_000108e0:
            dlt_user_log_write_string(auStack_830,pcVar4);
            dlt_user_log_write_string(auStack_830,"Shutting down NodeStateManager.");
            dlt_user_log_write_finish(auStack_830);
          }
        }
        else if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
                (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
          pcVar4 = "NSM: Error in event loop.";
          goto LAB_000108e0;
        }
        FUN_0001ae60();
      }
      else {
        FUN_0001ae60();
        if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
           (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_830,"NSM: Error. Failed to initialize the NSMC.");
          dlt_user_log_write_finish(auStack_830);
        }
      }
      nsm_states_deinit();
      nsm_session_deinit();
      nsm_app_status_deinit();
      nsm_data_deinit();
      nsm_lc_deinit();
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"NSM:nsm_main_deinit finished");
        dlt_user_log_write_finish(auStack_830);
      }
      nsm_nsmc_unload_machine();
      goto LAB_0001048c;
    }
    if (nsm_main_dlt_ctx._8_4_ == 0) goto LAB_000104a4;
    if ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_) {
      iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2);
      if (0 < iVar1) {
        pcVar4 = "NSM: Failed load machine.";
        goto LAB_00010478;
      }
      goto LAB_0001048c;
    }
  }
  else {
    if (nsm_main_dlt_ctx._8_4_ == 0) goto LAB_000104a4;
    if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02') goto LAB_00010498;
    iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2);
    if (0 < iVar1) {
      pcVar4 = "NSM: Failed to load the Lifecycle client subsystem.";
LAB_00010478:
      dlt_user_log_write_string(auStack_830,pcVar4);
      dlt_user_log_write_finish(auStack_830);
    }
LAB_0001048c:
    if (nsm_main_dlt_ctx._8_4_ == 0) goto LAB_000104a4;
  }
LAB_00010498:
  if (('\x03' < *(char *)nsm_main_dlt_ctx._8_4_) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"NSM: NodeStateManager stopped.");
    dlt_user_log_write_finish(auStack_830);
  }
LAB_000104a4:
  dlt_unregister_context(nsm_nsma_dlt_ctx);
  dlt_unregister_context(nsm_main_dlt_ctx);
  dlt_unregister_app();
  return DAT_00030dc8;
}



//==== _start @ 00010a04 size=48

void processEntry _start(undefined4 param_1,undefined4 param_2,undefined1 param_3)

{
  __libc_start_main(main,param_2,&param_3,__libc_csu_init,__libc_csu_fini,param_1);
                    /* WARNING: Subroutine does not return */
  abort();
}



//==== FUN_00010a40 @ 00010a40 size=40

/* WARNING: Removing unreachable block (ram,0x00010a54) */

void FUN_00010a40(void)

{
  __gmon_start__();
  return;
}



//==== FUN_00010a64 @ 00010a64 size=52

/* WARNING: Removing unreachable block (ram,0x00010a90) */
/* WARNING: Removing unreachable block (ram,0x00010a80) */

void FUN_00010a64(void)

{
  return;
}



//==== _FINI_0 @ 00010adc size=40

void _FINI_0(void)

{
  if (DAT_00030e2c == '\0') {
    FUN_00010a64();
    DAT_00030e2c = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 00010b04 size=116

/* WARNING: Removing unreachable block (ram,0x00010ac4) */
/* WARNING: Removing unreachable block (ram,0x00010ad0) */
/* WARNING: Removing unreachable block (ram,0x00010b2c) */
/* WARNING: Removing unreachable block (ram,0x00010ad4) */

void _INIT_0(void)

{
  return;
}



//==== nsm_data_init @ 00010b38 size=668

void nsm_data_init(void)

{
  char *pcVar1;
  __pid_t _Var2;
  int iVar3;
  size_t sVar4;
  int iVar5;
  int iVar6;
  char *local_82c;
  undefined1 auStack_828 [2072];
  
  if (DAT_00030e30 != (char *)0x0) {
    return;
  }
  local_82c = DAT_00030e30;
  _Var2 = getpid();
  iVar3 = sd_pid_get_unit(_Var2,&local_82c);
  if (iVar3 < 0) {
    if (nsm_main_dlt_ctx._8_4_ == 0) {
      DAT_00030e30 = (char *)0x1;
      return;
    }
    if (('\x01' < *(char *)nsm_main_dlt_ctx._8_4_) &&
       (iVar5 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar5)) {
      dlt_user_log_write_string(auStack_828,"NSM: Failed to retrieve systemd unit name.");
      dlt_user_log_write_string(auStack_828,"Error: Systemd returned invalid.");
      dlt_user_log_write_string(auStack_828,"Sd return:");
      dlt_user_log_write_int(auStack_828,iVar3);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    iVar3 = g_str_has_suffix(local_82c,".service");
    pcVar1 = local_82c;
    if (iVar3 == 0) {
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_828,"NSM: Failed to retrieve systemd unit name.");
        dlt_user_log_write_string(auStack_828,"Error: Did not receive a valid service name.");
        dlt_user_log_write_string(auStack_828,"Sd unit:");
        dlt_user_log_write_string(auStack_828,local_82c);
        dlt_user_log_write_finish(auStack_828);
      }
      free(local_82c);
    }
    else {
      sVar4 = strlen(local_82c);
      iVar3 = g_strndup(pcVar1,sVar4 - 8);
      free(local_82c);
      if (iVar3 != 0) {
        iVar5 = pclInitLibrary(iVar3,0);
        if ((((iVar5 < 0) && (nsm_main_dlt_ctx._8_4_ != 0)) &&
            ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
           (iVar6 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,3), 0 < iVar6)) {
          dlt_user_log_write_string(auStack_828,"NSM: Failed to initialize PCL.");
          dlt_user_log_write_string(auStack_828,"Error: Unexpected PCL return.");
          dlt_user_log_write_string(auStack_828,"Return:");
          dlt_user_log_write_int(auStack_828,iVar5);
          dlt_user_log_write_finish(auStack_828);
        }
        g_free(iVar3);
        DAT_00030e30 = (char *)0x1;
        return;
      }
    }
  }
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,3), 0 < iVar3)) {
    dlt_user_log_write_string(auStack_828,"NSM: PCL could not be initialized.");
    dlt_user_log_write_string(auStack_828,"Error: Systemd service name could not be determined.");
    dlt_user_log_write_finish(auStack_828);
  }
  DAT_00030e30 = (char *)0x1;
  return;
}



//==== nsm_data_deinit @ 00010dd4 size=180

void nsm_data_deinit(void)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_820 [2072];
  
  if ((((DAT_00030e30 == 1) && (iVar1 = pclDeinitLibrary(), iVar1 < 0)) &&
      (nsm_main_dlt_ctx._8_4_ != 0)) &&
     (('\x02' < *(char *)nsm_main_dlt_ctx._8_4_ &&
      (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,3), 0 < iVar2)))) {
    dlt_user_log_write_string(auStack_820,"NSM: Failed to deinitialize PCL.");
    dlt_user_log_write_string(auStack_820,"Error: Unexpected PCL return.");
    dlt_user_log_write_string(auStack_820,"Return:");
    dlt_user_log_write_int(auStack_820,iVar1);
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== FUN_00010f4c @ 00010f4c size=76

undefined4 FUN_00010f4c(undefined4 *param_1)

{
  undefined4 uVar1;
  
  param_1[1] = 0;
  nsm_lc_client_unregister(*param_1,0xffffffff,0);
  uVar1 = *param_1;
  *param_1 = 0;
  g_hash_table_remove(DAT_00030e34,uVar1);
  g_free(uVar1);
  return 0;
}



//==== FUN_00010f98 @ 00010f98 size=720

undefined4 FUN_00010f98(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  undefined1 local_844 [4];
  undefined1 auStack_840 [2076];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x04' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,5), 0 < iVar3)) {
    dlt_user_log_write_string(auStack_840,"nsm-lc-client-dbus.c:309");
    dlt_user_log_write_finish(auStack_840);
  }
  puVar2 = (undefined4 *)g_hash_table_lookup(DAT_00030e34,param_3);
  if (puVar2 == (undefined4 *)0x0) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,2), 0 < iVar3)) {
      dlt_user_log_write_string
                (auStack_840,"NSM: LC: CLIENT: DBUS: UnregisterShutdownClient failed.");
      dlt_user_log_write_string(auStack_840,"Error:");
      dlt_user_log_write_string(auStack_840,"Failed to unregister client.");
      dlt_user_log_write_string(auStack_840,"Reason:");
      dlt_user_log_write_int(auStack_840,2);
      dlt_user_log_write_finish(auStack_840);
    }
    iVar3 = 2;
  }
  else {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_840,"NSM: Unregistered lifecycle consumer for modes:");
      dlt_user_log_write_uint(auStack_840,param_4);
      dlt_user_log_write_finish(auStack_840);
    }
    iVar3 = nsm_lc_client_unregister(param_3,param_4,local_844);
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_840,"NSM: Unregistered lifecycle consumer for mode(s).");
      dlt_user_log_write_string(auStack_840,"Client ID:");
      dlt_user_log_write_string(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,"New mode:");
      dlt_user_log_write_uint(auStack_840,0);
      dlt_user_log_write_finish(auStack_840);
    }
    uVar1 = DAT_00030e34;
    if (iVar3 == 1) {
      uVar5 = *puVar2;
      *puVar2 = 0;
      g_hash_table_remove(uVar1,uVar5);
      g_free(uVar5);
    }
  }
  nsm_shutdown_complete_un_register_shutdown_client(param_1,param_2,iVar3);
  if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x05')) ||
     (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,5), iVar3 < 1)) {
    return 1;
  }
  dlt_user_log_write_string(auStack_840,"nsm-lc-client-dbus.c:350");
  dlt_user_log_write_finish(auStack_840);
  return 1;
}



//==== FUN_00011268 @ 00011268 size=700

undefined4
FUN_00011268(undefined4 param_1,undefined4 param_2,char *param_3,undefined4 param_4,
            undefined4 param_5)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  undefined4 *puVar4;
  int iVar5;
  undefined4 uVar6;
  char *pcVar7;
  undefined1 auStack_840 [2076];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x04' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,5), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_840,"nsm-lc-client-dbus.c:197");
    dlt_user_log_write_finish(auStack_840);
  }
  iVar1 = strcmp(param_3,"default");
  if (iVar1 == 0) {
    if (nsm_main_dlt_ctx._8_4_ == 0) {
      iVar1 = 5;
      pcVar7 = "";
    }
    else if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02') {
      iVar1 = 5;
      pcVar7 = "";
    }
    else {
      dlt_log_string(nsm_main_dlt_ctx,2,
                     "NSM: Failed to register client: New IF clients are not allowed to register to the default group"
                    );
      pcVar7 = "";
      iVar1 = 5;
    }
  }
  else {
    uVar2 = g_dbus_method_invocation_get_sender(param_2);
    uVar3 = nsm_lc_client_dbus_common_get_app(DAT_00030e38,uVar2);
    puVar4 = (undefined4 *)g_malloc(8);
    *puVar4 = 0;
    puVar4[1] = 0;
    iVar1 = nsm_lc_client_register(param_3,param_5,param_4,uVar3,puVar4);
    if (iVar1 == 1) {
      nsm_lc_dbus_client_common_add_bus_watch(DAT_00030e38,uVar2,FUN_00010f4c,puVar4,puVar4 + 1);
      uVar2 = DAT_00030e34;
      uVar6 = g_strdup(*puVar4);
      g_hash_table_insert(uVar2,uVar6,puVar4);
      pcVar7 = (char *)*puVar4;
    }
    else {
      g_free(puVar4);
      if ((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02')) {
        pcVar7 = "";
      }
      else {
        iVar5 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,2);
        if (0 < iVar5) {
          dlt_user_log_write_string(auStack_840,"NSM: Failed to register client.");
          dlt_user_log_write_string(auStack_840,"Error: Group rejected client");
          dlt_user_log_write_string(auStack_840,"Reason:");
          dlt_user_log_write_int(auStack_840,iVar1);
          dlt_user_log_write_finish(auStack_840);
        }
        pcVar7 = "";
      }
    }
    g_free(uVar3);
  }
  nsm_shutdown_complete_register_shutdown_client(param_1,param_2,pcVar7,iVar1);
  if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x05')) ||
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,5), iVar1 < 1)) {
    return 1;
  }
  dlt_user_log_write_string(auStack_840,"nsm-lc-client-dbus.c:246");
  dlt_user_log_write_finish(auStack_840);
  return 1;
}



//==== FUN_00011524 @ 00011524 size=248

undefined4 FUN_00011524(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 auStack_830 [2072];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x04' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,5), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"nsm-lc-client-dbus.c:274");
    dlt_user_log_write_finish(auStack_830);
  }
  uVar1 = nsm_lc_client_complete(param_3,param_4);
  nsm_shutdown_complete_lifecycle_request_complete(param_1,param_2,uVar1);
  if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x05')) ||
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,5), iVar2 < 1)) {
    return 1;
  }
  dlt_user_log_write_string(auStack_830,"nsm-lc-client-dbus.c:279");
  dlt_user_log_write_finish(auStack_830);
  return 1;
}



//==== nsm_lc_client_dbus_init @ 0001161c size=172

undefined4 nsm_lc_client_dbus_init(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"NSM: LC: CLIENT: DBUS: Initializing dbus binding.");
    dlt_user_log_write_finish(auStack_820);
  }
  DAT_00030e3c = 0;
  DAT_00030e38 = 0;
  DAT_00030e34 = 0;
  DAT_00030e34 = g_hash_table_new_full(g_str_hash,g_str_equal,0xf800,&LAB_00010e88);
  return 1;
}



//==== nsm_lc_client_dbus_export_if @ 000116c8 size=468

/* WARNING: Removing unreachable block (ram,0x0001182c) */
/* WARNING: Removing unreachable block (ram,0x00011850) */

undefined4 nsm_lc_client_dbus_export_if(undefined4 param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  undefined1 local_834 [4];
  undefined1 auStack_830 [2076];
  
  DAT_00030e38 = param_1;
  g_object_ref();
  DAT_00030e3c = nsm_shutdown_skeleton_new();
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar3)) {
    dlt_user_log_write_string(auStack_830,"NSM: LC: CLient: DBUS: Exporting Shutdown interface.");
    dlt_user_log_write_finish(auStack_830);
  }
  g_signal_connect_data(DAT_00030e3c,"handle-register-shutdown-client",FUN_00011268,0,0,0);
  g_signal_connect_data(DAT_00030e3c,"handle-lifecycle-request-complete",FUN_00011524,0,0,0);
  g_signal_connect_data(DAT_00030e3c,"handle-un-register-shutdown-client",FUN_00010f98,0,0,0);
  uVar2 = DAT_00030e3c;
  uVar1 = g_dbus_interface_skeleton_get_type();
  uVar2 = g_type_check_instance_cast(uVar2,uVar1);
  iVar3 = g_dbus_interface_skeleton_export
                    (uVar2,DAT_00030e38,"/org/genivi/NodeStateManager/Shutdown",local_834);
  uVar2 = 1;
  if (iVar3 != 1) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_830,"NSM: nsm_lc_client_dbus_export_if failed");
      dlt_user_log_write_string(auStack_830,"Error: Export of nsm_lc_client_dbus_skeleton failed.");
      dlt_user_log_write_string(auStack_830,"Reason:");
      dlt_user_log_write_string(auStack_830,"unknown");
      dlt_user_log_write_finish(auStack_830);
    }
    uVar2 = 3;
  }
  return uVar2;
}



//==== nsm_lc_client_dbus_send_signal @ 0001189c size=36

undefined4
nsm_lc_client_dbus_send_signal
          (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  nsm_shutdown_emit_lifecycle_request(DAT_00030e3c,param_1,param_2,&DAT_00030e34,param_4);
  return 1;
}



//==== nsm_lc_client_dbus_deinit @ 000118c0 size=244

undefined4 nsm_lc_client_dbus_deinit(void)

{
  int iVar1;
  undefined1 *puVar2;
  undefined4 uVar3;
  undefined1 auStack_828 [2076];
  
  puVar2 = nsm_main_dlt_ctx;
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (puVar2 = (undefined1 *)dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4),
     0 < (int)puVar2)) {
    dlt_user_log_write_string(auStack_828,"NSM: LC: CLIENT: DBUS: Deinitializing dbus binding.");
    puVar2 = (undefined1 *)dlt_user_log_write_finish(auStack_828);
  }
  iVar1 = DAT_00030e3c;
  if (DAT_00030e3c != 0) {
    if (DAT_00030e38 != 0) {
      uVar3 = g_dbus_interface_skeleton_get_type(puVar2);
      g_type_check_instance_cast(iVar1,uVar3);
      g_dbus_interface_skeleton_unexport();
    }
    g_object_unref(DAT_00030e3c);
    DAT_00030e3c = 0;
  }
  if (DAT_00030e38 != 0) {
    g_object_unref();
    DAT_00030e38 = 0;
  }
  if (DAT_00030e34 != 0) {
    g_hash_table_destroy();
    DAT_00030e34 = 0;
  }
  return 1;
}



//==== FUN_000119b4 @ 000119b4 size=76

void FUN_000119b4(undefined4 *param_1)

{
  if (param_1[1] != 0) {
    nsm_lc_group_remove_client();
  }
  if (param_1[7] != 0) {
    g_source_remove();
    param_1[7] = 0;
  }
  g_free(*param_1);
  g_free(param_1[6]);
  g_free(param_1);
  return;
}



//==== FUN_00011a6c @ 00011a6c size=224

void FUN_00011a6c(undefined4 *param_1,uint *param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_820 [2064];
  undefined4 uStack_10;
  
  param_1[3] = *param_2;
  param_1[4] = param_1[4] & ~*param_2;
  uStack_10 = param_4;
  uVar2 = g_timeout_add(param_1[5],&LAB_00012454,param_1);
  param_1[7] = uVar2;
  nsm_lc_client_dbus_send_signal(*param_1,*param_2);
  if (nsm_main_dlt_ctx._8_4_ == 0) {
    return;
  }
  if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x04') {
    return;
  }
  iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4,uStack_10);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"NSM: LC: CLIENT: Lifecycle timeout started.");
    dlt_user_log_write_string(auStack_820,&DAT_00023b64);
    dlt_user_log_write_string(auStack_820,param_1[6]);
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== nsm_lc_client_init @ 00011ae0 size=72

undefined4 nsm_lc_client_init(void)

{
  undefined4 in_r3;
  
  DAT_00030e40 = g_hash_table_new_full(g_str_hash,g_str_equal,0xf800,FUN_000119b4,in_r3);
  nsm_lc_client_dbus_common_init();
  nsm_lc_client_dbus_init();
  nsm_lc_client_dbus_old_init();
  return 1;
}



//==== nsm_lc_client_register @ 00011b28 size=476

int nsm_lc_client_register
              (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
              undefined4 *param_5)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  char *pcVar6;
  undefined1 auStack_830 [2072];
  
  puVar1 = (undefined4 *)g_malloc(0x20);
  puVar1[1] = 0;
  uVar2 = g_strdup(param_4);
  puVar1[5] = param_2;
  puVar1[7] = 0;
  puVar1[2] = param_3;
  puVar1[3] = 0;
  puVar1[4] = 0;
  puVar1[6] = uVar2;
  uVar2 = g_strdup_printf("/%s/%p/",param_1,puVar1);
  *puVar1 = uVar2;
  iVar3 = nsm_lc_group_add_client(param_1,puVar1);
  if (iVar3 == 1) {
    uVar5 = g_strdup(*puVar1);
    uVar2 = DAT_00030e40;
    *param_5 = uVar5;
    uVar5 = g_strdup(*puVar1);
    g_hash_table_insert(uVar2,uVar5,puVar1);
    if (nsm_main_dlt_ctx._8_4_ == 0) {
      return 1;
    }
    if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x04') {
      return 1;
    }
    iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4);
    if (iVar4 < 1) {
      return 1;
    }
    pcVar6 = "NSM: Registered new lifecycle consumer.";
  }
  else {
    FUN_000119b4(puVar1);
    if (nsm_main_dlt_ctx._8_4_ == 0) {
      return iVar3;
    }
    if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02') {
      return iVar3;
    }
    iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2);
    if (iVar4 < 1) {
      return iVar3;
    }
    dlt_user_log_write_string(auStack_830,"NSM: Failed to register new lifecycle consumer.");
    pcVar6 = "Error: Could not register for group.";
  }
  dlt_user_log_write_string(auStack_830,pcVar6);
  dlt_user_log_write_string(auStack_830,"Group:");
  dlt_user_log_write_string(auStack_830,param_1);
  dlt_user_log_write_string(auStack_830,&DAT_00023b64);
  dlt_user_log_write_string(auStack_830,puVar1[6]);
  dlt_user_log_write_string(auStack_830,"Mode:");
  dlt_user_log_write_uint(auStack_830,puVar1[2]);
  dlt_user_log_write_string(auStack_830,"Timeout:");
  dlt_user_log_write_uint(auStack_830,puVar1[5]);
  dlt_user_log_write_finish(auStack_830);
  return iVar3;
}



//==== nsm_lc_client_broadcast @ 00011d04 size=176

undefined4 nsm_lc_client_broadcast(undefined4 *param_1)

{
  int iVar1;
  undefined1 local_82c [4];
  undefined1 auStack_828 [2076];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"NSM: Shutting down group.");
    dlt_user_log_write_string(auStack_828,"Group:");
    dlt_user_log_write_string(auStack_828,*param_1);
    dlt_user_log_write_finish(auStack_828);
  }
  g_list_foreach(param_1[0xb],FUN_00011a6c,local_82c);
  return 1;
}



//==== nsm_lc_client_send @ 00011db4 size=312

undefined4 nsm_lc_client_send(undefined4 *param_1,uint param_2)

{
  int iVar1;
  uint local_824;
  undefined1 auStack_820 [2072];
  
  local_824 = param_2;
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"NSM: Calling Lifecycle client.");
    dlt_user_log_write_string(auStack_820,"Group:");
    dlt_user_log_write_string(auStack_820,*(undefined4 *)param_1[1]);
    dlt_user_log_write_string(auStack_820,&DAT_00023b64);
    dlt_user_log_write_string(auStack_820,param_1[6]);
    dlt_user_log_write_string(auStack_820,"Mode:");
    dlt_user_log_write_uint(auStack_820,param_1[2]);
    dlt_user_log_write_string(auStack_820,"Timeout:");
    dlt_user_log_write_uint(auStack_820,param_1[5]);
    dlt_user_log_write_finish(auStack_820);
  }
  iVar1 = g_strcmp0(*(undefined4 *)param_1[1],"default");
  if (iVar1 == 0) {
    param_1[3] = local_824;
    param_1[4] = param_1[4] & ~local_824;
    nsm_lc_client_old_dbus_call(*param_1,param_1[5]);
    return 1;
  }
  FUN_00011a6c(param_1,&local_824);
  return 1;
}



//==== nsm_lc_client_set_mode @ 00011eec size=144

undefined4 nsm_lc_client_set_mode(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  undefined1 auStack_828 [2076];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"NSM: LC: CLIENT: nsm_lc_client_set_mode called.");
    dlt_user_log_write_finish(auStack_828);
  }
  iVar1 = g_hash_table_lookup(DAT_00030e40,param_1);
  *(undefined4 *)(iVar1 + 8) = param_2;
  return 1;
}



//==== nsm_lc_client_set_mode_and_timeout @ 00011f7c size=260

undefined4
nsm_lc_client_set_mode_and_timeout(undefined4 param_1,uint param_2,undefined4 param_3,uint *param_4)

{
  undefined4 uVar1;
  int iVar2;
  bool bVar3;
  undefined1 auStack_830 [2072];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x04' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,5), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"nsm-lc-client.c:382");
    dlt_user_log_write_finish(auStack_830);
  }
  iVar2 = g_hash_table_lookup(DAT_00030e40,param_1);
  uVar1 = nsm_main_dlt_ctx._8_4_;
  bVar3 = nsm_main_dlt_ctx._8_4_ == 0;
  *(undefined4 *)(iVar2 + 0x14) = param_3;
  param_2 = param_2 | *(uint *)(iVar2 + 8);
  *(uint *)(iVar2 + 8) = param_2;
  *param_4 = param_2;
  if (((bVar3) || (*(char *)uVar1 < '\x05')) ||
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,5), iVar2 < 1)) {
    return 1;
  }
  dlt_user_log_write_string(auStack_830,"nsm-lc-client.c:389");
  dlt_user_log_write_finish(auStack_830);
  return 1;
}



//==== nsm_lc_client_complete @ 00012080 size=980

int nsm_lc_client_complete(undefined4 param_1,int param_2)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  undefined1 auStack_830 [2076];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x04' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,5), 0 < iVar4)) {
    dlt_user_log_write_string(auStack_830,"nsm-lc-client.c:415");
    dlt_user_log_write_finish(auStack_830);
  }
  puVar2 = (undefined4 *)g_hash_table_lookup(DAT_00030e40,param_1);
  uVar1 = nsm_main_dlt_ctx._8_4_;
  if (puVar2 == (undefined4 *)0x0) {
    if ((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02')) {
      return 5;
    }
    iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_830,"NSM: LC: CLIENT: nsm_lc_client_complete failed.");
      dlt_user_log_write_string(auStack_830,"Error:");
      dlt_user_log_write_string(auStack_830,"Unknown client.");
      dlt_user_log_write_string(auStack_830,"Client ID:");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    uVar5 = puVar2[3];
    if (uVar5 != 0) {
      puVar2[3] = 0;
      puVar2[4] = puVar2[4] | uVar5;
      if (param_2 == 1) {
        if (((uVar1 != 0) && ('\x03' < *(char *)uVar1)) &&
           (iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar4)) {
          dlt_user_log_write_string(auStack_830,"NSM: Successfully called lifecycle client.");
          goto LAB_000122bc;
        }
      }
      else if (((uVar1 != 0) && ('\x02' < *(char *)uVar1)) &&
              (iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,3), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_830,"NSM: Failed to call lifecycle client.");
        dlt_user_log_write_string(auStack_830,"Return Value:");
        dlt_user_log_write_int(auStack_830,param_2);
LAB_000122bc:
        dlt_user_log_write_string(auStack_830,&DAT_00023b64);
        dlt_user_log_write_string(auStack_830,puVar2[6]);
        dlt_user_log_write_string(auStack_830,&DAT_00023cdc);
        dlt_user_log_write_string(auStack_830,*puVar2);
        dlt_user_log_write_finish(auStack_830);
      }
      if (puVar2[7] != 0) {
        g_source_remove();
        puVar2[7] = 0;
      }
      iVar4 = nsm_lc_group_complete_client(puVar2);
      if (iVar4 != 1) {
        if (nsm_main_dlt_ctx._8_4_ == 0) {
          return iVar4;
        }
        if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02') {
          return iVar4;
        }
        iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_830,"NSM: LC: CLIENT: nsm_lc_client_complete failed.");
          dlt_user_log_write_string(auStack_830,"Error:");
          dlt_user_log_write_string(auStack_830,"Notify client group failed.");
          dlt_user_log_write_string(auStack_830,"Reason:");
          dlt_user_log_write_int(auStack_830,iVar4);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      goto LAB_000121e4;
    }
    if (nsm_main_dlt_ctx._8_4_ == 0) {
      return 5;
    }
    if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x04') {
      return 5;
    }
    iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_830,"NSM: Unexpected client completion.");
      dlt_user_log_write_string(auStack_830,&DAT_00023b64);
      dlt_user_log_write_string(auStack_830,puVar2[6]);
      dlt_user_log_write_string(auStack_830,&DAT_00023cdc);
      dlt_user_log_write_string(auStack_830,*puVar2);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  iVar4 = 5;
LAB_000121e4:
  if (nsm_main_dlt_ctx._8_4_ == 0) {
    return iVar4;
  }
  if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x05') {
    return iVar4;
  }
  iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,5);
  if (iVar3 < 1) {
    return iVar4;
  }
  dlt_user_log_write_string(auStack_830,"nsm-lc-client.c:479");
  dlt_user_log_write_finish(auStack_830);
  return iVar4;
}



//==== nsm_lc_client_unregister @ 00012478 size=460

undefined4 nsm_lc_client_unregister(undefined4 param_1,uint param_2,uint *param_3)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  undefined1 auStack_830 [2072];
  
  iVar1 = g_hash_table_lookup(DAT_00030e40,param_1);
  if (iVar1 == 0) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"NSM: LC: CLIENT: nsm_lc_client_unregister failed.");
      dlt_user_log_write_string(auStack_830,"Error:");
      dlt_user_log_write_string(auStack_830,"Unknown client.");
      dlt_user_log_write_string(auStack_830,"Client ID:");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_finish(auStack_830);
    }
    return 5;
  }
  uVar3 = *(uint *)(iVar1 + 8) & ~param_2;
  *(uint *)(iVar1 + 8) = uVar3;
  if (param_3 != (uint *)0x0) {
    *param_3 = uVar3;
  }
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"NSM: Unregistered lifecycle consumer for mode(s).");
    dlt_user_log_write_string(auStack_830,&DAT_00023b64);
    dlt_user_log_write_string(auStack_830,*(undefined4 *)(iVar1 + 0x18));
    dlt_user_log_write_string(auStack_830,"Group:");
    dlt_user_log_write_string(auStack_830,**(undefined4 **)(iVar1 + 4));
    dlt_user_log_write_string(auStack_830,"New mode:");
    dlt_user_log_write_uint(auStack_830,*(undefined4 *)(iVar1 + 8));
    dlt_user_log_write_finish(auStack_830);
  }
  if (*(int *)(iVar1 + 8) == 0) {
    nsm_lc_group_remove_client(iVar1);
    *(undefined4 *)(iVar1 + 4) = 0;
    g_hash_table_remove(DAT_00030e40,param_1);
    return 1;
  }
  return 1;
}



//==== nsm_lc_client_deinit @ 00012644 size=48

undefined4 nsm_lc_client_deinit(void)

{
  nsm_lc_client_old_dbus_deinit();
  nsm_lc_client_dbus_deinit();
  nsm_lc_client_dbus_common_deinit();
  g_hash_table_destroy(DAT_00030e40);
  DAT_00030e40 = 0;
  return 1;
}



//==== FUN_00012674 @ 00012674 size=456

void FUN_00012674(int *param_1)

{
  int iVar1;
  undefined1 auStack_828 [2076];
  
  if (param_1 == (int *)0x0) {
    if ((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x04'))
    goto LAB_000126a8;
    iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_828,"NSM: The list is empty, data gpoiner parameter is NULL");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"NSM: Destroying watched bus.");
    dlt_user_log_write_string(auStack_828,&DAT_00023e38);
    dlt_user_log_write_string(auStack_828,param_1[1]);
    dlt_user_log_write_finish(auStack_828);
  }
LAB_000126a8:
  iVar1 = *param_1;
  if (iVar1 != 0) {
    if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
      iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"Watch:");
        dlt_user_log_write_uint(auStack_828,*param_1);
        dlt_user_log_write_finish(auStack_828);
      }
      iVar1 = *param_1;
    }
    g_bus_unwatch_name(iVar1);
  }
  g_free(param_1[1]);
  if (param_1[2] == 0) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_828,"First g_free function: The parameter: bus->client_list is empty");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    g_list_free_full(param_1[2],0xf800);
  }
  g_free(param_1);
  return;
}



//==== nsm_lc_client_dbus_common_init @ 00012968 size=156

undefined4 nsm_lc_client_dbus_common_init(void)

{
  int iVar1;
  undefined1 auStack_820 [2076];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"NSM: Initializing common dbus functions");
    dlt_user_log_write_finish(auStack_820);
  }
  DAT_00030e44 = g_hash_table_new_full(g_str_hash,g_str_equal,0xf800,FUN_00012674);
  return 1;
}



//==== nsm_lc_client_dbus_common_get_app @ 00012a04 size=608

undefined4 nsm_lc_client_dbus_common_get_app(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 uVar3;
  int local_848;
  undefined4 local_844;
  undefined1 auStack_840 [24];
  undefined1 auStack_828 [2072];
  
  local_848 = 0;
  local_844 = 0;
  uVar1 = g_variant_new(&DAT_00023ee0);
  uVar1 = g_dbus_connection_call_sync
                    (param_1,"org.freedesktop.DBus","/org/freedesktop/DBus","org.freedesktop.DBus",
                     "GetConnectionUnixProcessID",uVar1,&DAT_00023f30,0,500,0,&local_848);
  if (local_848 == 0) {
    g_variant_get(uVar1,&DAT_00023f30,&local_844);
    g_snprintf(auStack_840,0x15,"/proc/%d/exe",local_844);
    uVar3 = g_file_read_link(auStack_840,&local_848);
    g_variant_unref(uVar1);
    if (local_848 == 0) {
      return uVar3;
    }
    uVar1 = g_strdup("Unknown");
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,3), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_828,"NSM: Failed to get app name.");
      dlt_user_log_write_string(auStack_828,"Error:");
      dlt_user_log_write_string(auStack_828,"Failed to read app file link.");
      dlt_user_log_write_string(auStack_828,"Reason:");
      dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_848 + 8));
      dlt_user_log_write_string(auStack_828,"Proc link:");
      dlt_user_log_write_string(auStack_828,auStack_840);
      dlt_user_log_write_string(auStack_828,&DAT_00023f98);
      dlt_user_log_write_uint(auStack_828,local_844);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    uVar1 = g_strdup("Unknown");
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,3), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_828,"NSM: Failed to get app name.");
      dlt_user_log_write_string(auStack_828,"Error:");
      dlt_user_log_write_string(auStack_828,"Failed to get app pid.");
      dlt_user_log_write_string(auStack_828,"Error:");
      dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_848 + 8));
      dlt_user_log_write_finish(auStack_828);
    }
  }
  g_error_free(local_848);
  return uVar1;
}



//==== nsm_lc_dbus_client_common_add_bus_watch @ 00012c64 size=448

undefined4
nsm_lc_dbus_client_common_add_bus_watch
          (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,int *param_5)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined1 auStack_840 [2076];
  
  puVar1 = (undefined4 *)g_hash_table_lookup(DAT_00030e44);
  if (puVar1 == (undefined4 *)0x0) {
    puVar1 = (undefined4 *)g_malloc0(0xc);
    uVar3 = g_strdup(param_2);
    puVar1[1] = uVar3;
    uVar5 = g_bus_watch_name_on_connection(param_1,param_2,0,0,&LAB_0001283c,puVar1,0);
    uVar3 = DAT_00030e44;
    *puVar1 = uVar5;
    uVar5 = g_strdup(puVar1[1]);
    g_hash_table_insert(uVar3,uVar5,puVar1);
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_840,"NSM: Watching bus name.");
      dlt_user_log_write_string(auStack_840,&DAT_00023e38);
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  puVar2 = (undefined4 *)g_malloc0(8);
  uVar3 = puVar1[2];
  *puVar2 = param_3;
  puVar2[1] = param_4;
  uVar3 = g_list_prepend(uVar3,puVar2);
  puVar1[2] = uVar3;
  *param_5 = (int)puVar2;
  if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x04')) ||
     (iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), iVar4 < 1)) {
    return 1;
  }
  dlt_user_log_write_string(auStack_840,"NSM: Added client for watched bus name.");
  dlt_user_log_write_string(auStack_840,"Watch ID:");
  dlt_user_log_write_uint(auStack_840,*param_5);
  dlt_user_log_write_finish(auStack_840);
  return 1;
}



//==== nsm_lc_client_dbus_common_remove_bus_watch @ 00012e24 size=520

undefined4 nsm_lc_client_dbus_common_remove_bus_watch(uint param_1)

{
  int iVar1;
  uint *puVar2;
  undefined4 uVar3;
  uint uVar4;
  uint uVar5;
  undefined4 local_850;
  int local_84c;
  undefined1 auStack_848 [24];
  undefined1 auStack_830 [2076];
  
  local_850 = 0;
  local_84c = 0;
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"NSM: Removing client from watched bus name.");
    dlt_user_log_write_string(auStack_830,"Watch ID:");
    dlt_user_log_write_uint(auStack_830,param_1);
    dlt_user_log_write_finish(auStack_830);
  }
  g_hash_table_iter_init(auStack_848,DAT_00030e44);
  do {
    do {
      iVar1 = g_hash_table_iter_next(auStack_848,&local_850,&local_84c);
      if (iVar1 != 1) {
        if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
           (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,3), 0 < iVar1)) {
          dlt_user_log_write_string
                    (auStack_830,"NSM: Failed to removed client from watched bus name.");
          dlt_user_log_write_string(auStack_830,"Error:");
          dlt_user_log_write_string(auStack_830,"Client unknown.");
          dlt_user_log_write_string(auStack_830,"Watch ID:");
          dlt_user_log_write_uint(auStack_830,param_1);
          dlt_user_log_write_finish(auStack_830);
        }
        return 2;
      }
      puVar2 = (uint *)g_list_first(*(undefined4 *)(local_84c + 8));
      iVar1 = local_84c;
    } while (puVar2 == (uint *)0x0);
    do {
      uVar4 = *puVar2;
      uVar5 = 1;
      if (uVar4 == param_1) {
        uVar5 = 1 - param_1;
        if (1 < param_1) {
          uVar5 = 0;
        }
      }
      else {
        uVar4 = 0;
      }
      puVar2 = (uint *)puVar2[1];
      if (puVar2 == (uint *)0x0) {
        uVar5 = 0;
      }
      else {
        uVar5 = uVar5 & 1;
      }
    } while (uVar5 != 0);
  } while (uVar4 == 0);
  uVar3 = g_list_remove(*(undefined4 *)(local_84c + 8),uVar4);
  *(undefined4 *)(iVar1 + 8) = uVar3;
  g_free(uVar4);
  iVar1 = g_list_length(*(undefined4 *)(local_84c + 8));
  if (iVar1 == 0) {
    g_hash_table_remove(DAT_00030e44,local_850);
    return 1;
  }
  return 1;
}



//==== nsm_lc_client_dbus_common_deinit @ 0001302c size=140

undefined4 nsm_lc_client_dbus_common_deinit(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"NSM: Denitializing common dbus functions");
    dlt_user_log_write_finish(auStack_820);
  }
  if (DAT_00030e44 != 0) {
    g_hash_table_destroy();
    DAT_00030e44 = 0;
  }
  return 1;
}



//==== FUN_000133ac @ 000133ac size=148

int FUN_000133ac(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  int local_2c;
  undefined1 auStack_28 [28];
  
  local_2c = 0;
  g_hash_table_iter_init(auStack_28,DAT_00030e48);
  do {
    iVar1 = g_hash_table_iter_next(auStack_28,0,&local_2c);
    if (iVar1 != 1) {
      return 0;
    }
    iVar1 = g_strcmp0(*(undefined4 *)(local_2c + 4),param_1);
  } while (((iVar1 != 0) || (iVar1 = g_strcmp0(*(undefined4 *)(local_2c + 8),param_2), iVar1 != 0))
          || (local_2c == 0));
  return local_2c;
}



//==== FUN_00013440 @ 00013440 size=668

undefined4
FUN_00013440(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
            undefined4 param_5)

{
  undefined4 *puVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  int local_83c;
  undefined1 auStack_838 [2072];
  
  local_83c = 0;
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x04' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,5), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_838,"nsm-lc-client-old-dbus.c:584");
    dlt_user_log_write_finish(auStack_838);
  }
  puVar1 = (undefined4 *)FUN_000133ac(param_3,param_4);
  if (puVar1 == (undefined4 *)0x0) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,3), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"NSM: Failed to unregister Lifecycle consumer.");
      dlt_user_log_write_string(auStack_838,"Bus name:");
      dlt_user_log_write_string(auStack_838,param_3);
      dlt_user_log_write_string(auStack_838,"Obj path:");
      dlt_user_log_write_string(auStack_838,param_4);
      dlt_user_log_write_string(auStack_838,"Mode(s):");
      dlt_user_log_write_int(auStack_838,param_5);
      dlt_user_log_write_finish(auStack_838);
    }
    iVar2 = 5;
  }
  else {
    iVar2 = nsm_lc_client_unregister(*puVar1,param_5,&local_83c);
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_838,"NSM: Unregistered lifecycle consumer for mode(s).");
      dlt_user_log_write_string(auStack_838,"Bus name:");
      dlt_user_log_write_string(auStack_838,param_3);
      dlt_user_log_write_string(auStack_838,"Obj name:");
      dlt_user_log_write_string(auStack_838,param_4);
      dlt_user_log_write_string(auStack_838,"New mode:");
      dlt_user_log_write_uint(auStack_838,local_83c);
      dlt_user_log_write_finish(auStack_838);
    }
    if ((iVar2 == 1) && (local_83c == 0)) {
      uVar4 = *puVar1;
      *puVar1 = 0;
      g_hash_table_remove(DAT_00030e48,uVar4);
      g_free(uVar4);
    }
  }
  node_state_consumer_complete_un_register_shutdown_client(param_1,param_2,iVar2);
  if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x05')) ||
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,5), iVar2 < 1)) {
    return 1;
  }
  dlt_user_log_write_string(auStack_838,"nsm-lc-client-old-dbus.c:627");
  dlt_user_log_write_finish(auStack_838);
  return 1;
}



//==== FUN_0001380c @ 0001380c size=596

undefined4 FUN_0001380c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 local_83c [4];
  undefined1 auStack_838 [2076];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x04' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,5), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_838,"nsm-lc-client-old-dbus.c:516");
    dlt_user_log_write_finish(auStack_838);
  }
  puVar1 = (undefined4 *)g_hash_table_find(DAT_00030e48,&LAB_000130b8,local_83c);
  if (puVar1 == (undefined4 *)0x0) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_838,
                 "NSM: LifecycleRequestComplete called by unexpected client or without pending.");
      dlt_user_log_write_finish(auStack_838);
    }
    uVar3 = 2;
  }
  else {
    iVar2 = puVar1[4];
    if (iVar2 == 0) {
      uVar3 = 0;
      if (nsm_main_dlt_ctx._8_4_ != 0) {
        if (('\x01' < *(char *)nsm_main_dlt_ctx._8_4_) &&
           (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,2), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_838,"NSM: Pending called for not pending client.");
          dlt_user_log_write_string(auStack_838,&DAT_00023e38);
          dlt_user_log_write_string(auStack_838,puVar1[1]);
          dlt_user_log_write_finish(auStack_838);
        }
        uVar3 = 0;
      }
    }
    else {
      if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
        iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_838,"NSM: LifecycleRequestComplete called by expected client.");
          dlt_user_log_write_finish(auStack_838);
        }
        iVar2 = puVar1[4];
      }
      g_source_remove(iVar2);
      puVar1[4] = 0;
      nsm_lc_client_complete(*puVar1,param_4);
      uVar3 = 1;
    }
  }
  node_state_consumer_complete_lifecycle_request_complete(param_1,param_2,uVar3);
  if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x05')) ||
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,5), iVar2 < 1)) {
    return 1;
  }
  dlt_user_log_write_string(auStack_838,"nsm-lc-client-old-dbus.c:554");
  dlt_user_log_write_finish(auStack_838);
  return 1;
}



//==== FUN_00013a60 @ 00013a60 size=1212

/* WARNING: Restarted to delay deadcode elimination for space: ram */

undefined4
FUN_00013a60(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
            undefined4 param_5,undefined4 param_6)

{
  int iVar1;
  undefined4 *puVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  undefined4 local_844;
  undefined1 auStack_840 [2076];
  
  local_844 = 0;
  if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x05')) ||
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,5), iVar1 < 1)) {
    iVar1 = g_dbus_is_name(param_3);
  }
  else {
    dlt_user_log_write_string(auStack_840,"nsm-lc-client-old-dbus.c:307");
    dlt_user_log_write_finish(auStack_840);
    iVar1 = g_dbus_is_name(param_3);
  }
  if ((iVar1 == 1) && (iVar1 = g_variant_is_object_path(param_4), iVar1 == 1)) {
    puVar2 = (undefined4 *)FUN_000133ac(param_3,param_4);
    uVar6 = 1;
    if (puVar2 == (undefined4 *)0x0) {
      uVar3 = nsm_lc_client_dbus_common_get_app(DAT_00030e4c,param_3);
      puVar2 = (undefined4 *)g_malloc(0x20);
      uVar4 = g_strdup(param_3);
      puVar2[1] = uVar4;
      uVar5 = g_strdup(param_4);
      uVar4 = DAT_00030e4c;
      puVar2[6] = DAT_00030dc0;
      puVar2[3] = param_6;
      puVar2[4] = 0;
      puVar2[5] = 0;
      puVar2[7] = 0;
      DAT_00030dc0 = DAT_00030dc0 + 1;
      puVar2[2] = uVar5;
      nsm_lc_dbus_client_common_add_bus_watch(uVar4,param_3,&LAB_00013254,puVar2,puVar2 + 5);
      nsm_lc_client_register("default",param_6,param_5,uVar3,puVar2);
      uVar4 = DAT_00030e48;
      uVar5 = g_strdup(*puVar2);
      g_hash_table_insert(uVar4,uVar5,puVar2);
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"NSM: Registered new lifecycle consumer.");
        dlt_user_log_write_string(auStack_840,"Bus name:");
        dlt_user_log_write_string(auStack_840,param_3);
        dlt_user_log_write_string(auStack_840,"Obj name:");
        dlt_user_log_write_string(auStack_840,param_4);
        dlt_user_log_write_string(auStack_840,"Timeout:");
        dlt_user_log_write_uint(auStack_840,param_6);
        dlt_user_log_write_string(auStack_840,"Mode(s):");
        dlt_user_log_write_uint(auStack_840,param_5);
        dlt_user_log_write_string(auStack_840,&DAT_00023b64);
        dlt_user_log_write_string(auStack_840,uVar3);
        dlt_user_log_write_finish(auStack_840);
      }
      g_free(uVar3);
    }
    else {
      puVar2[3] = param_6;
      nsm_lc_client_set_mode_and_timeout(*puVar2,param_5,param_6,&local_844);
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"NSM: Changed lifecycle consumer registration.");
        dlt_user_log_write_string(auStack_840,"Bus name:");
        dlt_user_log_write_string(auStack_840,param_3);
        dlt_user_log_write_string(auStack_840,"Obj name:");
        dlt_user_log_write_string(auStack_840,param_4);
        dlt_user_log_write_string(auStack_840,"Timeout:");
        dlt_user_log_write_uint(auStack_840,param_6);
        dlt_user_log_write_string(auStack_840,"Registered Mode(s):");
        dlt_user_log_write_uint(auStack_840,local_844);
        dlt_user_log_write_string(auStack_840,&DAT_00023b64);
        dlt_user_log_write_string(auStack_840,0);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"NSM: Failed to register Lifecycle client.");
      dlt_user_log_write_string(auStack_840,"Error: Invalid bus name or object path.");
      dlt_user_log_write_string(auStack_840,"Bus name:");
      dlt_user_log_write_string(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,"Obj path:");
      dlt_user_log_write_string(auStack_840,param_4);
      dlt_user_log_write_string(auStack_840,"Shutdown type:");
      dlt_user_log_write_uint(auStack_840,param_5);
      dlt_user_log_write_string(auStack_840,"Timeout:");
      dlt_user_log_write_uint(auStack_840,param_6);
      dlt_user_log_write_finish(auStack_840);
    }
    uVar6 = 5;
  }
  node_state_consumer_complete_register_shutdown_client(param_1,param_2,uVar6);
  if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x05')) ||
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,5), iVar1 < 1)) {
    return 1;
  }
  dlt_user_log_write_string(auStack_840,"nsm-lc-client-old-dbus.c:389");
  dlt_user_log_write_finish(auStack_840);
  return 1;
}



//==== FUN_00013f1c @ 00013f1c size=956

void FUN_00013f1c(undefined4 param_1,undefined4 param_2,undefined4 *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int local_830;
  int local_82c;
  undefined1 auStack_828 [2072];
  
  local_830 = 0;
  local_82c = 0;
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x04' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,5), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_828,"nsm-lc-client-old-dbus.c:418");
    dlt_user_log_write_finish(auStack_828);
  }
  uVar1 = g_dbus_connection_call_finish(DAT_00030e4c,param_2,&local_830);
  iVar2 = local_830;
  if (local_830 != 0) {
    uVar1 = g_io_error_quark();
    iVar2 = g_error_matches(iVar2,uVar1,0x13);
    if (iVar2 == 0) {
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_828,"Failed to call lifecycle client.");
        dlt_user_log_write_string(auStack_828,"Bus name:");
        dlt_user_log_write_string(auStack_828,param_3[1]);
        dlt_user_log_write_string(auStack_828,"Obj path:");
        dlt_user_log_write_string(auStack_828,param_3[2]);
        dlt_user_log_write_string(auStack_828,"Error:");
        dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_830 + 8));
        dlt_user_log_write_finish(auStack_828);
      }
      nsm_lc_client_complete(*param_3,2);
    }
    g_error_free(local_830);
    goto LAB_00013fa0;
  }
  g_variant_get(uVar1,&DAT_000243b8,&local_82c);
  if (nsm_main_dlt_ctx._8_4_ == 0) {
    if (local_82c == 7) goto LAB_000141cc;
  }
  else {
    if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x04') {
      if (local_82c == 7) {
LAB_000141cc:
        uVar1 = g_timeout_add(param_3[3],&LAB_000136dc,param_3);
        param_3[4] = uVar1;
        goto LAB_00013fa0;
      }
    }
    else {
      iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"NSM: Called lifecycle client.");
        dlt_user_log_write_string(auStack_828,"Return Value:");
        dlt_user_log_write_int(auStack_828,local_82c);
        dlt_user_log_write_string(auStack_828,"Bus name:");
        dlt_user_log_write_string(auStack_828,param_3[1]);
        dlt_user_log_write_string(auStack_828,"Obj path:");
        dlt_user_log_write_string(auStack_828,param_3[2]);
        dlt_user_log_write_finish(auStack_828);
      }
      if (local_82c == 7) {
        if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_828,"NSM: Pending received from LC client.");
          dlt_user_log_write_string(auStack_828,"Bus name:");
          dlt_user_log_write_string(auStack_828,param_3[1]);
          dlt_user_log_write_string(auStack_828,"Obj path:");
          dlt_user_log_write_string(auStack_828,param_3[2]);
          dlt_user_log_write_string(auStack_828,"Timeout:");
          dlt_user_log_write_uint(auStack_828,param_3[3]);
          dlt_user_log_write_finish(auStack_828);
        }
        goto LAB_000141cc;
      }
      if (nsm_main_dlt_ctx._8_4_ == 0) goto LAB_00014124;
    }
    if (('\x03' < *(char *)nsm_main_dlt_ctx._8_4_) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_828,"NSM: LC client completed.");
      dlt_user_log_write_finish(auStack_828);
    }
  }
LAB_00014124:
  nsm_lc_client_complete(*param_3,local_82c);
LAB_00013fa0:
  if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x05')) ||
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,5), iVar2 < 1)) {
    return;
  }
  dlt_user_log_write_string(auStack_828,"nsm-lc-client-old-dbus.c:473");
  dlt_user_log_write_finish(auStack_828);
  return;
}



//==== nsm_lc_client_dbus_old_init @ 000142d8 size=68

undefined4 nsm_lc_client_dbus_old_init(void)

{
  DAT_00030e4c = 0;
  DAT_00030e48 = g_hash_table_new_full(g_str_hash,g_str_equal,0xf800,&LAB_000130d0);
  return 1;
}



//==== nsm_lc_client_old_dbus_setup_callbacks @ 0001431c size=152

undefined4 nsm_lc_client_old_dbus_setup_callbacks(undefined4 param_1,undefined4 param_2)

{
  DAT_00030e4c = param_1;
  g_object_ref();
  g_signal_connect_data(param_2,"handle-register-shutdown-client",FUN_00013a60,0,0,0);
  g_signal_connect_data(param_2,"handle-lifecycle-request-complete",FUN_0001380c,0,0,0);
  g_signal_connect_data(param_2,"handle-un-register-shutdown-client",FUN_00013440,0,0,0);
  return 1;
}



//==== nsm_lc_client_old_dbus_call @ 000143b4 size=524

undefined4 nsm_lc_client_old_dbus_call(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  undefined1 auStack_838 [2076];
  
  iVar2 = g_hash_table_lookup(DAT_00030e48,param_1);
  if (iVar2 == 0) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"Unknown client.");
      dlt_user_log_write_string(auStack_838,&DAT_000240c4);
      dlt_user_log_write_string(auStack_838,param_1);
      dlt_user_log_write_finish(auStack_838);
    }
    return 2;
  }
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar4 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), 0 < iVar4)) {
    dlt_user_log_write_string(auStack_838,"NSM: Calling lifecycle client.");
    dlt_user_log_write_string(auStack_838,"Bus name:");
    dlt_user_log_write_string(auStack_838,*(undefined4 *)(iVar2 + 4));
    dlt_user_log_write_string(auStack_838,"Obj path:");
    dlt_user_log_write_string(auStack_838,*(undefined4 *)(iVar2 + 8));
    dlt_user_log_write_string(auStack_838,"Client:");
    dlt_user_log_write_uint(auStack_838,iVar2);
    dlt_user_log_write_string(auStack_838,"ShutdownType:");
    dlt_user_log_write_uint(auStack_838,param_3);
    dlt_user_log_write_string(auStack_838,"Timeout:");
    dlt_user_log_write_uint(auStack_838,param_2);
    dlt_user_log_write_finish(auStack_838);
  }
  uVar3 = g_cancellable_new();
  uVar1 = DAT_00030e4c;
  uVar6 = *(undefined4 *)(iVar2 + 4);
  uVar5 = *(undefined4 *)(iVar2 + 8);
  *(undefined4 *)(iVar2 + 0x1c) = uVar3;
  uVar3 = g_variant_new(&DAT_0002449c,param_3,*(undefined4 *)(iVar2 + 0x18));
  g_dbus_connection_call
            (uVar1,uVar6,uVar5,"org.genivi.NodeStateManager.LifeCycleConsumer","LifecycleRequest",
             uVar3,&DAT_000243b8,1,param_2,*(undefined4 *)(iVar2 + 0x1c),FUN_00013f1c,iVar2);
  return 1;
}



//==== nsm_lc_client_old_dbus_deinit @ 000145c0 size=156

undefined4 nsm_lc_client_old_dbus_deinit(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"NSM: Deinitializing old dbus client interface.");
    dlt_user_log_write_finish(auStack_820);
  }
  if (DAT_00030e48 != 0) {
    g_hash_table_destroy();
    DAT_00030e48 = 0;
  }
  if (DAT_00030e4c != 0) {
    g_object_unref();
  }
  return 1;
}



//==== FUN_0001465c @ 0001465c size=264

void FUN_0001465c(undefined4 *param_1)

{
  int iVar1;
  undefined1 auStack_828 [2072];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"deinit_group_thread");
    dlt_user_log_write_string(auStack_828,":");
    dlt_user_log_write_string(auStack_828,*param_1);
    dlt_user_log_write_finish(auStack_828);
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._16_4_)(param_1[8]);
    if (((g_threads_got_initialized != 0) &&
        ((*(code *)g_thread_functions_for_glib_use._40_4_)(param_1[9]),
        g_threads_got_initialized != 0)) &&
       ((*(code *)g_thread_functions_for_glib_use._16_4_)(param_1[0xc]),
       g_threads_got_initialized != 0)) {
      (*(code *)g_thread_functions_for_glib_use._40_4_)(param_1[0xd]);
    }
  }
  param_1[10] = 0;
  return;
}



//==== FUN_00014764 @ 00014764 size=80

undefined4 FUN_00014764(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  undefined4 uVar3;
  
  puVar1 = (undefined4 *)g_malloc0(0x44);
  uVar3 = DAT_00030e50;
  *puVar1 = param_1;
  puVar2 = (undefined4 *)g_list_find_custom(uVar3,puVar1,&LAB_000147b4,&DAT_00030e50,param_4);
  if (puVar2 == (undefined4 *)0x0) {
    uVar3 = 0;
  }
  else {
    uVar3 = *puVar2;
  }
  g_free(puVar1);
  return uVar3;
}



//==== FUN_000147c0 @ 000147c0 size=76

undefined4 FUN_000147c0(void)

{
  DAT_00030e54 = g_main_context_new();
  if (DAT_00030e54 != 0) {
    g_main_context_push_thread_default(DAT_00030e54);
    DAT_00030e58 = g_main_loop_new(DAT_00030e54,0);
  }
  g_main_loop_run();
  g_main_context_pop_thread_default(DAT_00030e54);
  return 0;
}



//==== FUN_0001480c @ 0001480c size=92

void FUN_0001480c(undefined4 *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 extraout_r1;
  undefined4 extraout_r2;
  
  if (param_1 == (undefined4 *)0x0) {
    return;
  }
  g_free(*param_1);
  *param_1 = 0;
  g_list_free_full(param_1[1],0xf800);
  param_1[1] = 0;
  g_list_free_full(param_1[2],0xf800);
  param_1[2] = 0;
  g_list_free(param_1[0xb]);
  param_1[0xb] = 0;
  g_free(param_1,extraout_r1,extraout_r2,param_4);
  return;
}



//==== FUN_00014868 @ 00014868 size=124

undefined4 FUN_00014868(undefined4 param_1)

{
  int iVar1;
  undefined1 auStack_820 [2076];
  
  g_thread_pool_free(param_1,0,1);
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string
              (auStack_820,"NSM: pool_finished. Setting system state to NsmNodeState_Shutdown");
    dlt_user_log_write_finish(auStack_820);
  }
  nsm_states_set_node_to_shutdown();
  return 0;
}



//==== FUN_000148e4 @ 000148e4 size=624

void FUN_000148e4(undefined4 *param_1)

{
  int iVar1;
  undefined4 uVar2;
  char *pcVar3;
  undefined1 auStack_828 [2076];
  
  if (DAT_00030e5c == 1) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"create_timeout");
      dlt_user_log_write_string(auStack_828,":");
      dlt_user_log_write_string(auStack_828,*param_1);
      dlt_user_log_write_uint(auStack_828,param_1[4]);
      dlt_user_log_write_finish(auStack_828);
    }
    iVar1 = g_timeout_source_new(param_1[4]);
    param_1[0xe] = iVar1;
  }
  else if (DAT_00030e5c == 2) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"create_timeout");
      dlt_user_log_write_string(auStack_828,":");
      dlt_user_log_write_string(auStack_828,*param_1);
      dlt_user_log_write_uint(auStack_828,param_1[5]);
      dlt_user_log_write_finish(auStack_828);
    }
    iVar1 = g_timeout_source_new(param_1[5]);
    param_1[0xe] = iVar1;
  }
  else {
    iVar1 = param_1[0xe];
  }
  if ((iVar1 == 0) || (DAT_00030e54 == 0)) {
    puts("NASPA!!!!!");
    return;
  }
  g_source_set_callback(iVar1,FUN_00014d18,param_1,0);
  iVar1 = g_source_is_destroyed(param_1[0xe]);
  if (iVar1 == 1) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar1)) {
      pcVar3 = "source already destroyed :";
      goto LAB_00014a88;
    }
  }
  else {
    uVar2 = g_source_attach(param_1[0xe],DAT_00030e54);
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"source attached, pointer:");
      dlt_user_log_write_uint(auStack_828,uVar2);
      pcVar3 = "id: ";
LAB_00014a88:
      dlt_user_log_write_string(auStack_828,pcVar3);
      dlt_user_log_write_uint(auStack_828,param_1[0xe]);
      dlt_user_log_write_finish(auStack_828);
      return;
    }
  }
  return;
}



//==== FUN_00014b58 @ 00014b58 size=336

bool FUN_00014b58(int param_1)

{
  int iVar1;
  bool bVar2;
  undefined1 auStack_828 [2076];
  
  if (param_1 == 0) {
    bVar2 = false;
  }
  else {
    bVar2 = DAT_00030e5c == (DAT_00030e5c & *(uint *)(param_1 + 0x10));
  }
  if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x04')) ||
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), iVar1 < 1)) {
    return bVar2;
  }
  dlt_user_log_write_string(auStack_828,"client_finished");
  dlt_user_log_write_string(auStack_828," returns :");
  dlt_user_log_write_bool(auStack_828,bVar2);
  dlt_user_log_write_string(auStack_828,"g_mode: ");
  dlt_user_log_write_uint(auStack_828,DAT_00030e5c);
  dlt_user_log_write_string(auStack_828,"client: ");
  dlt_user_log_write_uint(auStack_828,param_1);
  dlt_user_log_write_string(auStack_828,"mode_registered:");
  dlt_user_log_write_uint(auStack_828,*(undefined4 *)(param_1 + 8));
  dlt_user_log_write_string(auStack_828,"mode_requested:");
  dlt_user_log_write_uint(auStack_828,*(undefined4 *)(param_1 + 0xc));
  dlt_user_log_write_string(auStack_828,"mode_confirmed:");
  dlt_user_log_write_uint(auStack_828,*(undefined4 *)(param_1 + 0x10));
  dlt_user_log_write_finish(auStack_828);
  return bVar2;
}



//==== FUN_00014cac @ 00014cac size=104

void FUN_00014cac(undefined4 *param_1)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"timeout_cb");
    dlt_user_log_write_string(auStack_820,":");
    dlt_user_log_write_string(auStack_820,*param_1);
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== FUN_00014d18 @ 00014d18 size=164

undefined4 FUN_00014d18(int param_1)

{
  int iVar1;
  
  if (g_threads_got_initialized == 0) {
    *(undefined4 *)(param_1 + 0x3c) = 1;
  }
  else {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(param_1 + 0x30));
    iVar1 = g_threads_got_initialized;
    *(undefined4 *)(param_1 + 0x3c) = 1;
    if ((iVar1 != 0) &&
       ((*(code *)g_thread_functions_for_glib_use._28_4_)(*(undefined4 *)(param_1 + 0x34)),
       g_threads_got_initialized != 0)) {
      (*(code *)g_thread_functions_for_glib_use._12_4_)(*(undefined4 *)(param_1 + 0x30));
    }
  }
  if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
    FUN_00014cac(param_1);
  }
  return 0;
}



//==== FUN_00014dbc @ 00014dbc size=152

void FUN_00014dbc(int *param_1)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  iVar1 = *param_1;
  if (iVar1 != 0) {
    if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
      iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_820,"destroying timeout source :");
        dlt_user_log_write_uint(auStack_820,*param_1);
        dlt_user_log_write_finish(auStack_820);
      }
      iVar1 = *param_1;
    }
    g_source_destroy(iVar1);
    g_source_unref(*param_1);
  }
  return;
}



//==== FUN_00014e54 @ 00014e54 size=2084

void FUN_00014e54(undefined4 *param_1)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 *puVar4;
  int *piVar5;
  char *pcVar6;
  int iVar7;
  bool bVar8;
  int local_844;
  undefined1 auStack_840 [2076];
  
  if (param_1 == (undefined4 *)0x0) {
    return;
  }
  if (DAT_00030e60 == 0) {
    for (puVar4 = (undefined4 *)param_1[2]; puVar4 != (undefined4 *)0x0;
        puVar4 = (undefined4 *)puVar4[1]) {
      iVar1 = FUN_00014764(*puVar4);
      if (g_threads_got_initialized != 0) {
        (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(iVar1 + 0x20));
      }
      while (*(int *)(iVar1 + 0x28) == 0) {
        while( true ) {
          g_get_current_time(auStack_840);
          if (DAT_00030e5c == 1) {
            g_time_val_add(auStack_840,*(int *)(iVar1 + 0x10) * 1000);
          }
          else if (DAT_00030e5c == 2) {
            g_time_val_add(auStack_840,*(int *)(iVar1 + 0x14) * 1000);
          }
          if (g_threads_got_initialized == 0) break;
          (*(code *)g_thread_functions_for_glib_use._36_4_)
                    (*(undefined4 *)(iVar1 + 0x24),*(undefined4 *)(iVar1 + 0x20),auStack_840);
          if (*(int *)(iVar1 + 0x28) != 0) goto LAB_00014fe4;
        }
      }
LAB_00014fe4:
      if (g_threads_got_initialized != 0) {
        (*(code *)g_thread_functions_for_glib_use._12_4_)(*(undefined4 *)(iVar1 + 0x20));
      }
    }
  }
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_840,"call_group");
    dlt_user_log_write_string(auStack_840,"OoOoOoOoO:");
    dlt_user_log_write_string(auStack_840,*param_1);
    dlt_user_log_write_finish(auStack_840);
  }
  FUN_000148e4(param_1);
  if (param_1[3] == 0) {
    if (g_threads_got_initialized != 0) {
      (*(code *)g_thread_functions_for_glib_use._4_4_)(param_1[0xc]);
    }
    nsm_lc_client_broadcast(param_1,DAT_00030e5c);
    if ((g_threads_got_initialized != 0) &&
       ((*(code *)g_thread_functions_for_glib_use._12_4_)(param_1[0xc]),
       g_threads_got_initialized != 0)) {
      (*(code *)g_thread_functions_for_glib_use._4_4_)(param_1[0xc]);
    }
    while (param_1[0xf] == 0) {
      if (((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x04')) ||
         (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), iVar1 < 1)) {
        piVar5 = (int *)param_1[0xb];
      }
      else {
        dlt_user_log_write_string(auStack_840,"all_clients_finished");
        dlt_user_log_write_string(auStack_840,":");
        dlt_user_log_write_string(auStack_840,*param_1);
        dlt_user_log_write_finish(auStack_840);
        piVar5 = (int *)param_1[0xb];
      }
      if (piVar5 == (int *)0x0) break;
      do {
        iVar2 = *piVar5;
        bVar8 = true;
        iVar1 = 1;
        if (iVar2 == 0) {
          bVar8 = true;
          iVar1 = 1;
        }
        else if (DAT_00030e5c == (DAT_00030e5c & *(uint *)(iVar2 + 8))) {
          iVar1 = FUN_00014b58(iVar2);
          bVar8 = iVar1 == 1;
        }
        piVar5 = (int *)piVar5[1];
        if (piVar5 == (int *)0x0) {
          bVar8 = false;
        }
      } while (bVar8);
      if (iVar1 != 0) break;
      if (g_threads_got_initialized != 0) {
        (*(code *)g_thread_functions_for_glib_use._32_4_)(param_1[0xd],param_1[0xc]);
      }
    }
LAB_00015294:
    if (g_threads_got_initialized != 0) {
      (*(code *)g_thread_functions_for_glib_use._12_4_)(param_1[0xc]);
    }
  }
  else if (param_1[3] == 1) {
    local_844 = 0;
    if (g_threads_got_initialized != 0) {
      (*(code *)g_thread_functions_for_glib_use._4_4_)(param_1[0xc]);
    }
    piVar5 = (int *)param_1[0xb];
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"nsm_lc_group_shutdown_clients_sequential");
      dlt_user_log_write_string(auStack_840,": group");
      dlt_user_log_write_string(auStack_840,*param_1);
      dlt_user_log_write_string(auStack_840,":client count:");
      uVar3 = g_list_length(param_1[0xb]);
      dlt_user_log_write_uint(auStack_840,uVar3);
      dlt_user_log_write_string(auStack_840," :g_mode:");
      dlt_user_log_write_uint(auStack_840,DAT_00030e5c);
      dlt_user_log_write_finish(auStack_840);
    }
    iVar1 = 3;
    while (iVar1 != 2 && piVar5 != (int *)0x0) {
LAB_00015320:
      local_844 = *piVar5;
      if ((DAT_00030e5c != (DAT_00030e5c & *(uint *)(local_844 + 8))) ||
         (iVar2 = FUN_00014b58(), iVar2 != 0)) {
        pcVar6 = (char *)nsm_main_dlt_ctx._8_4_;
LAB_00015340:
        if (((pcVar6 != (char *)0x0) && ('\x03' < *pcVar6)) &&
           (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"nsm_lc_group_shutdown_clients_sequential");
          dlt_user_log_write_string(auStack_840,": FINISHED: wait_for_client(");
          dlt_user_log_write_raw_formated(auStack_840,&local_844,4,3);
          dlt_user_log_write_string(auStack_840,&DAT_00024828);
          dlt_user_log_write_uint(auStack_840,iVar1);
          dlt_user_log_write_finish(auStack_840);
        }
        if (iVar1 == 1) goto LAB_00015370;
LAB_0001535c:
        piVar5 = (int *)piVar5[1];
        if (iVar1 == 2 || piVar5 == (int *)0x0) break;
        goto LAB_00015320;
      }
      nsm_lc_client_send(local_844,DAT_00030e5c);
      iVar1 = local_844;
      iVar2 = *(int *)(local_844 + 4);
      while (iVar7 = *(int *)(iVar2 + 0x3c), iVar7 == 0) {
        iVar7 = g_list_find(*(undefined4 *)(iVar2 + 0x2c),iVar1);
        if ((iVar7 == 0) || (iVar7 = FUN_00014b58(iVar1), iVar7 != 0)) {
          iVar7 = *(int *)(iVar2 + 0x3c);
          break;
        }
        if (g_threads_got_initialized != 0) {
          (*(code *)g_thread_functions_for_glib_use._32_4_)
                    (*(undefined4 *)(iVar2 + 0x34),*(undefined4 *)(iVar2 + 0x30));
        }
        if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
           (iVar7 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar7)) {
          dlt_user_log_write_string(auStack_840,"wait_for_client");
          dlt_user_log_write_string
                    (auStack_840,
                     ":after  g_cond_wait(group->cond_clients, group->mutex_clients);client :");
          dlt_user_log_write_uint(auStack_840,iVar1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      pcVar6 = (char *)nsm_main_dlt_ctx._8_4_;
      if (iVar7 == 1) {
        if (nsm_main_dlt_ctx._8_4_ != 0) {
          if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x04') {
            iVar1 = 2;
          }
          else {
            iVar1 = 2;
            dlt_log_string(nsm_main_dlt_ctx,4,"wait_for_client : Group timeout expired! ");
            pcVar6 = (char *)nsm_main_dlt_ctx._8_4_;
          }
          goto LAB_00015340;
        }
        iVar1 = 2;
        goto LAB_0001535c;
      }
      if (*(int *)(iVar2 + 0x40) != 1) {
        iVar1 = 0;
        goto LAB_00015340;
      }
      bVar8 = nsm_main_dlt_ctx._8_4_ != 0;
      *(undefined4 *)(iVar2 + 0x40) = 0;
      if (bVar8) {
        iVar1 = 1;
        if (*pcVar6 < '\x04') {
        }
        else {
          dlt_log_string(nsm_main_dlt_ctx,4,"wait_for_client : REPROCESS! ");
          pcVar6 = (char *)nsm_main_dlt_ctx._8_4_;
        }
        goto LAB_00015340;
      }
LAB_00015370:
      piVar5 = (int *)param_1[0xb];
      iVar1 = 0;
    }
    goto LAB_00015294;
  }
  if (param_1[0xf] == 1) {
    if ((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x03'))
    goto LAB_00014ee4;
    iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,3);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"Timeout expired for group :");
      dlt_user_log_write_string(auStack_840,*param_1);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,3), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_840,"Calling destroy_timeout from :");
    dlt_user_log_write_string(auStack_840,"call_group");
    dlt_user_log_write_finish(auStack_840);
  }
LAB_00014ee4:
  FUN_00014dbc(param_1 + 0xe);
  if (g_threads_got_initialized == 0) {
    param_1[10] = 1;
  }
  else {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(param_1[8]);
    iVar1 = g_threads_got_initialized;
    param_1[10] = 1;
    if ((iVar1 != 0) &&
       ((*(code *)g_thread_functions_for_glib_use._28_4_)(param_1[9]),
       g_threads_got_initialized != 0)) {
      (*(code *)g_thread_functions_for_glib_use._12_4_)(param_1[8]);
      return;
    }
  }
  return;
}



//==== FUN_00015688 @ 00015688 size=664

/* WARNING: Removing unreachable block (ram,0x000156b8) */
/* WARNING: Removing unreachable block (ram,0x000156cc) */
/* WARNING: Removing unreachable block (ram,0x000156d8) */
/* WARNING: Removing unreachable block (ram,0x000156f4) */
/* WARNING: Removing unreachable block (ram,0x00015708) */
/* WARNING: Removing unreachable block (ram,0x000157a4) */
/* WARNING: Removing unreachable block (ram,0x000156dc) */

int FUN_00015688(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  int iVar2;
  int local_834;
  undefined1 auStack_830 [2076];
  
  local_834 = 0;
  iVar1 = g_key_file_get_integer();
  if (iVar1 < 0) {
    if (nsm_main_dlt_ctx._8_4_ == 0) {
      local_834 = 0;
    }
    else if ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_) {
      iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"NSM: Failed to load config value.");
        dlt_user_log_write_string(auStack_830,"Error: Value out of range.");
        dlt_user_log_write_string(auStack_830,"Group:");
        dlt_user_log_write_string(auStack_830,param_2);
        dlt_user_log_write_string(auStack_830,&DAT_00024884);
        dlt_user_log_write_string(auStack_830,param_3);
        dlt_user_log_write_string(auStack_830,"Use default:");
        dlt_user_log_write_uint(auStack_830,0);
        dlt_user_log_write_finish(auStack_830);
      }
      local_834 = 0;
    }
  }
  else {
    local_834 = iVar1;
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"NSM: Loaded config value.");
      dlt_user_log_write_string(auStack_830,"Group:");
      dlt_user_log_write_string(auStack_830,param_2);
      dlt_user_log_write_string(auStack_830,&DAT_00024884);
      dlt_user_log_write_string(auStack_830,param_3);
      dlt_user_log_write_string(auStack_830,"Value:");
      dlt_user_log_write_uint(auStack_830,iVar1);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return local_834;
}



//==== FUN_00015920 @ 00015920 size=1052

/* WARNING: Removing unreachable block (ram,0x0001596c) */
/* WARNING: Removing unreachable block (ram,0x00015984) */
/* WARNING: Removing unreachable block (ram,0x00015b24) */
/* WARNING: Removing unreachable block (ram,0x00015b3c) */
/* WARNING: Removing unreachable block (ram,0x00015990) */

undefined4 FUN_00015920(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  int *piVar4;
  undefined4 uVar5;
  int *piVar6;
  int *local_854;
  undefined1 auStack_840 [2076];
  
  local_854 = (int *)g_key_file_get_string_list();
  uVar5 = g_strjoinv(&DAT_00024904,local_854);
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar3)) {
    dlt_user_log_write_string(auStack_840,"NSM: Loaded config value.");
    dlt_user_log_write_string(auStack_840,"Group:");
    dlt_user_log_write_string(auStack_840,param_2);
    dlt_user_log_write_string(auStack_840,&DAT_00024884);
    dlt_user_log_write_string(auStack_840,param_3);
    dlt_user_log_write_string(auStack_840,"Value:");
    dlt_user_log_write_string(auStack_840,uVar5);
    dlt_user_log_write_finish(auStack_840);
  }
  g_free(uVar5);
  iVar3 = *local_854;
  if (iVar3 == 0) {
    local_854 = (int *)g_strdupv(&DAT_00030e64);
    if (nsm_main_dlt_ctx._8_4_ == 0) {
      iVar3 = *local_854;
    }
    else {
      if (('\x02' < *(char *)nsm_main_dlt_ctx._8_4_) &&
         (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,3), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_840,"NSM: Failed to load config value.");
        dlt_user_log_write_string(auStack_840,"Error: Empty string list.");
        dlt_user_log_write_string(auStack_840,"Group:");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_string(auStack_840,&DAT_00024884);
        dlt_user_log_write_string(auStack_840,param_3);
        dlt_user_log_write_finish(auStack_840);
      }
      iVar3 = *local_854;
    }
    if (iVar3 == 0) {
      uVar5 = 0;
      goto LAB_00015a58;
    }
  }
  uVar5 = 0;
  piVar4 = local_854;
  do {
    if (DAT_00030e68 == 0) {
LAB_00015a70:
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,3), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_840,"Unknown dependency found: ");
        dlt_user_log_write_string(auStack_840,*piVar4);
        dlt_user_log_write_string(auStack_840,". It will be ignored during shutdown sequence!");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    else {
      piVar6 = (int *)(DAT_00030e68 + -4);
      do {
        piVar6 = piVar6 + 1;
        if (*piVar6 == 0) goto LAB_00015a70;
        iVar1 = g_str_equal(*piVar6,iVar3);
      } while (iVar1 != 1);
      uVar2 = g_strdup(*piVar4);
      uVar5 = g_list_prepend(uVar5,uVar2);
      iVar3 = g_strcmp0(param_3,"Before");
      if (iVar3 == 0) {
        iVar3 = g_hash_table_lookup(DAT_00030e6c,param_4);
        iVar1 = g_hash_table_lookup(DAT_00030e6c,*piVar4);
        *(undefined4 *)(DAT_00030e70 + (iVar3 * DAT_00030e74 + iVar1) * 4) = 1;
      }
      else {
        iVar3 = g_strcmp0(param_3,"After");
        if (iVar3 == 0) {
          iVar3 = g_hash_table_lookup(DAT_00030e6c,param_4);
          iVar1 = g_hash_table_lookup(DAT_00030e6c,*piVar4);
          *(undefined4 *)(DAT_00030e70 + (DAT_00030e74 * iVar1 + iVar3) * 4) = 1;
        }
      }
    }
    iVar3 = piVar4[1];
    piVar4 = piVar4 + 1;
  } while (iVar3 != 0);
LAB_00015a58:
  g_strfreev(local_854);
  return uVar5;
}



//==== nsm_lc_group_complete_client @ 00015d40 size=228

undefined4 nsm_lc_group_complete_client(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined1 auStack_828 [2072];
  
  iVar3 = *(int *)(param_1 + 4);
  if (iVar3 == 0) {
    uVar1 = 5;
  }
  else {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_828,"nsm_lc_group_complete_client called");
      dlt_user_log_write_finish(auStack_828);
    }
    if (((g_threads_got_initialized != 0) &&
        ((*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(iVar3 + 0x30)),
        g_threads_got_initialized != 0)) &&
       ((*(code *)g_thread_functions_for_glib_use._28_4_)(*(undefined4 *)(iVar3 + 0x34)),
       g_threads_got_initialized != 0)) {
      (*(code *)g_thread_functions_for_glib_use._12_4_)(*(undefined4 *)(iVar3 + 0x30));
      return 1;
    }
    uVar1 = 1;
  }
  return uVar1;
}



//==== nsm_lc_group_add_client @ 00015e24 size=168

undefined4 nsm_lc_group_add_client(undefined4 param_1,int param_2)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  
  iVar2 = FUN_00014764();
  *(int *)(param_2 + 4) = iVar2;
  if (iVar2 == 0) {
    return 5;
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(iVar2 + 0x30));
  }
  if (*(uint *)(iVar2 + 0x18) < *(uint *)(param_2 + 0x14)) {
    *(uint *)(param_2 + 0x14) = *(uint *)(iVar2 + 0x18);
  }
  uVar3 = g_list_prepend(*(undefined4 *)(iVar2 + 0x2c),param_2);
  iVar1 = g_threads_got_initialized;
  *(undefined4 *)(iVar2 + 0x40) = 1;
  *(undefined4 *)(iVar2 + 0x2c) = uVar3;
  if (iVar1 == 0) {
    return 1;
  }
  (*(code *)g_thread_functions_for_glib_use._12_4_)(*(undefined4 *)(iVar2 + 0x30));
  return 1;
}



//==== nsm_lc_group_remove_client @ 00015ecc size=180

undefined4 nsm_lc_group_remove_client(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  bool bVar3;
  
  iVar2 = *(int *)(param_1 + 4);
  if (iVar2 == 0) {
    return 5;
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(iVar2 + 0x30));
  }
  uVar1 = g_list_remove(*(undefined4 *)(iVar2 + 0x2c),param_1);
  bVar3 = g_threads_got_initialized != 0;
  *(undefined4 *)(iVar2 + 0x40) = 1;
  *(undefined4 *)(iVar2 + 0x2c) = uVar1;
  if ((bVar3) &&
     ((*(code *)g_thread_functions_for_glib_use._28_4_)(*(undefined4 *)(iVar2 + 0x34)),
     g_threads_got_initialized != 0)) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)(*(undefined4 *)(iVar2 + 0x30));
  }
  *(undefined4 *)(param_1 + 4) = 0;
  return 1;
}



//==== nsm_lc_group_init @ 00015f80 size=228

void nsm_lc_group_init(void)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int local_18;
  undefined4 local_14;
  
  local_18 = 0;
  g_file_get_contents("/proc/cpuinfo",&local_18,0,0);
  if (local_18 != 0) {
    iVar3 = 0;
    uVar1 = g_regex_new("processor",0,0,0);
    g_regex_match(uVar1,local_18,0,&local_14);
    while (iVar2 = g_match_info_matches(local_14), iVar2 != 0) {
      iVar3 = iVar3 + 1;
      g_match_info_next(local_14);
    }
    g_match_info_free();
    g_regex_unref(uVar1);
    g_free(local_18);
    if (iVar3 != 0) {
      DAT_00030dc4 = iVar3;
    }
  }
  DAT_00030e78 = g_thread_create_full(FUN_000147c0,0,0,1,0,1,0);
  return;
}



//==== nsm_lc_group_deinit @ 00016064 size=192

void nsm_lc_group_deinit(void)

{
  int iVar1;
  undefined4 *puVar2;
  
  iVar1 = g_main_loop_is_running(DAT_00030e58);
  if (iVar1 != 0) {
    g_main_loop_quit(DAT_00030e58);
    g_main_loop_unref(DAT_00030e58);
  }
  if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
    dlt_log_string(nsm_main_dlt_ctx,4,"nsm_lc_group_deinit: after main loop quit");
  }
  g_thread_join(DAT_00030e78);
  for (puVar2 = DAT_00030e7c; puVar2 != (undefined4 *)0x0; puVar2 = (undefined4 *)puVar2[1]) {
    g_list_nth_data(DAT_00030e50,*puVar2);
    FUN_0001465c();
  }
  g_list_free_full(DAT_00030e50,FUN_0001480c);
  g_strfreev(DAT_00030e68);
  g_free(DAT_00030e70);
  g_hash_table_destroy(DAT_00030e6c);
  return;
}



//==== nsm_lc_group_load_all @ 00016124 size=2972

/* WARNING: Restarted to delay deadcode elimination for space: ram */

undefined4 nsm_lc_group_load_all(void)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  int iVar6;
  undefined4 *puVar7;
  int iVar8;
  char *pcVar9;
  undefined4 *puVar10;
  undefined4 *puVar11;
  int *piVar12;
  int iVar13;
  int iVar14;
  int local_848;
  int local_844;
  undefined1 auStack_840 [2076];
  
  local_848 = 0;
  uVar2 = g_key_file_new();
  if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
    dlt_log_string(nsm_main_dlt_ctx,4,"/etc/nsm-shutdown-groups.conf");
  }
  g_key_file_load_from_file(uVar2,"/etc/nsm-shutdown-groups.conf",0,&local_848);
  if (local_848 == 0) {
    DAT_00030e68 = (int *)g_key_file_get_groups(uVar2,&DAT_00030e74);
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_840,"group_count:");
      dlt_user_log_write_int(auStack_840,DAT_00030e74);
      dlt_user_log_write_finish(auStack_840);
    }
    DAT_00030e70 = g_malloc0_n(DAT_00030e74 * DAT_00030e74,4);
    DAT_00030e6c = g_hash_table_new_full(g_str_hash,g_str_equal,0xf800,0);
    iVar3 = *DAT_00030e68;
    if (iVar3 != 0) {
      piVar12 = DAT_00030e68;
      iVar6 = 0;
      do {
        uVar5 = DAT_00030e6c;
        uVar4 = g_strdup(iVar3);
        g_hash_table_insert(uVar5,uVar4,iVar6);
        piVar12 = piVar12 + 1;
        iVar3 = *piVar12;
        iVar6 = iVar6 + 1;
      } while (iVar3 != 0);
      iVar3 = *DAT_00030e68;
      if (iVar3 != 0) {
        piVar12 = DAT_00030e68;
        do {
          puVar11 = (undefined4 *)g_malloc0(0x44);
          uVar5 = g_strdup(iVar3);
          *puVar11 = uVar5;
          uVar5 = FUN_00015920(uVar2,iVar3,"Before",iVar3);
          puVar11[1] = uVar5;
          uVar5 = FUN_00015920(uVar2,iVar3,"After",iVar3);
          local_844 = 0;
          puVar11[2] = uVar5;
          uVar5 = g_key_file_get_string(uVar2,iVar3,"Order",&local_844);
          if (local_844 == 0) {
            if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
               (iVar6 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar6)) {
              dlt_user_log_write_string(auStack_840,"NSM: Loaded config value.");
              dlt_user_log_write_string(auStack_840,"Group:");
              dlt_user_log_write_string(auStack_840,iVar3);
              dlt_user_log_write_string(auStack_840,&DAT_00024884);
              dlt_user_log_write_string(auStack_840,"Order");
              dlt_user_log_write_string(auStack_840,"Value:");
              dlt_user_log_write_string(auStack_840,uVar5);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          else {
            uVar5 = g_strdup("parallel");
            if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
               (iVar6 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,3), 0 < iVar6)) {
              dlt_user_log_write_string(auStack_840,"NSM: Failed to load config value.");
              dlt_user_log_write_string(auStack_840,"Error: Could not get string.");
              dlt_user_log_write_string(auStack_840,"Group:");
              dlt_user_log_write_string(auStack_840,iVar3);
              dlt_user_log_write_string(auStack_840,&DAT_00024884);
              dlt_user_log_write_string(auStack_840,"Order");
              dlt_user_log_write_string(auStack_840,"Reason:");
              dlt_user_log_write_string(auStack_840,*(undefined4 *)(local_844 + 8));
              dlt_user_log_write_finish(auStack_840);
            }
            g_error_free(local_844);
          }
          iVar6 = g_strcmp0(uVar5,"sequential");
          if (iVar6 != 0) {
            g_strcmp0(uVar5,"parallel");
          }
          g_free(uVar5);
          puVar11[3] = (uint)(iVar6 == 0);
          uVar5 = FUN_00015688(uVar2,iVar3,"ShutdownTimeout");
          puVar11[4] = uVar5;
          uVar5 = FUN_00015688(uVar2,iVar3,"FastShutdownTimeout");
          puVar11[5] = uVar5;
          uVar5 = FUN_00015688(uVar2,iVar3,"MaxClientTimeout");
          puVar11[0xe] = 0;
          puVar11[10] = 0;
          puVar11[8] = 0;
          puVar11[9] = 0;
          puVar11[7] = 0;
          puVar11[0xc] = 0;
          puVar11[0xd] = 0;
          puVar11[0xf] = 0;
          puVar11[0x10] = 0;
          puVar11[6] = uVar5;
          DAT_00030e50 = (undefined4 *)g_list_prepend(DAT_00030e50,puVar11);
          piVar12 = piVar12 + 1;
          iVar3 = *piVar12;
        } while (iVar3 != 0);
      }
    }
    DAT_00030e50 = (undefined4 *)g_list_reverse(DAT_00030e50);
    g_key_file_free(uVar2);
    for (puVar11 = DAT_00030e50; puVar11 != (undefined4 *)0x0; puVar11 = (undefined4 *)puVar11[1]) {
      puVar7 = (undefined4 *)((undefined4 *)*puVar11)[1];
      uVar2 = *(undefined4 *)*puVar11;
      while (puVar7 != (undefined4 *)0x0) {
        uVar5 = *puVar7;
        puVar7 = (undefined4 *)puVar7[1];
        iVar3 = FUN_00014764(uVar5);
        iVar6 = g_list_find_custom(*(undefined4 *)(iVar3 + 8),uVar2,g_strcmp0);
        if (iVar6 == 0) {
          uVar4 = *(undefined4 *)(iVar3 + 8);
          uVar5 = g_strdup(uVar2);
          uVar5 = g_list_prepend(uVar4,uVar5);
          *(undefined4 *)(iVar3 + 8) = uVar5;
        }
      }
    }
    if (DAT_00030e74 < 1) {
      uVar2 = 0;
    }
    else {
      piVar12 = (int *)0x0;
      iVar3 = 0;
      do {
        if (DAT_00030e74 * DAT_00030e74 < 1) {
LAB_000168ac:
          piVar12 = (int *)g_list_prepend(piVar12,iVar3);
        }
        else {
          iVar6 = 0;
          iVar14 = 0;
          do {
            iVar13 = iVar14 * 4;
            iVar14 = iVar14 + DAT_00030e74;
            iVar6 = iVar6 + *(int *)(DAT_00030e70 + iVar3 * 4 + iVar13);
          } while (iVar14 < DAT_00030e74 * DAT_00030e74);
          if (iVar6 == 0) goto LAB_000168ac;
        }
        iVar3 = iVar3 + 1;
      } while (iVar3 < DAT_00030e74);
      if (piVar12 == (int *)0x0) {
        uVar2 = 0;
      }
      else {
        uVar2 = 0;
        do {
          iVar3 = *piVar12;
          uVar2 = g_list_prepend(uVar2,iVar3);
          uVar5 = g_list_first(piVar12);
          piVar12 = (int *)g_list_delete_link(piVar12,uVar5);
          if (0 < DAT_00030e74) {
            iVar6 = 0;
            do {
              while( true ) {
                iVar14 = DAT_00030e70;
                iVar13 = DAT_00030e74 * iVar3 + iVar6;
                if (*(int *)(DAT_00030e70 + iVar13 * 4) == 1) break;
LAB_00016730:
                iVar6 = iVar6 + 1;
                if (DAT_00030e74 <= iVar6) goto LAB_00016780;
              }
              *(undefined4 *)(DAT_00030e70 + iVar13 * 4) = 0;
              if (iVar6 < DAT_00030e74) {
                iVar13 = 0;
                iVar8 = 0;
                do {
                  iVar1 = iVar8 * 4;
                  iVar8 = iVar8 + DAT_00030e74;
                  iVar13 = iVar13 + *(int *)(iVar14 + iVar6 * 4 + iVar1);
                } while (iVar8 < DAT_00030e74 * DAT_00030e74);
                if (iVar13 != 0) goto LAB_00016730;
              }
              piVar12 = (int *)g_list_prepend(piVar12,iVar6);
              iVar6 = iVar6 + 1;
            } while (iVar6 < DAT_00030e74);
          }
LAB_00016780:
        } while (piVar12 != (int *)0x0);
      }
    }
    piVar12 = (int *)(DAT_00030e70 + -4);
    iVar3 = 0;
    do {
      if (DAT_00030e74 * DAT_00030e74 <= iVar3) {
        DAT_00030e60 = 0;
        puVar11 = (undefined4 *)g_list_reverse(uVar2);
        DAT_00030e7c = puVar11;
        if (puVar11 != (undefined4 *)0x0) {
          do {
            puVar7 = (undefined4 *)g_list_nth_data(DAT_00030e50,*puVar11);
            if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
              dlt_log_string(nsm_main_dlt_ctx,4,"Printing groups sorted by dependencies.");
            }
            if (puVar7 != (undefined4 *)0x0) {
              if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
                iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4);
                if (0 < iVar3) {
                  dlt_user_log_write_string(auStack_840,"Group, name: ");
                  dlt_user_log_write_string(auStack_840,*puVar7);
                  dlt_user_log_write_string(auStack_840,"; order: ");
                  dlt_user_log_write_int(auStack_840,puVar7[3]);
                  dlt_user_log_write_string(auStack_840,"; ShutDownTimeout: ");
                  dlt_user_log_write_uint(auStack_840,puVar7[4]);
                  dlt_user_log_write_string(auStack_840,"; FastShutDownTimeout: ");
                  dlt_user_log_write_uint(auStack_840,puVar7[5]);
                  dlt_user_log_write_string(auStack_840,"; MaxClientTimeoutValue: ");
                  dlt_user_log_write_uint(auStack_840,puVar7[6]);
                  dlt_user_log_write_finish(auStack_840);
                }
                if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
                  dlt_log_string(nsm_main_dlt_ctx,4,"; before: ");
                }
              }
              puVar10 = (undefined4 *)puVar7[1];
              pcVar9 = (char *)nsm_main_dlt_ctx._8_4_;
              if (puVar10 != (undefined4 *)0x0) {
                do {
                  while ((pcVar9 != (char *)0x0 && ('\x03' < *pcVar9))) {
                    iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4);
                    if (0 < iVar3) {
                      dlt_user_log_write_string(auStack_840,*puVar10);
                      dlt_user_log_write_finish(auStack_840);
                    }
                    puVar10 = (undefined4 *)puVar10[1];
                    pcVar9 = (char *)nsm_main_dlt_ctx._8_4_;
                    if (puVar10 == (undefined4 *)0x0) goto LAB_000169a8;
                  }
                  puVar10 = (undefined4 *)puVar10[1];
                } while (puVar10 != (undefined4 *)0x0);
              }
LAB_000169a8:
              if ((pcVar9 != (char *)0x0) && ('\x03' < *pcVar9)) {
                dlt_log_string(nsm_main_dlt_ctx,4,"; after: ");
              }
              puVar7 = (undefined4 *)puVar7[2];
              if (puVar7 != (undefined4 *)0x0) {
                do {
                  while (((nsm_main_dlt_ctx._8_4_ != 0 && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)
                          ) && (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4),
                               0 < iVar3))) {
                    dlt_user_log_write_string(auStack_840,*puVar7);
                    dlt_user_log_write_finish(auStack_840);
                    puVar7 = (undefined4 *)puVar7[1];
                    if (puVar7 == (undefined4 *)0x0) goto LAB_00016a30;
                  }
                  puVar7 = (undefined4 *)puVar7[1];
                } while (puVar7 != (undefined4 *)0x0);
              }
            }
LAB_00016a30:
            puVar11 = (undefined4 *)puVar11[1];
          } while (puVar11 != (undefined4 *)0x0);
          if (DAT_00030e7c != (undefined4 *)0x0) {
            puVar11 = DAT_00030e7c;
            do {
              puVar7 = (undefined4 *)g_list_nth_data(DAT_00030e50,*puVar11);
              if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
                 (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar3)) {
                dlt_user_log_write_string(auStack_840,"init_group_thread");
                dlt_user_log_write_string(auStack_840,":");
                dlt_user_log_write_string(auStack_840,*puVar7);
                dlt_user_log_write_finish(auStack_840);
              }
              uVar5 = (*(code *)g_thread_functions_for_glib_use._20_4_)();
              uVar2 = g_thread_functions_for_glib_use._0_4_;
              puVar7[9] = uVar5;
              uVar5 = (*(code *)uVar2)();
              uVar2 = g_thread_functions_for_glib_use._0_4_;
              puVar7[10] = 0;
              puVar7[8] = uVar5;
              uVar5 = (*(code *)uVar2)();
              uVar2 = g_thread_functions_for_glib_use._20_4_;
              puVar7[0xc] = uVar5;
              uVar2 = (*(code *)uVar2)();
              puVar11 = (undefined4 *)puVar11[1];
              puVar7[0xd] = uVar2;
            } while (puVar11 != (undefined4 *)0x0);
          }
        }
        if (DAT_00030e60 == 1) {
          DAT_00030dc4 = 1;
        }
        return 1;
      }
      piVar12 = piVar12 + 1;
      DAT_00030e60 = *piVar12;
      iVar3 = iVar3 + 1;
    } while (DAT_00030e60 != 1);
    if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
      dlt_log_string(nsm_main_dlt_ctx,4,
                     "Cyclic dependencies detected. The shutdown groups will be parsed in the order they appear in the config file."
                    );
    }
    if (0 < DAT_00030e74) {
      iVar3 = 0;
      do {
        DAT_00030e7c = (undefined4 *)g_list_prepend(DAT_00030e7c,iVar3);
        iVar3 = iVar3 + 1;
      } while (iVar3 < DAT_00030e74);
    }
    DAT_00030e7c = (undefined4 *)g_list_reverse(DAT_00030e7c);
    if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\0' < *(char *)nsm_main_dlt_ctx._8_4_)) {
      dlt_log_string(nsm_main_dlt_ctx,1,
                     "Cyclic dependencies detected in the shutdown configuration file. Exiting...");
    }
  }
  else {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,2), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_840,"NSM: Failed to open configuration.");
      dlt_user_log_write_string(auStack_840,"Error: Loading key file failed.");
      dlt_user_log_write_string(auStack_840,"File:");
      dlt_user_log_write_string(auStack_840,"/etc/nsm-shutdown-groups.conf");
      dlt_user_log_write_string(auStack_840,"Reason:");
      dlt_user_log_write_string(auStack_840,*(undefined4 *)(local_848 + 8));
      dlt_user_log_write_finish(auStack_840);
    }
    g_error_free(local_848);
    g_key_file_free(uVar2);
  }
  return 4;
}



//==== nsm_lc_group_set_mode @ 00016cc4 size=1128

undefined4 nsm_lc_group_set_mode(int param_1)

{
  int *piVar1;
  undefined4 uVar2;
  undefined4 *puVar3;
  int iVar4;
  undefined4 *puVar5;
  int iVar6;
  undefined1 auStack_838 [2076];
  
  if (param_1 == DAT_00030e5c) {
    return 1;
  }
  if (param_1 == 1) {
LAB_00016dc8:
    iVar6 = param_1;
  }
  else if (param_1 == 0) {
    iVar6 = 0;
  }
  else {
    if (param_1 == 2) goto LAB_00016dc8;
    if (param_1 == -0x80000000) {
      iVar6 = 3;
    }
    else {
      iVar6 = 4;
    }
  }
  iVar4 = DAT_00030e5c;
  if (DAT_00030e5c != 1) {
    if (DAT_00030e5c == 0) {
      iVar4 = 0;
    }
    else if (DAT_00030e5c != 2) {
      if (DAT_00030e5c != -0x80000000) {
        return 5;
      }
      iVar4 = 3;
    }
  }
  if (iVar6 == 4) {
    return 5;
  }
  iVar6 = *(int *)(&UNK_000245cc + (iVar6 + iVar4 * 4) * 4);
  printf("Action : %d\n",iVar6);
  if (iVar6 != 1) {
    if (iVar6 != 2) {
      return 1;
    }
    piVar1 = DAT_00030e50;
    DAT_00030e5c = param_1;
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar6 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), piVar1 = DAT_00030e50,
       0 < iVar6)) {
      dlt_user_log_write_string(auStack_838,"nsm_lc_group_set_mode");
      dlt_user_log_write_string(auStack_838,": signal_groups_shutdown_state_changed: mode: ");
      dlt_user_log_write_uint(auStack_838,param_1);
      dlt_user_log_write_finish(auStack_838);
      piVar1 = DAT_00030e50;
    }
    for (; piVar1 != (int *)0x0; piVar1 = (int *)piVar1[1]) {
      iVar6 = *piVar1;
      if ((iVar6 != 0) && (*(int *)(iVar6 + 0x28) == 0)) {
        FUN_00014dbc(iVar6 + 0x38);
        FUN_000148e4(iVar6);
        if (g_threads_got_initialized == 0) {
          *(undefined4 *)(iVar6 + 0x40) = 1;
          *(undefined4 *)(iVar6 + 0x3c) = 0;
        }
        else {
          (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(iVar6 + 0x30));
          iVar4 = g_threads_got_initialized;
          *(undefined4 *)(iVar6 + 0x3c) = 0;
          *(undefined4 *)(iVar6 + 0x40) = 1;
          if ((iVar4 != 0) &&
             ((*(code *)g_thread_functions_for_glib_use._28_4_)(*(undefined4 *)(iVar6 + 0x34)),
             g_threads_got_initialized != 0)) {
            (*(code *)g_thread_functions_for_glib_use._12_4_)(*(undefined4 *)(iVar6 + 0x30));
          }
        }
      }
    }
    return 1;
  }
  DAT_00030e5c = param_1;
  if (nsm_main_dlt_ctx._8_4_ != 0) {
    if ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_) {
      iVar6 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4);
      if (0 < iVar6) {
        dlt_user_log_write_string(auStack_838,"nsm_lc_group_set_mode");
        dlt_user_log_write_string(auStack_838,": nsm_lc_group_call_groups: mode: ");
        dlt_user_log_write_uint(auStack_838,param_1);
        dlt_user_log_write_finish(auStack_838);
      }
      DAT_00030e5c = param_1;
      if (nsm_main_dlt_ctx._8_4_ == 0) goto LAB_00016f2c;
    }
    DAT_00030e5c = param_1;
    if (('\x03' < *(char *)nsm_main_dlt_ctx._8_4_) &&
       (iVar6 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), 0 < iVar6)) {
      dlt_user_log_write_string(auStack_838,"nsm_lc_group_call_groups");
      dlt_user_log_write_string(auStack_838,":mode:");
      dlt_user_log_write_uint(auStack_838,param_1);
      dlt_user_log_write_string(auStack_838,"Creating thread pool with ");
      dlt_user_log_write_int(auStack_838,DAT_00030dc4);
      dlt_user_log_write_string(auStack_838," thread(s)");
      dlt_user_log_write_finish(auStack_838);
    }
  }
LAB_00016f2c:
  uVar2 = g_thread_pool_new(FUN_00014e54,0,DAT_00030dc4,1,0);
  if (DAT_00030e7c != (undefined4 *)0x0) {
    puVar5 = DAT_00030e7c;
    do {
      puVar3 = (undefined4 *)g_list_nth_data(DAT_00030e50,*puVar5);
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar6 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), 0 < iVar6)) {
        dlt_user_log_write_string(auStack_838,"Pushing group:");
        dlt_user_log_write_string(auStack_838,*puVar3);
        dlt_user_log_write_string(auStack_838," to thread pool.");
        dlt_user_log_write_finish(auStack_838);
      }
      g_thread_pool_push(uVar2,puVar3,0);
      puVar5 = (undefined4 *)puVar5[1];
    } while (puVar5 != (undefined4 *)0x0);
  }
  g_thread_create_full(FUN_00014868,uVar2,0,0,0,1,0);
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar6 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), 0 < iVar6)) {
    dlt_user_log_write_string(auStack_838,"All threads from thread pool finished their jobs.");
    dlt_user_log_write_finish(auStack_838);
  }
  return 1;
}



//==== nsm_lc_init @ 00017130 size=28

void nsm_lc_init(void)

{
  g_thread_init(0);
  nsm_lc_client_init();
  nsm_lc_group_init();
  nsm_lc_group_load_all();
  return;
}



//==== nsm_lc_deinit @ 0001714c size=16

void nsm_lc_deinit(void)

{
  nsm_lc_client_deinit();
  nsm_lc_group_deinit();
  return;
}



//==== FUN_0001715c @ 0001715c size=44

undefined4 FUN_0001715c(int param_1,int param_2)

{
  int iVar1;
  undefined4 uVar2;
  
  if (*(int *)(param_1 + 0x200) != *(int *)(param_2 + 0x200)) {
    return 0xffffffff;
  }
  iVar1 = g_strcmp0();
  uVar2 = 0;
  if (iVar1 != 0) {
    uVar2 = 0xffffffff;
  }
  return uVar2;
}



//==== FUN_00017188 @ 00017188 size=76

void FUN_00017188(undefined4 param_1)

{
  uint uVar1;
  uint uVar2;
  uint uVar3;
  
  uVar3 = 0;
  do {
    uVar1 = g_strcmp0(param_1,(&DAT_00024d40)[uVar3]);
    uVar3 = uVar3 + 1 & 0xffff;
    uVar2 = 1 - uVar1;
    if (1 < uVar1) {
      uVar2 = 0;
    }
    if (uVar3 < 0xe) {
      uVar1 = (uVar2 ^ 1) & 1;
    }
    else {
      uVar1 = 0;
    }
  } while (uVar1 != 0);
  return;
}



//==== FUN_000171d4 @ 000171d4 size=80

undefined4 FUN_000171d4(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = g_strcmp0(param_1 + 0x100,param_2 + 0x100,param_3,param_4,param_4);
  if (iVar1 == 0) {
    if (*(int *)(param_1 + 0x200) == *(int *)(param_2 + 0x200)) {
      iVar1 = g_strcmp0(param_1,param_2,*(int *)(param_1 + 0x200),*(int *)(param_2 + 0x200),param_4)
      ;
      uVar2 = 0;
      if (iVar1 != 0) {
        uVar2 = 0xffffffff;
      }
      return uVar2;
    }
  }
  return 0xffffffff;
}



//==== FUN_00017224 @ 00017224 size=28

undefined4 FUN_00017224(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = g_strcmp0(param_1 + 0x100,param_2 + 0x100,param_3,param_4,param_4);
  uVar2 = 0;
  if (iVar1 != 0) {
    uVar2 = 0xffffffff;
  }
  return uVar2;
}



//==== FUN_00017350 @ 00017350 size=352

void FUN_00017350(int param_1,int param_2,int param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_828 [2072];
  undefined4 uStack_10;
  
  uStack_10 = param_4;
  if (param_2 == 1) {
    node_state_consumer_emit_session_state_changed
              (DAT_00030e80,param_1,*(undefined4 *)(param_1 + 0x200),
               *(undefined4 *)(param_1 + 0x204));
    if (param_3 != 1) {
      return;
    }
  }
  else if (param_3 != 1) {
    return;
  }
  iVar1 = nsm_nsmc_set_data(3,param_1,0x208,uStack_10);
  if ((((iVar1 != 1) && (nsm_main_dlt_ctx._8_4_ != 0)) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)
      ) && (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar2)) {
    dlt_user_log_write_string
              (auStack_828,"NSM: Failed to inform state machine about changed session state.");
    dlt_user_log_write_string(auStack_828," State machine returned: ");
    dlt_user_log_write_int(auStack_828,iVar1);
    dlt_user_log_write_string(auStack_828," Application: ");
    dlt_user_log_write_string(auStack_828,param_1 + 0x100);
    dlt_user_log_write_string(auStack_828," Session: ");
    dlt_user_log_write_string(auStack_828,param_1);
    dlt_user_log_write_string(auStack_828," Seat: ");
    dlt_user_log_write_int(auStack_828,*(undefined4 *)(param_1 + 0x200));
    dlt_user_log_write_string(auStack_828," Desired state: ");
    dlt_user_log_write_int(auStack_828,*(undefined4 *)(param_1 + 0x204));
    dlt_user_log_write_finish(auStack_828);
  }
  return;
}



//==== nsm_session_init @ 000173a0 size=168

void nsm_session_init(void)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined *puVar4;
  undefined **ppuVar5;
  
  ppuVar5 = (undefined **)0x24d3c;
  DAT_00030e80 = 0;
  DAT_00030e84 = 0;
  DAT_00030e88 = 0;
  do {
    ppuVar5 = ppuVar5 + 1;
    puVar4 = *ppuVar5;
    iVar3 = 1;
    do {
      iVar2 = g_malloc0(0x208);
      g_strlcpy(iVar2,puVar4,0x100);
      g_strlcpy(iVar2 + 0x100,"NodeStateManager",0x100);
      uVar1 = DAT_00030e84;
      *(int *)(iVar2 + 0x200) = iVar3;
      iVar3 = iVar3 + 1;
      *(undefined4 *)(iVar2 + 0x204) = 1;
      DAT_00030e84 = g_slist_append(uVar1,iVar2);
    } while (iVar3 != 6);
  } while (ppuVar5 != &PTR_s_PersistencySession_00024d74);
  DAT_00030e88 = (*(code *)g_thread_functions_for_glib_use._0_4_)();
  return;
}



//==== nsm_session_connect_signals @ 0001744c size=176

void nsm_session_connect_signals(undefined4 param_1)

{
  DAT_00030e80 = param_1;
  g_signal_connect_data(param_1,"handle-register-session",FUN_000178a0,0,0,0);
  g_signal_connect_data(DAT_00030e80,"handle-un-register-session",FUN_00018860,0,0,0);
  g_signal_connect_data(param_1,"handle-get-session-state",FUN_0001844c,0,0,0);
  g_signal_connect_data(param_1,"handle-set-session-state",FUN_000181c0,0,0,0);
  return;
}



//==== nsm_session_register @ 000174fc size=932

undefined4 nsm_session_register(void *param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  void *__dest;
  char *pcVar2;
  undefined4 uVar3;
  int iVar4;
  undefined1 auStack_838 [2072];
  
  iVar4 = (int)param_1 + 0x100;
  iVar1 = g_strcmp0(iVar4,"NodeStateManager");
  if ((iVar1 == 0) || (*(int *)((int)param_1 + 0x204) == 0)) {
    if (nsm_main_dlt_ctx._8_4_ == 0) {
      return 5;
    }
    if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02') {
      return 5;
    }
    iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,2);
    if (iVar1 < 1) {
      return 5;
    }
    pcVar2 = "NSM: Failed to register session. Invalid owner or state.";
  }
  else {
    iVar1 = FUN_00017188(param_1);
    if (iVar1 == 0) {
      if (g_threads_got_initialized != 0) {
        (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030e88);
      }
      iVar1 = g_slist_find_custom(DAT_00030e84,param_1,FUN_0001715c);
      if (iVar1 == 0) {
        __dest = (void *)g_malloc0(0x208);
        memcpy(__dest,param_1,0x208);
        if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
           (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_838,"NSM: Registered session.");
          dlt_user_log_write_string(auStack_838," Name: ");
          dlt_user_log_write_string(auStack_838,param_1);
          dlt_user_log_write_string(auStack_838," Owner: ");
          dlt_user_log_write_string(auStack_838,iVar4);
          dlt_user_log_write_string(auStack_838," Seat: ");
          dlt_user_log_write_int(auStack_838,*(undefined4 *)((int)param_1 + 0x200));
          dlt_user_log_write_string(auStack_838," Initial state: ");
          dlt_user_log_write_int(auStack_838,*(undefined4 *)((int)param_1 + 0x204));
          dlt_user_log_write_finish(auStack_838);
        }
        DAT_00030e84 = g_slist_append(DAT_00030e84,__dest);
        uVar3 = 1;
        FUN_00017350(__dest,param_2,param_3);
      }
      else {
        if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
           (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,3), 0 < iVar1)) {
          dlt_user_log_write_string
                    (auStack_838,"NSM: Failed to register session. Session already exists.");
          dlt_user_log_write_string(auStack_838," Name: ");
          dlt_user_log_write_string(auStack_838,param_1);
          dlt_user_log_write_string(auStack_838," Owner: ");
          dlt_user_log_write_string(auStack_838,iVar4);
          dlt_user_log_write_string(auStack_838," Seat: ");
          dlt_user_log_write_int(auStack_838,*(undefined4 *)((int)param_1 + 0x200));
          dlt_user_log_write_string(auStack_838," Initial state: ");
          dlt_user_log_write_int(auStack_838,*(undefined4 *)((int)param_1 + 0x204));
          dlt_user_log_write_finish(auStack_838);
        }
        uVar3 = 6;
      }
      if (g_threads_got_initialized == 0) {
        return uVar3;
      }
      (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030e88);
      return uVar3;
    }
    if (nsm_main_dlt_ctx._8_4_ == 0) {
      return 5;
    }
    if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02') {
      return 5;
    }
    iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,2);
    if (iVar1 < 1) {
      return 5;
    }
    pcVar2 = "NSM: Failed to register session. Re-Registration of default session not allowed.";
  }
  dlt_user_log_write_string(auStack_838,pcVar2);
  dlt_user_log_write_string(auStack_838," Name: ");
  dlt_user_log_write_string(auStack_838,param_1);
  dlt_user_log_write_string(auStack_838," Owner: ");
  dlt_user_log_write_string(auStack_838,iVar4);
  dlt_user_log_write_string(auStack_838," Seat: ");
  dlt_user_log_write_int(auStack_838,*(undefined4 *)((int)param_1 + 0x200));
  dlt_user_log_write_string(auStack_838," Initial state: ");
  dlt_user_log_write_int(auStack_838,*(undefined4 *)((int)param_1 + 0x204));
  dlt_user_log_write_finish(auStack_838);
  return 5;
}



//==== FUN_000178a0 @ 000178a0 size=376

undefined4
FUN_000178a0(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,int param_5
            ,undefined4 param_6)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 auStack_830 [256];
  undefined1 auStack_730 [256];
  int local_630;
  undefined4 local_62c;
  
  iVar1 = g_utf8_strlen(param_3,0xffffffff);
  iVar2 = g_utf8_strlen(param_4,0xffffffff);
  if (iVar2 < 0x100) {
    iVar2 = iVar1;
  }
  if ((iVar2 < 0x100) && (param_5 - 1U < 5)) {
    g_strlcpy(auStack_830,param_3,0x100);
    g_strlcpy(auStack_730,param_4,0x100);
    local_630 = param_5;
    local_62c = param_6;
    uVar3 = nsm_session_register(auStack_830,1,1);
  }
  else {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"NSM: Failed to register session. Invalid parameter.");
      dlt_user_log_write_string(auStack_830,"Name:");
      dlt_user_log_write_string(auStack_830,param_3);
      dlt_user_log_write_string(auStack_830,"Owner:");
      dlt_user_log_write_string(auStack_830,param_4);
      dlt_user_log_write_string(auStack_830,"Seat:");
      dlt_user_log_write_int(auStack_830,param_5);
      dlt_user_log_write_string(auStack_830,"Initial state:");
      dlt_user_log_write_int(auStack_830,param_6);
      dlt_user_log_write_finish(auStack_830);
    }
    uVar3 = 5;
  }
  node_state_consumer_complete_register_session(param_1,param_2,uVar3);
  return 1;
}



//==== nsm_session_set_state @ 00017a18 size=1960

undefined4 nsm_session_set_state(int param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  int *piVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  undefined1 auStack_840 [2076];
  
  iVar4 = param_1 + 0x100;
  iVar1 = g_strcmp0(iVar4,"NodeStateManager");
  if (((iVar1 == 0) || (*(int *)(param_1 + 0x204) == 0)) || (4 < *(int *)(param_1 + 0x200) - 1U)) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_840,"NSM: Failed to change session state. Invalid paramter.");
      dlt_user_log_write_string(auStack_840," Application: ");
      dlt_user_log_write_string(auStack_840,iVar4);
      dlt_user_log_write_string(auStack_840," Session: ");
      dlt_user_log_write_string(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840," Seat: ");
      dlt_user_log_write_int(auStack_840,*(undefined4 *)(param_1 + 0x200));
      dlt_user_log_write_string(auStack_840," Desired state: ");
      dlt_user_log_write_int(auStack_840,*(undefined4 *)(param_1 + 0x204));
      dlt_user_log_write_finish(auStack_840);
    }
    return 5;
  }
  iVar1 = FUN_00017188(param_1);
  if (iVar1 == 1) {
    if (g_threads_got_initialized != 0) {
      (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030e88);
    }
    piVar2 = (int *)g_slist_find_custom(DAT_00030e84,param_1,FUN_0001715c);
    if (piVar2 == (int *)0x0) {
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_840,"NSM: Critical error. Default session not found in session list!");
        dlt_user_log_write_string(auStack_840," Application: ");
        dlt_user_log_write_string(auStack_840,iVar4);
        dlt_user_log_write_string(auStack_840," Session: ");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840," Seat: ");
        dlt_user_log_write_int(auStack_840,*(undefined4 *)(param_1 + 0x200));
        dlt_user_log_write_string(auStack_840," Desired state: ");
        dlt_user_log_write_int(auStack_840,*(undefined4 *)(param_1 + 0x204));
        dlt_user_log_write_finish(auStack_840);
      }
      uVar3 = 4;
      goto LAB_00017ba8;
    }
    iVar5 = *piVar2;
    iVar6 = iVar5 + 0x100;
    iVar1 = g_strcmp0(iVar6,iVar4);
    if (iVar1 != 0) {
      iVar1 = g_strcmp0(iVar6,"NodeStateManager");
      if (iVar1 == 0) {
        if (*(int *)(param_1 + 0x204) == 1) {
          if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
             (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar1)) {
            dlt_user_log_write_string
                      (auStack_840,
                       "NSM: Failed to enable default session. Passed state is \'inactive\'. ");
            dlt_user_log_write_string(auStack_840," Session: ");
            dlt_user_log_write_string(auStack_840,param_1);
            dlt_user_log_write_string(auStack_840," Seat: ");
            dlt_user_log_write_int(auStack_840,*(undefined4 *)(param_1 + 0x200));
            dlt_user_log_write_string(auStack_840," Owning     application: ");
            dlt_user_log_write_string(auStack_840,iVar6);
            dlt_user_log_write_string(auStack_840," Requesting application: ");
            dlt_user_log_write_string(auStack_840,iVar4);
            dlt_user_log_write_finish(auStack_840);
          }
          uVar3 = 5;
        }
        else {
          g_strlcpy(iVar6,iVar4,0x100);
          if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
             (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar1)) {
            dlt_user_log_write_string(auStack_840,"NSM: Changed default session\'s state.");
            dlt_user_log_write_string(auStack_840," Application: ");
            dlt_user_log_write_string(auStack_840,iVar6);
            dlt_user_log_write_string(auStack_840," Session: ");
            dlt_user_log_write_string(auStack_840,iVar5);
            dlt_user_log_write_string(auStack_840," Seat: ");
            dlt_user_log_write_int(auStack_840,*(undefined4 *)(iVar5 + 0x200));
            dlt_user_log_write_string(auStack_840," Old state: ");
            dlt_user_log_write_int(auStack_840,*(undefined4 *)(iVar5 + 0x204));
            dlt_user_log_write_string(auStack_840," New state: ");
            dlt_user_log_write_int(auStack_840,*(undefined4 *)(param_1 + 0x204));
            dlt_user_log_write_finish(auStack_840);
          }
          uVar3 = 1;
          *(undefined4 *)(iVar5 + 0x204) = *(undefined4 *)(param_1 + 0x204);
          FUN_00017350(iVar5,param_2,param_3);
        }
      }
      else {
        if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
           (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,2), 0 < iVar1)) {
          dlt_user_log_write_string
                    (auStack_840,
                     "NSM: Failed to set default session state. Session has another owner.");
          dlt_user_log_write_string(auStack_840," Session: ");
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840," Seat: ");
          dlt_user_log_write_int(auStack_840,*(undefined4 *)(param_1 + 0x200));
          dlt_user_log_write_string(auStack_840," Owning     application: ");
          dlt_user_log_write_string(auStack_840,iVar6);
          dlt_user_log_write_string(auStack_840," Requesting application: ");
          dlt_user_log_write_string(auStack_840,iVar4);
          dlt_user_log_write_finish(auStack_840);
        }
        uVar3 = 2;
      }
      goto LAB_00017ba8;
    }
    iVar1 = *(int *)(param_1 + 0x204);
    if (*(int *)(iVar5 + 0x204) != iVar1) {
      if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
        iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"NSM: Changed default session\'s state.");
          dlt_user_log_write_string(auStack_840," Application: ");
          dlt_user_log_write_string(auStack_840,iVar6);
          dlt_user_log_write_string(auStack_840," Session: ");
          dlt_user_log_write_string(auStack_840,iVar5);
          dlt_user_log_write_string(auStack_840," Seat: ");
          dlt_user_log_write_int(auStack_840,*(undefined4 *)(iVar5 + 0x200));
          dlt_user_log_write_string(auStack_840," Old state: ");
          dlt_user_log_write_int(auStack_840,*(undefined4 *)(iVar5 + 0x204));
          dlt_user_log_write_string(auStack_840," New state: ");
          dlt_user_log_write_int(auStack_840,*(undefined4 *)(param_1 + 0x204));
          dlt_user_log_write_finish(auStack_840);
        }
        iVar1 = *(int *)(param_1 + 0x204);
      }
      *(int *)(iVar5 + 0x204) = iVar1;
      FUN_00017350(iVar5,param_2,param_3);
      if (*(int *)(iVar5 + 0x204) == 1) {
        g_strlcpy(iVar6,"NodeStateManager",0x100);
        uVar3 = 1;
        goto LAB_00017ba8;
      }
    }
  }
  else {
    if (g_threads_got_initialized != 0) {
      (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030e88);
    }
    piVar2 = (int *)g_slist_find_custom(DAT_00030e84,param_1,FUN_000171d4);
    if (piVar2 == (int *)0x0) {
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"NSM: Failed to set session state. Session unknown.");
        dlt_user_log_write_string(auStack_840," Application: ");
        dlt_user_log_write_string(auStack_840,iVar4);
        dlt_user_log_write_string(auStack_840," Session: ");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840," Seat: ");
        dlt_user_log_write_int(auStack_840,*(undefined4 *)(param_1 + 0x200));
        dlt_user_log_write_string(auStack_840," Desired state: ");
        dlt_user_log_write_int(auStack_840,*(undefined4 *)(param_1 + 0x204));
        dlt_user_log_write_finish(auStack_840);
      }
      uVar3 = 6;
      goto LAB_00017ba8;
    }
    iVar1 = *piVar2;
    if (*(int *)(iVar1 + 0x204) != *(int *)(param_1 + 0x204)) {
      *(int *)(iVar1 + 0x204) = *(int *)(param_1 + 0x204);
      FUN_00017350(iVar1,param_2,param_3);
    }
  }
  uVar3 = 1;
LAB_00017ba8:
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030e88);
  }
  return uVar3;
}



//==== FUN_000181c0 @ 000181c0 size=340

undefined4
FUN_000181c0(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
            undefined4 param_5,undefined4 param_6)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 auStack_a38 [256];
  undefined1 auStack_938 [256];
  undefined4 local_838;
  undefined4 local_834;
  undefined1 auStack_830 [2072];
  
  memset(auStack_a38,0,0x208);
  iVar1 = g_utf8_strlen(param_3,0xffffffff);
  iVar2 = g_utf8_strlen(param_4,0xffffffff);
  if (iVar2 < 0x100) {
    iVar2 = iVar1;
  }
  if (iVar2 < 0x100) {
    g_strlcpy(auStack_a38,param_3,0x100);
    g_strlcpy(auStack_938,param_4,0x100);
    local_838 = param_5;
    local_834 = param_6;
    uVar3 = nsm_session_set_state(auStack_a38,1,1);
  }
  else {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"NSM: Failed to set session state. Invalid parameter.");
      dlt_user_log_write_string(auStack_830," Name: ");
      dlt_user_log_write_string(auStack_830,param_3);
      dlt_user_log_write_string(auStack_830," Owner: ");
      dlt_user_log_write_string(auStack_830,param_4);
      dlt_user_log_write_string(auStack_830," Seat: ");
      dlt_user_log_write_int(auStack_830,param_5);
      dlt_user_log_write_finish(auStack_830);
    }
    uVar3 = 5;
  }
  node_state_consumer_complete_set_session_state(param_1,param_2,uVar3);
  return 1;
}



//==== nsm_session_get_state @ 00018314 size=312

undefined4 nsm_session_get_state(int param_1)

{
  int *piVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 auStack_830 [2076];
  
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030e88);
  }
  piVar1 = (int *)g_slist_find_custom(DAT_00030e84,param_1,FUN_0001715c);
  if (piVar1 == (int *)0x0) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,3), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_830,"NSM: Failed to retrieve session state. Unknown session.");
      dlt_user_log_write_string(auStack_830," Session: ");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_string(auStack_830," Seat: ");
      dlt_user_log_write_int(auStack_830,*(undefined4 *)(param_1 + 0x200));
      dlt_user_log_write_finish(auStack_830);
    }
    uVar3 = 6;
  }
  else {
    uVar3 = 1;
    *(undefined4 *)(param_1 + 0x204) = *(undefined4 *)(*piVar1 + 0x204);
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030e88);
  }
  return uVar3;
}



//==== FUN_0001844c @ 0001844c size=280

undefined4 FUN_0001844c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_a38 [512];
  undefined4 local_838;
  undefined4 local_834;
  undefined1 auStack_830 [2076];
  
  memset(auStack_a38,0,0x208);
  iVar1 = g_utf8_strlen(param_3,0xffffffff);
  if (iVar1 < 0x100) {
    local_838 = param_4;
    g_strlcpy(auStack_a38,param_3,0x100);
    uVar2 = nsm_session_get_state(auStack_a38);
  }
  else if (nsm_main_dlt_ctx._8_4_ == 0) {
    uVar2 = 5;
    local_834 = 0;
  }
  else {
    if (('\x01' < *(char *)nsm_main_dlt_ctx._8_4_) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_830,"NSM: Failed to get session state. The session name is to long.");
      dlt_user_log_write_string(auStack_830," Name: ");
      dlt_user_log_write_string(auStack_830,param_3);
      dlt_user_log_write_string(auStack_830," Seat: ");
      dlt_user_log_write_int(auStack_830,param_4);
      dlt_user_log_write_finish(auStack_830);
    }
    uVar2 = 5;
    local_834 = 0;
  }
  node_state_consumer_complete_get_session_state(param_1,param_2,local_834,uVar2);
  return 1;
}



//==== nsm_session_unregister @ 00018564 size=764

undefined4 nsm_session_unregister(int param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  int *piVar2;
  int iVar3;
  undefined4 uVar4;
  undefined1 auStack_830 [2072];
  
  iVar1 = FUN_00017188();
  if (iVar1 == 0) {
    if (g_threads_got_initialized != 0) {
      (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030e88);
    }
    piVar2 = (int *)g_slist_find_custom(DAT_00030e84,param_1,FUN_000171d4);
    if (piVar2 == (int *)0x0) {
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,3), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"NSM: Failed to unregister session. Session unknown.")
        ;
        dlt_user_log_write_string(auStack_830," Name: ");
        dlt_user_log_write_string(auStack_830,param_1);
        dlt_user_log_write_string(auStack_830," Owner: ");
        dlt_user_log_write_string(auStack_830,param_1 + 0x100);
        dlt_user_log_write_string(auStack_830," Seat: ");
        dlt_user_log_write_int(auStack_830,*(undefined4 *)(param_1 + 0x200));
        dlt_user_log_write_finish(auStack_830);
      }
      uVar4 = 6;
    }
    else {
      iVar1 = *piVar2;
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_830,"NSM: Unregistered session.");
        dlt_user_log_write_string(auStack_830," Name: ");
        dlt_user_log_write_string(auStack_830,iVar1);
        dlt_user_log_write_string(auStack_830," Owner: ");
        dlt_user_log_write_string(auStack_830,iVar1 + 0x100);
        dlt_user_log_write_string(auStack_830," Seat: ");
        dlt_user_log_write_int(auStack_830,*(undefined4 *)(iVar1 + 0x200));
        dlt_user_log_write_string(auStack_830," Last state: ");
        dlt_user_log_write_int(auStack_830,*(undefined4 *)(iVar1 + 0x204));
        dlt_user_log_write_finish(auStack_830);
      }
      *(undefined4 *)(iVar1 + 0x204) = 0;
      uVar4 = 1;
      FUN_00017350(iVar1,param_2,param_3);
      g_free(iVar1);
      DAT_00030e84 = g_slist_remove(DAT_00030e84,iVar1);
    }
    if (g_threads_got_initialized != 0) {
      (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030e88);
      return uVar4;
    }
  }
  else {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_830,"NSM: Failed to unregister session. The session is a platform session."
                );
      dlt_user_log_write_string(auStack_830," Name: ");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_string(auStack_830," Owner: ");
      dlt_user_log_write_string(auStack_830,param_1 + 0x100);
      dlt_user_log_write_string(auStack_830," Seat: ");
      dlt_user_log_write_int(auStack_830,*(undefined4 *)(param_1 + 0x200));
      dlt_user_log_write_finish(auStack_830);
    }
    uVar4 = 6;
  }
  return uVar4;
}



//==== FUN_00018860 @ 00018860 size=332

undefined4
FUN_00018860(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
            undefined4 param_5)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 auStack_a38 [256];
  undefined1 auStack_938 [256];
  undefined4 local_838;
  undefined1 auStack_830 [2072];
  
  memset(auStack_a38,0,0x208);
  iVar1 = g_utf8_strlen(param_3,0xffffffff);
  iVar2 = g_utf8_strlen(param_4,0xffffffff);
  if (iVar2 < 0x100) {
    iVar2 = iVar1;
  }
  if (iVar2 < 0x100) {
    local_838 = param_5;
    g_strlcpy(auStack_a38,param_3,0x100);
    g_strlcpy(auStack_938,param_4,0x100);
    uVar3 = nsm_session_unregister(auStack_a38,1,1);
  }
  else {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_830,
                 "NSM: Failed to unregister session. The session or owner name is to long.");
      dlt_user_log_write_string(auStack_830," Name: ");
      dlt_user_log_write_string(auStack_830,param_3);
      dlt_user_log_write_string(auStack_830," Owner: ");
      dlt_user_log_write_string(auStack_830,param_4);
      dlt_user_log_write_string(auStack_830," Seat: ");
      dlt_user_log_write_int(auStack_830,param_5);
      dlt_user_log_write_finish(auStack_830);
    }
    uVar3 = 5;
  }
  node_state_consumer_complete_un_register_session(param_1,param_2,uVar3);
  return 1;
}



//==== nsm_session_disable_for_app @ 000189ac size=608

void nsm_session_disable_for_app(undefined4 param_1)

{
  int *piVar1;
  int iVar2;
  int iVar3;
  undefined1 auStack_a38 [256];
  undefined1 auStack_938 [264];
  undefined1 auStack_830 [2076];
  
  memset(auStack_a38,0,0x208);
  g_strlcpy(auStack_938,param_1,0x100);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030e88);
  }
  piVar1 = (int *)g_slist_find_custom(DAT_00030e84,auStack_a38,FUN_00017224);
  if (piVar1 == (int *)0x0) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_830,"NSM: There had been no registered sessions.");
      dlt_user_log_write_string(auStack_830," Application: ");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    do {
      iVar3 = *piVar1;
      *(undefined4 *)(iVar3 + 0x204) = 0;
      FUN_00017350(iVar3,1,1);
      if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
        iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_830,"NSM: A session has become invalid, because an application failed."
                    );
          dlt_user_log_write_string(auStack_830," Application: ");
          dlt_user_log_write_string(auStack_830,iVar3 + 0x100);
          dlt_user_log_write_string(auStack_830," Session: ");
          dlt_user_log_write_string(auStack_830,iVar3);
          dlt_user_log_write_string(auStack_830," Seat: ");
          dlt_user_log_write_int(auStack_830,*(undefined4 *)(iVar3 + 0x200));
          dlt_user_log_write_string(auStack_830," State: ");
          dlt_user_log_write_int(auStack_830,*(undefined4 *)(iVar3 + 0x204));
          dlt_user_log_write_finish(auStack_830);
        }
      }
      iVar2 = FUN_00017188(iVar3);
      if (iVar2 == 1) {
        g_strlcpy(iVar3 + 0x100,"NodeStateManager",0x100);
      }
      else {
        DAT_00030e84 = g_slist_remove(DAT_00030e84,iVar3);
        g_free(iVar3);
      }
      piVar1 = (int *)g_slist_find_custom(DAT_00030e84,auStack_a38,FUN_00017224);
    } while (piVar1 != (int *)0x0);
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030e88);
  }
  return;
}



//==== nsm_session_deinit @ 00018c0c size=92

void nsm_session_deinit(void)

{
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._16_4_)(DAT_00030e88);
  }
  g_slist_free_full(DAT_00030e84,0xf800);
  return;
}



//==== nsm_states_init @ 00018c5c size=76

void nsm_states_init(void)

{
  DAT_00030e90 = 0;
  DAT_00030e94 = 0;
  DAT_00030e8c = 0;
  DAT_00030e98 = (*(code *)g_thread_functions_for_glib_use._0_4_)();
  DAT_00030e9c = (*(code *)g_thread_functions_for_glib_use._0_4_)();
  DAT_00030ea0 = (*(code *)g_thread_functions_for_glib_use._0_4_)();
  return;
}



//==== nsm_states_connect_signals @ 00018ca8 size=228

void nsm_states_connect_signals(undefined4 param_1,undefined4 param_2)

{
  DAT_00030e8c = g_object_ref(param_2);
  g_signal_connect_data(param_1,"handle-set-boot-mode",FUN_0001977c,0,0,0);
  g_signal_connect_data(param_1,"handle-set-node-state",FUN_000191dc,0,0,0);
  g_signal_connect_data(param_1,"handle-set-application-mode",FUN_00019dbc,0,0,0);
  g_signal_connect_data(param_2,"handle-get-node-state",FUN_0001929c,0,0,0);
  g_signal_connect_data(param_2,"handle-get-application-mode",FUN_00019a10,0,0,0);
  return;
}



//==== nsm_states_set_shutdown_reason @ 00018d8c size=400

undefined4 nsm_states_set_shutdown_reason(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  int local_82c;
  undefined1 auStack_828 [2072];
  
  local_82c = param_1;
  if (5 < param_1 - 1U) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_828,"NSM: Failed to change ShutdownReason. Invalid parameter.");
      dlt_user_log_write_string(auStack_828," Old ShutdownReason: ");
      dlt_user_log_write_int(auStack_828,0);
      dlt_user_log_write_string(auStack_828," Desired ShutdownReason: ");
      dlt_user_log_write_int(auStack_828,local_82c);
      dlt_user_log_write_finish(auStack_828);
    }
    return 5;
  }
  iVar1 = node_state_consumer_get_shutdown_reason(DAT_00030e8c);
  if (local_82c != iVar1) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_828,"NSM: Changed ShutdownReason.");
      dlt_user_log_write_string(auStack_828," Old ShutdownReason: ");
      dlt_user_log_write_int(auStack_828,iVar1);
      dlt_user_log_write_string(auStack_828," New ShutdownReason: ");
      dlt_user_log_write_int(auStack_828,local_82c);
      dlt_user_log_write_finish(auStack_828);
    }
    node_state_consumer_set_shutdown_reason(DAT_00030e8c,local_82c);
    if (param_2 == 1) {
      nsm_nsmc_set_data(4,&local_82c,4);
      return 1;
    }
  }
  return 1;
}



//==== nsm_states_set_node_state @ 00018f1c size=704

undefined4 nsm_states_set_node_state(uint param_1,int param_2,int param_3)

{
  int iVar1;
  bool bVar2;
  uint local_834;
  undefined1 auStack_830 [2076];
  
  local_834 = param_1;
  if (9 < param_1 - 1) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"NSM: Failed to change NodeState. Invalid parameter.");
      dlt_user_log_write_string(auStack_830," Old NodeState: ");
      dlt_user_log_write_int(auStack_830,DAT_00030e90);
      dlt_user_log_write_string(auStack_830," Desired NodeState: ");
      dlt_user_log_write_int(auStack_830,local_834);
      dlt_user_log_write_finish(auStack_830);
    }
    return 5;
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030e98);
  }
  if ((((param_3 == 1) && (DAT_00030e90 - 6 < 5)) && ((1 << (DAT_00030e90 - 6 & 0xff) & 0x17U) != 0)
      ) || (local_834 == DAT_00030e90)) {
    if (g_threads_got_initialized == 0) {
      return 1;
    }
    (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030e98);
    return 1;
  }
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"NSM: Changed NodeState.");
    dlt_user_log_write_string(auStack_830," Old NodeState: ");
    dlt_user_log_write_int(auStack_830,DAT_00030e90);
    dlt_user_log_write_string(auStack_830," New NodeState: ");
    dlt_user_log_write_int(auStack_830,local_834);
    dlt_user_log_write_finish(auStack_830);
  }
  bVar2 = 9 < DAT_00030e90;
  if (DAT_00030e90 != 10) {
    bVar2 = 1 < DAT_00030e90 - 6;
  }
  if ((!bVar2 || (DAT_00030e90 == 10 || DAT_00030e90 - 6 == 2)) && (2 < local_834 - 6)) {
    if (local_834 == 10) goto LAB_00018fb8;
    pclLifecycleSet(0);
    nsm_lc_group_set_mode(0x80000000);
  }
  if (local_834 == 6) {
    nsm_lc_group_set_mode(1);
  }
  else if (local_834 == 8) {
    nsm_lc_group_set_mode(2);
  }
LAB_00018fb8:
  DAT_00030e90 = local_834;
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030e98);
  }
  if (param_2 == 1) {
    node_state_consumer_emit_node_state(DAT_00030e8c,local_834);
  }
  if (param_3 == 1) {
    nsm_nsmc_set_data(1,&local_834,4);
    return 1;
  }
  return 1;
}



//==== FUN_000191dc @ 000191dc size=52

undefined4 FUN_000191dc(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  uVar1 = nsm_states_set_node_state(param_3,1,1,param_4,param_4);
  node_state_lifecycle_control_complete_set_node_state(param_1,param_2,uVar1);
  return 1;
}



//==== nsm_states_get_node_state @ 00019210 size=140

undefined4 nsm_states_get_node_state(undefined4 *param_1)

{
  bool bVar1;
  
  if (param_1 == (undefined4 *)0x0) {
    return 5;
  }
  if (g_threads_got_initialized == 0) {
    *param_1 = DAT_00030e90;
    return 1;
  }
  (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030e98);
  bVar1 = g_threads_got_initialized == 0;
  *param_1 = DAT_00030e90;
  if (bVar1) {
    return 1;
  }
  (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030e98);
  return 1;
}



//==== FUN_0001929c @ 0001929c size=68

undefined4 FUN_0001929c(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 local_14 [2];
  
  local_14[0] = 0;
  uVar1 = nsm_states_get_node_state(local_14);
  node_state_consumer_complete_get_node_state(param_1,param_2,local_14[0],uVar1);
  return 1;
}



//==== nsm_states_change_boot_mode @ 000192e0 size=1180

undefined4 nsm_states_change_boot_mode(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  int local_844;
  int local_840;
  int local_83c;
  undefined1 auStack_838 [2076];
  
  local_840 = 0;
  local_844 = param_1;
  if (3 < param_1 - 1U) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"NSM: Failed to change BootMode.");
      dlt_user_log_write_string(auStack_838,"Error:");
      dlt_user_log_write_string(auStack_838,"Invalid parameter.");
      dlt_user_log_write_string(auStack_838,"BootMode:");
      dlt_user_log_write_int(auStack_838,local_844);
      dlt_user_log_write_finish(auStack_838);
    }
    return 5;
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030e9c);
  }
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_838,"NSM: Reading BootMode from persistence.");
    dlt_user_log_write_finish(auStack_838);
  }
  nsm_data_init();
  iVar1 = pclKeyReadData(0,"ERG_OIP_NSM_NODE_BOOTMODE",0,0,&local_840,4);
  if (iVar1 == 4) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"NSM: Read BootMode.");
      dlt_user_log_write_string(auStack_838,"BootMode:");
      dlt_user_log_write_int(auStack_838,local_840);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  else {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"NSM: Failed to read BootMode.");
      dlt_user_log_write_string(auStack_838,"Error: Unexpected PCL return.");
      dlt_user_log_write_string(auStack_838,"Return:");
      dlt_user_log_write_int(auStack_838,iVar1);
      dlt_user_log_write_finish(auStack_838);
    }
    local_840 = node_state_consumer_get_boot_mode(DAT_00030e8c);
  }
  if (local_844 != local_840) {
    local_83c = local_844;
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"NSM: Writing new BootMode to persistence.");
      dlt_user_log_write_finish(auStack_838);
    }
    nsm_data_init();
    iVar1 = pclKeyWriteData(0,"ERG_OIP_NSM_NODE_BOOTMODE",0,0,&local_83c,4);
    if (iVar1 != 4) {
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_838,"NSM: Failed to persist BootMode.");
        dlt_user_log_write_string(auStack_838,"Error: Unexpected PCL return.");
        dlt_user_log_write_string(auStack_838,"Return:");
        dlt_user_log_write_int(auStack_838,iVar1);
        dlt_user_log_write_finish(auStack_838);
      }
      uVar3 = 4;
      goto LAB_00019414;
    }
    node_state_consumer_set_boot_mode(DAT_00030e8c,local_844);
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_838,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"NSM: Changed BootMode.");
      dlt_user_log_write_string(auStack_838," Old BootMode: ");
      dlt_user_log_write_int(auStack_838,local_840);
      dlt_user_log_write_string(auStack_838," New BootMode: ");
      dlt_user_log_write_int(auStack_838,local_844);
      dlt_user_log_write_finish(auStack_838);
    }
    if (param_2 == 1) {
      nsm_nsmc_set_data(5,&local_844,4);
      uVar3 = 1;
      goto LAB_00019414;
    }
  }
  uVar3 = 1;
LAB_00019414:
  if (g_threads_got_initialized == 0) {
    return uVar3;
  }
  (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030e9c);
  return uVar3;
}



//==== FUN_0001977c @ 0001977c size=48

undefined4 FUN_0001977c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  uVar1 = nsm_states_change_boot_mode(param_3,1,param_3,param_4,param_4);
  node_state_lifecycle_control_complete_set_boot_mode(param_1,param_2,uVar1);
  return 1;
}



//==== nsm_states_get_application_mode @ 000197ac size=612

undefined4 nsm_states_get_application_mode(undefined4 *param_1)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 auStack_830 [2072];
  
  if (param_1 == (undefined4 *)0x0) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"NSM: Failed to read ApplicationMode.");
      dlt_user_log_write_string(auStack_830,"Error: Pointer to store application mode is NULL.");
      dlt_user_log_write_finish(auStack_830);
    }
    return 5;
  }
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"NSM: Reading ApplicationMode from persistence.");
    dlt_user_log_write_finish(auStack_830);
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030ea0);
  }
  nsm_data_init();
  uVar3 = 4;
  iVar1 = pclKeyReadData(0,"ERG_PKV_NSM_CURRENT_APPMODE",0,0,param_1,4);
  if (iVar1 == 4) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"NSM: Read ApplicationMode.");
      dlt_user_log_write_string(auStack_830,"ApplicationMode:");
      dlt_user_log_write_int(auStack_830,*param_1);
      dlt_user_log_write_finish(auStack_830);
    }
    uVar3 = 1;
  }
  else if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) {
    iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_830,"NSM: Failed to read ApplicationMode.");
      dlt_user_log_write_string(auStack_830,"Error: Unexpected PCL return.");
      dlt_user_log_write_string(auStack_830,"Return:");
      dlt_user_log_write_int(auStack_830,iVar1);
      dlt_user_log_write_finish(auStack_830);
    }
    uVar3 = 4;
  }
  if (g_threads_got_initialized == 0) {
    return uVar3;
  }
  (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030ea0);
  return uVar3;
}



//==== FUN_00019a10 @ 00019a10 size=68

undefined4 FUN_00019a10(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 local_14 [2];
  
  local_14[0] = 0;
  uVar1 = nsm_states_get_application_mode(local_14);
  node_state_consumer_complete_get_application_mode(param_1,param_2,local_14[0],uVar1);
  return 1;
}



//==== nsm_states_set_application_mode @ 00019a54 size=868

undefined4 nsm_states_set_application_mode(int param_1,int param_2,int param_3)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 local_844 [4];
  undefined1 auStack_840 [2076];
  
  if (4 < param_1 - 1U) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"NSM: Failed to change ApplicationMode.");
      dlt_user_log_write_string(auStack_840,"Error:");
      dlt_user_log_write_string(auStack_840,"Invalid parameter.");
      dlt_user_log_write_string(auStack_840,"Old AppMode:");
      dlt_user_log_write_int(auStack_840,DAT_00030e94);
      dlt_user_log_write_string(auStack_840,"New AppMode:");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_finish(auStack_840);
    }
    return 5;
  }
  if (g_threads_got_initialized == 0) {
    if (DAT_00030e94 == param_1) {
      uVar3 = 1;
      goto LAB_00019c28;
    }
  }
  else {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(DAT_00030ea0);
    if (DAT_00030e94 == param_1) {
      uVar3 = 1;
      goto LAB_00019c28;
    }
  }
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_840,"NSM: Writing new ApplicationMode to persistence.");
    dlt_user_log_write_finish(auStack_840);
  }
  nsm_data_init();
  uVar3 = 4;
  iVar1 = pclKeyWriteData(0,"ERG_OIP_NSM_NODE_APPMODE",0,0,local_844,4);
  if (iVar1 == 4) {
    uVar3 = 1;
LAB_00019b84:
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"NSM: Changed ApplicationMode.");
      dlt_user_log_write_string(auStack_840,"Old AppMode:");
      dlt_user_log_write_int(auStack_840,DAT_00030e94);
      dlt_user_log_write_string(auStack_840,"New AppMode:");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) {
    iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_840,2);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"NSM: Failed to persist ApplicationMode.");
      dlt_user_log_write_string(auStack_840,"Error: Unexpected PCL return.");
      dlt_user_log_write_string(auStack_840,"Return:");
      dlt_user_log_write_int(auStack_840,iVar1);
      dlt_user_log_write_finish(auStack_840);
    }
    uVar3 = 4;
    goto LAB_00019b84;
  }
  DAT_00030e94 = param_1;
  if (param_2 == 1) {
    node_state_consumer_emit_node_application_mode(DAT_00030e8c);
  }
  if (param_3 == 1) {
    nsm_nsmc_set_data(0,&DAT_00030e94,4);
  }
LAB_00019c28:
  if (g_threads_got_initialized == 0) {
    return uVar3;
  }
  (*(code *)g_thread_functions_for_glib_use._12_4_)(DAT_00030ea0);
  return uVar3;
}



//==== FUN_00019dbc @ 00019dbc size=52

undefined4 FUN_00019dbc(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  uVar1 = nsm_states_set_application_mode(param_3,1,1,param_4,param_4);
  node_state_lifecycle_control_complete_set_application_mode(param_1,param_2,uVar1);
  return 1;
}



//==== nsm_states_set_node_to_shutdown @ 00019df0 size=152

void nsm_states_set_node_to_shutdown(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string
              (auStack_820,
               "NSM: Informed all registered clients about \'shutdown\'. Set NodeState to \'shutdown\'."
              );
    dlt_user_log_write_finish(auStack_820);
  }
  pclLifecycleSet(1);
  DAT_00030e90 = 10;
  nsm_nsmc_set_data(1,&DAT_00030e90,4);
  node_state_consumer_emit_node_state(DAT_00030e8c,DAT_00030e90);
  return;
}



//==== nsm_states_deinit @ 00019e88 size=228

void nsm_states_deinit(void)

{
  if (DAT_00030e98 != 0) {
    if (g_threads_got_initialized != 0) {
      (*(code *)g_thread_functions_for_glib_use._16_4_)();
    }
    DAT_00030e98 = 0;
  }
  if (DAT_00030e9c != 0) {
    if (g_threads_got_initialized != 0) {
      (*(code *)g_thread_functions_for_glib_use._16_4_)();
    }
    DAT_00030e9c = 0;
  }
  if (DAT_00030e8c != 0) {
    g_object_unref();
    DAT_00030e8c = 0;
  }
  if (DAT_00030ea0 == 0) {
    return;
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._16_4_)();
  }
  DAT_00030ea0 = 0;
  return;
}



//==== FUN_00019f6c @ 00019f6c size=60

undefined4 FUN_00019f6c(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  
  iVar1 = (*DAT_00030ea8)();
  node_state_lifecycle_control_complete_check_luc_required(param_1,param_2,iVar1 == 1);
  return 1;
}



//==== nsm_nsmc_load_machine @ 0001a07c size=1616

bool nsm_nsmc_load_machine(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  char *pcVar4;
  int local_82c;
  undefined1 auStack_828 [2072];
  
  local_82c = 0;
  uVar1 = g_key_file_new();
  g_key_file_load_from_file(uVar1,"/etc/node-state-manager.conf",0,&local_82c);
  if (local_82c == 0) {
    uVar2 = g_key_file_get_string(uVar1,"machine","nsmc_path",&local_82c);
    if (local_82c != 0) {
      uVar2 = g_strdup("/usr/lib/libNodeStateMachine.so");
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,3), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_828,"NSM: Load state machine warning.");
        dlt_user_log_write_string(auStack_828,"Error: Loading key failed.");
        dlt_user_log_write_string(auStack_828,"File:");
        dlt_user_log_write_string(auStack_828,"/etc/node-state-manager.conf");
        dlt_user_log_write_string(auStack_828,"Group:");
        dlt_user_log_write_string(auStack_828,"machine");
        dlt_user_log_write_string(auStack_828,&DAT_00024884);
        pcVar4 = "nsmc_path";
        goto LAB_0001a1d8;
      }
      goto LAB_0001a0e4;
    }
  }
  else {
    uVar2 = g_strdup("/usr/lib/libNodeStateMachine.so");
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,3), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_828,"NSM: Load state machine warning.");
      dlt_user_log_write_string(auStack_828,"Error: Loading key file failed.");
      dlt_user_log_write_string(auStack_828,"File:");
      pcVar4 = "/etc/node-state-manager.conf";
LAB_0001a1d8:
      dlt_user_log_write_string(auStack_828,pcVar4);
      dlt_user_log_write_string(auStack_828,"Reason:");
      dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_82c + 8));
      dlt_user_log_write_finish(auStack_828);
    }
LAB_0001a0e4:
    g_error_free(local_82c);
  }
  g_key_file_free(uVar1);
  iVar3 = g_module_supported();
  if (iVar3 == 1) {
    DAT_00030ebc = g_module_open(uVar2,1);
    if (DAT_00030ebc == 0) {
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_828,"NSM: Failed to load state machine.");
        dlt_user_log_write_string(auStack_828,"Error: Module open failed.");
        dlt_user_log_write_string(auStack_828,"Reason:");
        uVar1 = g_module_error();
        dlt_user_log_write_string(auStack_828,uVar1);
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      iVar3 = g_module_symbol(DAT_00030ebc,"NsmcInit",&DAT_00030ea4);
      if ((iVar3 == 0) || (DAT_00030ea4 == 0)) {
        g_module_close(DAT_00030ebc);
        DAT_00030ebc = 0;
        if ((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02'))
        goto LAB_0001a16c;
        iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_828,"NSM: Failed to load state machine.");
          dlt_user_log_write_string(auStack_828,"Error: Could not load NsmcInit interface.");
          dlt_user_log_write_finish(auStack_828);
        }
      }
      if (DAT_00030ebc != 0) {
        iVar3 = g_module_symbol(DAT_00030ebc,"NsmcLucRequired",&DAT_00030ea8);
        if ((iVar3 == 0) || (DAT_00030ea8 == 0)) {
          g_module_close(DAT_00030ebc);
          DAT_00030ebc = 0;
          if ((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02'))
          goto LAB_0001a16c;
          iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_828,"NSM: Failed to load state machine.");
            dlt_user_log_write_string
                      (auStack_828,"Error: Could not load NsmcLucRequired interface.");
            dlt_user_log_write_finish(auStack_828);
          }
        }
        if (DAT_00030ebc != 0) {
          iVar3 = g_module_symbol(DAT_00030ebc,"NsmcSetData",&DAT_00030eac);
          if ((iVar3 == 0) || (DAT_00030eac == 0)) {
            g_module_close(DAT_00030ebc);
            DAT_00030ebc = 0;
            if ((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02'))
            goto LAB_0001a16c;
            iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_828,"NSM: Failed to load state machine.");
              dlt_user_log_write_string(auStack_828,"Error: Could not load NsmcSetData interface.");
              dlt_user_log_write_finish(auStack_828);
            }
          }
          if (DAT_00030ebc != 0) {
            iVar3 = g_module_symbol(DAT_00030ebc,"NsmcRequestNodeRestart",&DAT_00030eb0);
            if ((iVar3 == 0) || (DAT_00030eb0 == 0)) {
              g_module_close(DAT_00030ebc);
              DAT_00030ebc = 0;
              if ((nsm_main_dlt_ctx._8_4_ == 0) || (*(char *)nsm_main_dlt_ctx._8_4_ < '\x02'))
              goto LAB_0001a16c;
              iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2);
              if (0 < iVar3) {
                dlt_user_log_write_string(auStack_828,"NSM: Failed to load state machine.");
                dlt_user_log_write_string
                          (auStack_828,"Error: Could not load NsmcRequestNodeRestart interface.");
                dlt_user_log_write_finish(auStack_828);
              }
            }
            if ((DAT_00030ebc != 0) &&
               ((iVar3 = g_module_symbol(DAT_00030ebc,"NsmcGetInterfaceVersion",&DAT_00030eb4),
                iVar3 == 0 || (DAT_00030eb4 == 0)))) {
              g_module_close(DAT_00030ebc);
              DAT_00030ebc = 0;
              if ((nsm_main_dlt_ctx._8_4_ != 0) &&
                 (('\x01' < *(char *)nsm_main_dlt_ctx._8_4_ &&
                  (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar3)))) {
                dlt_user_log_write_string(auStack_828,"NSM: Failed to load state machine.");
                dlt_user_log_write_string
                          (auStack_828,"Error: Could not load NsmcGetInterfaceVersion interface.");
                dlt_user_log_write_finish(auStack_828);
              }
            }
          }
        }
      }
    }
  }
  else {
    DAT_00030ebc = 0;
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_828,"NSM: Failed to load state machine.");
      dlt_user_log_write_string(auStack_828,"Error: System does not support shared objects.");
      dlt_user_log_write_finish(auStack_828);
    }
  }
LAB_0001a16c:
  g_free(uVar2);
  return DAT_00030ebc != 0;
}



//==== nsm_nsmc_connect_signals @ 0001a6cc size=116

void nsm_nsmc_connect_signals(undefined4 param_1,undefined4 param_2)

{
  g_signal_connect_data(param_1,"handle-request-node-restart",&LAB_00019fa8,0,0,0);
  g_signal_connect_data(param_1,"handle-check-luc-required",FUN_00019f6c,0,0,0);
  DAT_00030eb8 = g_object_ref(param_2);
  return;
}



//==== nsm_nsmc_init_machine @ 0001a740 size=232

bool nsm_nsmc_init_machine(void)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_828 [2076];
  
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"NSM: Calling NSMC init.");
    dlt_user_log_write_finish(auStack_828);
  }
  iVar1 = (*DAT_00030ea4)();
  if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_828,"NSM: NSMC init returned:");
    dlt_user_log_write_uint(auStack_828,iVar1);
    dlt_user_log_write_finish(auStack_828);
  }
  return iVar1 == 1;
}



//==== nsm_nsmc_set_data @ 0001a828 size=24

void nsm_nsmc_set_data(void)

{
  (*DAT_00030eac)();
  return;
}



//==== NsmSetData @ 0001a840 size=180

undefined4 NsmSetData(undefined4 param_1,undefined1 *param_2,int param_3)

{
  undefined4 uVar1;
  
  switch(param_1) {
  case 0:
    if (param_3 == 4) {
      uVar1 = nsm_states_set_application_mode(*param_2,1,0);
      return uVar1;
    }
    break;
  case 1:
    if (param_3 == 4) {
      uVar1 = nsm_states_set_node_state(*param_2,1,0);
      return uVar1;
    }
    break;
  case 3:
    if (param_3 == 0x208) {
      uVar1 = nsm_session_set_state(param_2,1,0);
      return uVar1;
    }
    break;
  case 4:
    if (param_3 == 4) {
      uVar1 = nsm_states_set_shutdown_reason(*param_2,0);
      return uVar1;
    }
    break;
  case 5:
    if (param_3 == 4) {
      uVar1 = nsm_states_change_boot_mode(*param_2,0);
      return uVar1;
    }
    break;
  case 7:
    if (param_3 == 0x208) {
      uVar1 = nsm_session_register(param_2,1,0);
      return uVar1;
    }
    break;
  case 8:
    if (param_3 == 0x208) {
      uVar1 = nsm_session_unregister(param_2,1,0);
      return uVar1;
    }
  }
  return 5;
}



//==== NsmGetData @ 0001a918 size=404

undefined4 NsmGetData(undefined4 param_1,undefined4 *param_2,int param_3)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  bool bVar4;
  undefined1 auStack_828 [2076];
  
  switch(param_1) {
  case 0:
    if (param_3 != 4) {
      return 0xffffffff;
    }
    iVar3 = nsm_states_get_application_mode(param_2);
    goto joined_r0x0001a9c0;
  case 1:
    if (param_3 != 4) {
      return 0xffffffff;
    }
    iVar3 = nsm_states_get_node_state(param_2);
joined_r0x0001a9c0:
    if (iVar3 == 1) {
      return 4;
    }
    break;
  case 2:
    if (param_3 == 4) {
      uVar1 = node_state_consumer_get_restart_reason(DAT_00030eb8);
      *param_2 = uVar1;
      return 4;
    }
    break;
  case 3:
    if ((param_3 == 0x208) && (iVar3 = nsm_session_get_state(param_2), iVar3 == 1)) {
      return 0x208;
    }
    break;
  case 4:
    if (param_3 != 4) {
      return 0xffffffff;
    }
    uVar2 = node_state_consumer_get_shutdown_reason(DAT_00030eb8);
    uVar1 = nsm_nsma_dlt_ctx._8_4_;
    bVar4 = nsm_nsma_dlt_ctx._8_4_ == 0;
    *param_2 = uVar2;
    if (bVar4) {
      return 4;
    }
    if (*(char *)uVar1 < '\x04') {
      return 4;
    }
    iVar3 = dlt_user_log_write_start(nsm_nsma_dlt_ctx,auStack_828,4);
    if (iVar3 < 1) {
      return 4;
    }
    dlt_user_log_write_string(auStack_828,"NSMA: NSMA_boGetShutdownReason : Shutdown Reason = ");
    dlt_user_log_write_int(auStack_828,*(undefined1 *)param_2);
    dlt_user_log_write_finish(auStack_828);
    return 4;
  case 5:
    if (param_3 == 4) {
      uVar1 = node_state_consumer_get_boot_mode(DAT_00030eb8);
      *param_2 = uVar1;
      return 4;
    }
    break;
  case 6:
    if (param_3 == 4) {
      uVar1 = node_state_consumer_get_wake_up_reason(DAT_00030eb8);
      *param_2 = uVar1;
      return 4;
    }
  }
  return 0xffffffff;
}



//==== nsm_nsmc_unload_machine @ 0001aac8 size=44

undefined4 nsm_nsmc_unload_machine(void)

{
  if (DAT_00030ebc == 0) {
    return 0;
  }
  g_module_close();
  DAT_00030ebc = 0;
  return 1;
}



//==== FUN_0001ac50 @ 0001ac50 size=504

void FUN_0001ac50(undefined4 param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  undefined1 auStack_828 [2072];
  
  DAT_00030ec4 = param_1;
  g_dbus_connection_set_exit_on_close(param_1,0);
  uVar1 = g_dbus_interface_skeleton_get_type();
  uVar2 = g_type_check_instance_cast(nsm_main_consumer_obj,uVar1);
  iVar3 = g_dbus_interface_skeleton_export
                    (uVar2,DAT_00030ec4,"/org/genivi/NodeStateManager/Consumer",0);
  if (iVar3 == 1) {
    uVar1 = g_type_check_instance_cast(nsm_main_lc_control_obj,uVar1);
    iVar3 = g_dbus_interface_skeleton_export
                      (uVar1,DAT_00030ec4,"/org/genivi/NodeStateManager/LifecycleControl",0);
    if (iVar3 == 1) {
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,4), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_828,"NSM: Bus acquired.");
        dlt_user_log_write_finish(auStack_828);
      }
      nsm_lc_client_old_dbus_setup_callbacks(DAT_00030ec4,nsm_main_consumer_obj);
      iVar3 = nsm_lc_client_dbus_export_if(DAT_00030ec4);
      if (iVar3 == 1) {
        return;
      }
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_828,"NSM: The Shutdown interface could not be exported.");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
            (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar3)) {
      dlt_user_log_write_string
                (auStack_828,"NSM: The LifecycleControl interface could not be exported.");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
          (iVar3 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_828,2), 0 < iVar3)) {
    dlt_user_log_write_string
              (auStack_828,"NSM: The NodeStateConsumer interface could not be exported.");
    dlt_user_log_write_finish(auStack_828);
  }
  DAT_00030dc8 = 1;
  g_main_loop_quit(DAT_00030ec0);
  return;
}



//==== FUN_0001ae60 @ 0001ae60 size=168

undefined4 FUN_0001ae60(void)

{
  int iVar1;
  undefined4 uVar2;
  
  if (DAT_00030ed0 != 0) {
    g_bus_unown_name();
  }
  g_main_loop_unref(DAT_00030ec0);
  iVar1 = nsm_main_consumer_obj;
  if (nsm_main_consumer_obj != 0) {
    if (DAT_00030ec4 != 0) {
      uVar2 = g_dbus_interface_skeleton_get_type();
      g_type_check_instance_cast(iVar1,uVar2);
      g_dbus_interface_skeleton_unexport();
    }
    g_object_unref(nsm_main_consumer_obj);
  }
  iVar1 = nsm_main_lc_control_obj;
  if (nsm_main_lc_control_obj != 0) {
    if (DAT_00030ec4 != 0) {
      uVar2 = g_dbus_interface_skeleton_get_type();
      g_type_check_instance_cast(iVar1,uVar2);
      g_dbus_interface_skeleton_unexport();
    }
    g_object_unref(nsm_main_lc_control_obj);
  }
  return 1;
}



//==== FUN_0001af08 @ 0001af08 size=76

void FUN_0001af08(void)

{
  int iVar1;
  undefined1 auStack_820 [2076];
  
  iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4);
  if (0 < iVar1) {
    dlt_user_log_write_string
              (auStack_820,"NSMA: Ignored SIGTERM, because NSM is a Lifecycle component.");
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== FUN_0001af54 @ 0001af54 size=48

undefined4 FUN_0001af54(void)

{
  if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
    FUN_0001af08();
  }
  return 1;
}



//==== FUN_0001af84 @ 0001af84 size=76

void FUN_0001af84(void)

{
  int iVar1;
  undefined1 auStack_820 [2076];
  
  iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"NSMA: Bus name obtained.");
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== FUN_0001afd0 @ 0001afd0 size=60

void FUN_0001afd0(void)

{
  sd_notify(0,"READY=1");
  if (nsm_main_dlt_ctx._8_4_ == 0) {
    return;
  }
  if (*(char *)nsm_main_dlt_ctx._8_4_ < '\x04') {
    return;
  }
  FUN_0001af84();
  return;
}



//==== FUN_0001b00c @ 0001b00c size=76

void FUN_0001b00c(void)

{
  int iVar1;
  undefined1 auStack_820 [2076];
  
  iVar1 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_820,4);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"NSM: Triggered systemd WDOG. ");
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== FUN_0001b058 @ 0001b058 size=64

undefined4 FUN_0001b058(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  sd_notify(0,"WATCHDOG=1",param_3,param_4,param_4);
  if ((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) {
    FUN_0001b00c();
  }
  return 1;
}



//==== NsmGetInterfaceVersion @ 0001b098 size=12

undefined4 NsmGetInterfaceVersion(void)

{
  return 0x1020100;
}



//==== FUN_0001b0a4 @ 0001b0a4 size=52

undefined4 FUN_0001b0a4(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_slist_length(DAT_00030ed4);
  node_state_consumer_complete_get_app_health_count(param_1,param_2,uVar1);
  return 1;
}



//==== FUN_0001b0d8 @ 0001b0d8 size=20

undefined4 FUN_0001b0d8(void)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = g_strcmp0();
  uVar2 = 0;
  if (iVar1 != 0) {
    uVar2 = 0xffffffff;
  }
  return uVar2;
}



//==== FUN_0001b0ec @ 0001b0ec size=676

undefined4 FUN_0001b0ec(undefined4 param_1,undefined4 param_2,char *param_3,int param_4)

{
  size_t sVar1;
  int iVar2;
  undefined4 *puVar3;
  char *pcVar4;
  undefined4 uVar5;
  undefined1 auStack_930 [256];
  undefined1 auStack_830 [2072];
  
  memset(auStack_930,0,0x100);
  sVar1 = strlen(param_3);
  if (0xff < sVar1) {
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x01' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_830,
                 "NSM: Failed to set application health status. The application name is too long.");
      dlt_user_log_write_string(auStack_830," Owner: ");
      dlt_user_log_write_string(auStack_830,param_3);
      dlt_user_log_write_string(auStack_830," State: ");
      dlt_user_log_write_int(auStack_830,param_4);
      dlt_user_log_write_finish(auStack_830);
    }
    uVar5 = 5;
    goto LAB_0001b1b0;
  }
  g_strlcpy(auStack_930,param_3,0x100);
  if (param_4 == 1) {
    puVar3 = (undefined4 *)g_slist_find_custom(DAT_00030ed4,auStack_930,FUN_0001b0d8);
    if (puVar3 == (undefined4 *)0x0) {
      if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x04' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
         (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,5), 0 < iVar2)) {
        dlt_user_log_write_string
                  (auStack_830,
                   "NSM: Failed to set application valid. Application was never invalid.");
        dlt_user_log_write_string(auStack_830," Application: ");
        dlt_user_log_write_string(auStack_830,auStack_930);
        dlt_user_log_write_finish(auStack_830);
      }
      uVar5 = 2;
      goto LAB_0001b1b0;
    }
    uVar5 = *puVar3;
    DAT_00030ed4 = g_slist_remove(DAT_00030ed4,uVar5);
    g_free(uVar5);
    if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x03' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,4), 0 < iVar2)) {
      pcVar4 = "NSM: An application has become valid again.";
      goto LAB_0001b2bc;
    }
  }
  else {
    iVar2 = g_slist_find_custom(DAT_00030ed4,auStack_930,FUN_0001b0d8);
    if (iVar2 == 0) {
      uVar5 = g_malloc(0x100);
      g_strlcpy(uVar5,auStack_930,0x100);
      DAT_00030ed4 = g_slist_append(DAT_00030ed4,uVar5);
      nsm_session_disable_for_app(uVar5);
    }
    else if (((nsm_main_dlt_ctx._8_4_ != 0) && ('\x02' < *(char *)nsm_main_dlt_ctx._8_4_)) &&
            (iVar2 = dlt_user_log_write_start(nsm_main_dlt_ctx,auStack_830,3), 0 < iVar2)) {
      pcVar4 = "NSM: The application has already been marked as \'failed\'.";
LAB_0001b2bc:
      dlt_user_log_write_string(auStack_830,pcVar4);
      dlt_user_log_write_string(auStack_830," Application: ");
      dlt_user_log_write_string(auStack_830,auStack_930);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  uVar5 = 1;
LAB_0001b1b0:
  node_state_lifecycle_control_complete_set_app_health_status(param_1,param_2,uVar5);
  return 1;
}



//==== nsm_app_status_connect_signals @ 0001b390 size=92

void nsm_app_status_connect_signals(undefined4 param_1,undefined4 param_2)

{
  g_signal_connect_data(param_1,"handle-set-app-health-status",FUN_0001b0ec,0,0,0);
  g_signal_connect_data(param_2,"handle-get-app-health-count",FUN_0001b0a4,0,0,0);
  return;
}



//==== nsm_app_status_deinit @ 0001b3ec size=24

void nsm_app_status_deinit(void)

{
  g_slist_free_full(DAT_00030ed4,0xf800);
  return;
}



//==== FUN_0001b43c @ 0001b43c size=308

void FUN_0001b43c(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-register-shutdown-client",*param_1,2,0xc,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,4,uVar1,0x40,0x1c,0x1c);
  g_signal_new("handle-lifecycle-request-complete",*param_1,2,8,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,3,uVar1,0x40,0x18);
  g_signal_new("handle-un-register-shutdown-client",*param_1,2,0x10,
               g_signal_accumulator_true_handled,0,g_cclosure_marshal_generic,0x14,3,uVar1,0x40,0x1c
              );
  g_signal_new("lifecycle-request",*param_1,2,0x14,0,0,g_cclosure_marshal_generic,4,2,0x40,0x1c);
  return;
}



//==== FUN_0001b570 @ 0001b570 size=128

void FUN_0001b570(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_00030ed8 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_0001bf8c;
  *(undefined **)(iVar1 + 0x10) = &DAT_0001b404;
  *(undefined **)(iVar1 + 0xc) = &DAT_0001b408;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(code **)(iVar1 + 0x48) = FUN_0001b728;
  *(code **)(iVar1 + 0x44) = FUN_0001be5c;
  return;
}



//==== FUN_0001b5f0 @ 0001b5f0 size=28

void FUN_0001b5f0(int param_1)

{
  g_value_unset(param_1 + 8);
  g_free(param_1);
  return;
}



//==== FUN_0001b60c @ 0001b60c size=128

void FUN_0001b60c(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_00030edc = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_0001c9b4;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_0001b410;
  *(code **)(iVar1 + 0x4c) = FUN_0001c970;
  *(undefined **)(iVar1 + 0x50) = &DAT_0001b428;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_0001b41c;
  return;
}



//==== nsm_shutdown_interface_info @ 0001b68c size=12

undefined * nsm_shutdown_interface_info(void)

{
  return &DAT_00026304;
}



//==== nsm_shutdown_override_properties @ 0001b698 size=8

int nsm_shutdown_override_properties(undefined4 param_1,int param_2)

{
  return param_2 + -1;
}



//==== nsm_shutdown_get_type @ 0001b6a0 size=136

int nsm_shutdown_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if ((DAT_00030ee0 == 0) && (iVar1 = g_once_init_enter(&DAT_00030ee0), iVar1 != 0)) {
    uVar2 = g_intern_static_string("NsmShutdown");
    uVar2 = g_type_register_static_simple(8,uVar2,0x18,FUN_0001b43c,0,0,0);
    g_type_interface_add_prerequisite(uVar2,0x50);
    g_once_init_leave(&DAT_00030ee0,uVar2);
  }
  return DAT_00030ee0;
}



//==== FUN_0001b728 @ 0001b728 size=300

void FUN_0001b728(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  undefined1 auStack_60 [64];
  
  iVar1 = g_dbus_interface_info_lookup_signal(&DAT_00026304,param_3);
  if (iVar1 != 0) {
    iVar7 = 0;
    iVar2 = g_variant_n_children(param_4);
    iVar2 = iVar2 + 1;
    iVar3 = g_malloc0_n(iVar2,0x18);
    uVar4 = nsm_shutdown_get_type();
    g_value_init(iVar3,uVar4);
    g_value_set_object(iVar3,param_1);
    g_variant_iter_init(auStack_60,param_4);
    iVar6 = iVar3;
    while( true ) {
      iVar6 = iVar6 + 0x18;
      iVar5 = g_variant_iter_next_value(auStack_60);
      if (iVar5 == 0) break;
      if (*(int *)(*(int *)(*(int *)(iVar1 + 8) + iVar7) + 0x10) == 0) {
        g_dbus_gvariant_to_gvalue(iVar5,iVar6);
      }
      else {
        g_value_init(iVar6,0x54);
        g_value_set_variant(iVar6,iVar5);
      }
      iVar7 = iVar7 + 4;
      g_variant_unref(iVar5);
    }
    uVar4 = g_signal_lookup(*(undefined4 *)(iVar1 + 0x10),uVar4);
    g_signal_emitv(iVar3,uVar4,0,0);
    if (iVar2 != 0) {
      iVar1 = 0;
      iVar6 = iVar3;
      do {
        iVar1 = iVar1 + 1;
        g_value_unset(iVar6);
        iVar6 = iVar6 + 0x18;
      } while (iVar2 != iVar1);
    }
    g_free(iVar3);
  }
  return;
}



//==== nsm_shutdown_emit_lifecycle_request @ 0001b854 size=20

void nsm_shutdown_emit_lifecycle_request(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  g_signal_emit_by_name(param_1,"lifecycle-request",param_2,param_3);
  return;
}



//==== nsm_shutdown_call_register_shutdown_client @ 0001b868 size=132

void nsm_shutdown_call_register_shutdown_client
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(suu)",param_2,param_3,param_4);
  g_dbus_proxy_call(uVar1,"RegisterShutdownClient",uVar2,0,0xffffffff,param_5,param_6,param_7);
  return;
}



//==== nsm_shutdown_call_register_shutdown_client_finish @ 0001b8ec size=100

bool nsm_shutdown_call_register_shutdown_client_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_4,param_5);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000265e4,param_2,param_3);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== nsm_shutdown_call_register_shutdown_client_sync @ 0001b950 size=168

bool nsm_shutdown_call_register_shutdown_client_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7,undefined4 param_8)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(suu)",param_2,param_3,param_4);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"RegisterShutdownClient",uVar2,0,0xffffffff,param_7,param_8);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000265e4,param_5,param_6);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== nsm_shutdown_call_lifecycle_request_complete @ 0001b9f8 size=124

void nsm_shutdown_call_lifecycle_request_complete
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000265e4,param_2,param_3);
  g_dbus_proxy_call(uVar1,"LifecycleRequestComplete",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== nsm_shutdown_call_lifecycle_request_complete_finish @ 0001ba74 size=92

bool nsm_shutdown_call_lifecycle_request_complete_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== nsm_shutdown_call_lifecycle_request_complete_sync @ 0001bad0 size=160

bool nsm_shutdown_call_lifecycle_request_complete_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000265e4,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync
                    (uVar1,"LifecycleRequestComplete",uVar2,0,0xffffffff,param_5,param_6);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_4);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== nsm_shutdown_call_un_register_shutdown_client @ 0001bb70 size=124

void nsm_shutdown_call_un_register_shutdown_client
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_00026608,param_2,param_3);
  g_dbus_proxy_call(uVar1,"UnRegisterShutdownClient",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== nsm_shutdown_call_un_register_shutdown_client_finish @ 0001bbec size=92

bool nsm_shutdown_call_un_register_shutdown_client_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== nsm_shutdown_call_un_register_shutdown_client_sync @ 0001bc48 size=160

bool nsm_shutdown_call_un_register_shutdown_client_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_00026608,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync
                    (uVar1,"UnRegisterShutdownClient",uVar2,0,0xffffffff,param_5,param_6);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_4);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== nsm_shutdown_complete_register_shutdown_client @ 0001bce8 size=44

void nsm_shutdown_complete_register_shutdown_client
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000265e4,param_3,param_4);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== nsm_shutdown_complete_lifecycle_request_complete @ 0001bd14 size=40

void nsm_shutdown_complete_lifecycle_request_complete
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== nsm_shutdown_complete_un_register_shutdown_client @ 0001bd3c size=40

void nsm_shutdown_complete_un_register_shutdown_client
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== nsm_shutdown_proxy_get_type @ 0001bd64 size=188

int nsm_shutdown_proxy_get_type(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  iVar1 = DAT_00030ee4;
  DataMemoryBarrier(0xf);
  if ((DAT_00030ee4 == 0) && (iVar2 = g_once_init_enter(&DAT_00030ee4), iVar2 != 0)) {
    uVar3 = g_dbus_proxy_get_type();
    uVar4 = g_intern_static_string("NsmShutdownProxy");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0xcc,FUN_0001b570,0x14,FUN_0001be20,0);
    local_18 = iVar1;
    local_14 = iVar1;
    local_1c = &DAT_0001b40c;
    uVar4 = nsm_shutdown_get_type();
    g_type_add_interface_static(uVar3,uVar4,&local_1c);
    g_once_init_leave(&DAT_00030ee4,uVar3);
  }
  return DAT_00030ee4;
}



//==== FUN_0001be20 @ 0001be20 size=60

void FUN_0001be20(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = nsm_shutdown_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  g_dbus_proxy_set_interface_info(uVar1,&DAT_00026304);
  return;
}



//==== FUN_0001be5c @ 0001be5c size=304

void FUN_0001be5c(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = nsm_shutdown_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_1c);
  while (iVar3 = g_variant_iter_next(local_1c,"{&sv}",&local_20,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_00026304,local_20);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_20);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_1c);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_00026304);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(*param_3);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
    iVar3 = param_3[1];
    param_3 = param_3 + 1;
  }
  return;
}



//==== FUN_0001bf8c @ 0001bf8c size=68

void FUN_0001bf8c(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = nsm_shutdown_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_00030ed8,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== nsm_shutdown_proxy_new @ 0001bfd0 size=160

void nsm_shutdown_proxy_new
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = nsm_shutdown_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name",
             "org.genivi.NodeStateManager.Shutdown",0);
  return;
}



//==== nsm_shutdown_proxy_new_finish @ 0001c070 size=96

undefined4 nsm_shutdown_proxy_new_finish(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  uVar1 = nsm_shutdown_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== nsm_shutdown_proxy_new_sync @ 0001c0d0 size=180

void nsm_shutdown_proxy_new_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = nsm_shutdown_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.NodeStateManager.Shutdown",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = nsm_shutdown_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== nsm_shutdown_proxy_new_for_bus @ 0001c184 size=160

void nsm_shutdown_proxy_new_for_bus
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = nsm_shutdown_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name","org.genivi.NodeStateManager.Shutdown",0);
  return;
}



//==== nsm_shutdown_proxy_new_for_bus_finish @ 0001c224 size=96

undefined4 nsm_shutdown_proxy_new_for_bus_finish(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  uVar1 = nsm_shutdown_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== nsm_shutdown_proxy_new_for_bus_sync @ 0001c284 size=180

void nsm_shutdown_proxy_new_for_bus_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = nsm_shutdown_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.NodeStateManager.Shutdown",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = nsm_shutdown_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== nsm_shutdown_skeleton_get_type @ 0001c338 size=188

int nsm_shutdown_skeleton_get_type(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined1 *local_1c;
  int local_18;
  int local_14;
  
  iVar1 = DAT_00030ee8;
  DataMemoryBarrier(0xf);
  if ((DAT_00030ee8 == 0) && (iVar2 = g_once_init_enter(&DAT_00030ee8), iVar2 != 0)) {
    uVar3 = g_dbus_interface_skeleton_get_type();
    uVar4 = g_intern_static_string("NsmShutdownSkeleton");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0x98,FUN_0001b60c,0x14,FUN_0001c498,0);
    local_18 = iVar1;
    local_14 = iVar1;
    local_1c = &LAB_0001b42c;
    uVar4 = nsm_shutdown_get_type();
    g_type_add_interface_static(uVar3,uVar4,&local_1c);
    g_once_init_leave(&DAT_00030ee8,uVar3);
  }
  return DAT_00030ee8;
}



//==== FUN_0001c3f4 @ 0001c3f4 size=164

void FUN_0001c3f4(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = nsm_shutdown_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_interface_skeleton_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_interface_skeleton_get_connection();
  if (iVar3 != 0) {
    g_type_check_instance_cast(uVar1,uVar2);
    uVar1 = g_dbus_interface_skeleton_get_object_path();
    uVar2 = g_variant_new(&DAT_00026608,param_2,param_3);
    g_dbus_connection_emit_signal
              (iVar3,0,uVar1,"org.genivi.NodeStateManager.Shutdown","LifecycleRequest",uVar2,0);
  }
  return;
}



//==== FUN_0001c498 @ 0001c498 size=88

void FUN_0001c498(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = nsm_shutdown_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*(code *)g_thread_functions_for_glib_use._0_4_)();
  iVar3 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar2 + 0x10) = uVar1;
  uVar1 = g_main_context_get_thread_default();
  iVar2 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar3 + 0xc) = uVar1;
  if (*(int *)(iVar2 + 0xc) == 0) {
    return;
  }
  g_main_context_ref();
  return;
}



//==== FUN_0001c4f0 @ 0001c4f0 size=268

undefined4 FUN_0001c4f0(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = nsm_shutdown_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_00026304,in_stack_00000000);
  if (iVar3 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NsmShutdown.c",0x5de,"_nsm_shutdown_skeleton_handle_set_property",
               "info != NULL");
  }
  iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
  if (iVar4 == 0) {
    uVar1 = g_dbus_error_quark();
    g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
    uVar1 = 0;
  }
  else {
    if (*(int *)(iVar3 + 0x18) == 0) {
      g_dbus_gvariant_to_gvalue(in_stack_00000004,&local_30);
    }
    else {
      g_value_set_variant(&local_30,in_stack_00000004);
    }
    uVar1 = g_type_check_instance_cast(puVar2,0x50);
    g_object_set_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
    g_value_unset(&local_30);
    uVar1 = 1;
  }
  return uVar1;
}



//==== FUN_0001c600 @ 0001c600 size=260

undefined4 FUN_0001c600(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = nsm_shutdown_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_00026304,in_stack_00000000);
  if (iVar3 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NsmShutdown.c",0x5bc,"_nsm_shutdown_skeleton_handle_get_property",
               "info != NULL");
  }
  iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
  if (iVar4 == 0) {
    uVar1 = g_dbus_error_quark();
    g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
    uVar1 = 0;
  }
  else {
    g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
    uVar1 = g_type_check_instance_cast(puVar2,0x50);
    g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
    uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
    uVar1 = g_dbus_gvalue_to_gvariant(&local_30,uVar1);
    g_value_unset(&local_30);
  }
  return uVar1;
}



//==== FUN_0001c708 @ 0001c708 size=612

void FUN_0001c708(void)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  undefined4 in_r3;
  int iVar7;
  int iVar8;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined4 local_80;
  undefined4 local_7c;
  undefined4 local_78;
  undefined4 local_74;
  undefined4 local_70;
  undefined4 local_6c;
  undefined1 auStack_68 [68];
  
  uVar1 = nsm_shutdown_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_80 = 0;
  local_7c = 0;
  local_78 = 0;
  local_74 = 0;
  local_70 = 0;
  local_6c = 0;
  iVar2 = g_dbus_method_invocation_get_method_info(in_stack_00000008);
  if (iVar2 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NsmShutdown.c",0x581,"_nsm_shutdown_skeleton_handle_method_call",
               "info != NULL");
  }
  iVar3 = g_variant_n_children(in_stack_00000004);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar3 = iVar3 + 2;
    iVar8 = 2;
  }
  else {
    iVar8 = 3;
    iVar3 = iVar3 + 3;
  }
  iVar4 = g_malloc0_n(iVar3,0x18);
  uVar5 = nsm_shutdown_get_type();
  g_value_init(iVar4,uVar5);
  g_value_set_object(iVar4,uVar1);
  uVar1 = g_dbus_method_invocation_get_type();
  g_value_init(iVar4 + 0x18,uVar1);
  g_value_set_object(iVar4 + 0x18,in_stack_00000008);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar7 = 2;
  }
  else {
    uVar1 = g_unix_fd_list_get_type();
    iVar7 = 3;
    g_value_init(iVar4 + 0x30,uVar1);
    g_dbus_method_invocation_get_message(in_stack_00000008);
    uVar1 = g_dbus_message_get_unix_fd_list();
    g_value_set_object(iVar4 + 0x30,uVar1);
  }
  g_variant_iter_init(auStack_68,in_stack_00000004);
  iVar8 = (iVar7 - iVar8) * 4;
  iVar7 = iVar4 + iVar7 * 0x18;
  while (iVar6 = g_variant_iter_next_value(auStack_68), iVar6 != 0) {
    if (*(int *)(*(int *)(*(int *)(iVar2 + 8) + iVar8) + 0x10) == 0) {
      g_dbus_gvariant_to_gvalue(iVar6,iVar7);
    }
    else {
      g_value_init(iVar7,0x54);
      g_value_set_variant(iVar7,iVar6);
    }
    iVar7 = iVar7 + 0x18;
    g_variant_unref(iVar6);
    iVar8 = iVar8 + 4;
  }
  uVar1 = g_signal_lookup(*(undefined4 *)(iVar2 + 0x14),uVar5);
  g_value_init(&local_80,0x14);
  g_signal_emitv(iVar4,uVar1,0,&local_80);
  iVar2 = g_value_get_boolean(&local_80);
  if (iVar2 == 0) {
    uVar1 = g_dbus_error_quark();
    g_dbus_method_invocation_return_error
              (in_stack_00000008,uVar1,0x13,"Method %s is not implemented on interface %s",
               in_stack_00000000,in_r3);
  }
  g_value_unset(&local_80);
  if (iVar3 != 0) {
    iVar8 = 0;
    iVar2 = iVar4;
    do {
      iVar8 = iVar8 + 1;
      g_value_unset(iVar2);
      iVar2 = iVar2 + 0x18;
    } while (iVar8 != iVar3);
  }
  g_free(iVar4);
  return;
}



//==== FUN_0001c970 @ 0001c970 size=68

void FUN_0001c970(undefined4 param_1)

{
  undefined4 uVar1;
  undefined1 auStack_48 [64];
  
  uVar1 = nsm_shutdown_skeleton_get_type();
  g_type_check_instance_cast(param_1,uVar1);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_48,uVar1);
  g_variant_builder_end(auStack_48);
  return;
}



//==== FUN_0001c9b4 @ 0001c9b4 size=184

void FUN_0001c9b4(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = nsm_shutdown_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),FUN_0001b5f0,0,*(int *)(iVar2 + 0x10),
                 param_4);
  g_list_free(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4));
  iVar3 = *(int *)(iVar2 + 0x10);
  if (*(int *)(iVar3 + 8) != 0) {
    g_source_destroy();
    iVar3 = *(int *)(iVar2 + 0x10);
  }
  if (*(int *)(iVar3 + 0xc) != 0) {
    g_main_context_unref();
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._16_4_)
              (*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_00030edc,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== nsm_shutdown_skeleton_new @ 0001ca6c size=40

void nsm_shutdown_skeleton_new(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = nsm_shutdown_skeleton_get_type();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = nsm_shutdown_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== FUN_0001cb38 @ 0001cb38 size=1144

void FUN_0001cb38(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-get-node-state",*param_1,2,0x14,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,1,uVar1);
  g_signal_new("handle-set-session-state",*param_1,2,0x28,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,5,uVar1,0x40,0x40,0x18,0x18);
  g_signal_new("handle-get-session-state",*param_1,2,0x18,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,3,uVar1,0x40,0x18);
  g_signal_new("handle-get-application-mode",*param_1,2,0xc,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,1,uVar1);
  g_signal_new("handle-register-shutdown-client",*param_1,2,0x24,g_signal_accumulator_true_handled,0
               ,g_cclosure_marshal_generic,0x14,5,uVar1,0x40,0x40,0x1c,0x1c);
  g_signal_new("handle-un-register-shutdown-client",*param_1,2,0x30,
               g_signal_accumulator_true_handled,0,g_cclosure_marshal_generic,0x14,4,uVar1,0x40,0x40
               ,0x1c);
  g_signal_new("handle-register-session",*param_1,2,0x20,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,5,uVar1,0x40,0x40,0x18,0x18);
  g_signal_new("handle-un-register-session",*param_1,2,0x2c,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,4,uVar1,0x40,0x40,0x18);
  g_signal_new("handle-get-app-health-count",*param_1,2,8,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,1,uVar1);
  g_signal_new("handle-get-interface-version",*param_1,2,0x10,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,1,uVar1);
  g_signal_new("handle-lifecycle-request-complete",*param_1,2,0x1c,g_signal_accumulator_true_handled
               ,0,g_cclosure_marshal_generic,0x14,3,uVar1,0x1c,0x18);
  g_signal_new("node-state",*param_1,2,0x48,0,0,g_cclosure_marshal_generic,4,1,0x18);
  g_signal_new("node-application-mode",*param_1,2,0x44,0,0,g_cclosure_marshal_generic,4,1,0x18);
  g_signal_new("session-state-changed",*param_1,2,0x4c,0,0,g_cclosure_marshal_generic,4,3,0x40,0x18,
               0x18);
  uVar1 = g_param_spec_int("restart-reason","RestartReason","RestartReason",0x80000000,0x7fffffff,0,
                           0xe3);
  g_object_interface_install_property(param_1,uVar1);
  uVar1 = g_param_spec_int("shutdown-reason","ShutdownReason","ShutdownReason",0x80000000,0x7fffffff
                           ,0,0xe3);
  g_object_interface_install_property(param_1,uVar1);
  uVar1 = g_param_spec_int("wake-up-reason","WakeUpReason","WakeUpReason",0x80000000,0x7fffffff,0,
                           0xe3);
  g_object_interface_install_property(param_1,uVar1);
  uVar1 = g_param_spec_int("boot-mode","BootMode","BootMode",0x80000000,0x7fffffff,0,0xe3);
  g_object_interface_install_property(param_1,uVar1);
  return;
}



//==== FUN_0001cfb0 @ 0001cfb0 size=28

void FUN_0001cfb0(int param_1)

{
  g_value_unset(param_1 + 8);
  g_free(param_1);
  return;
}



//==== FUN_0001d0ac @ 0001d0ac size=120

void FUN_0001d0ac(undefined4 param_1,undefined4 param_2,int param_3)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 *local_14;
  
  local_14 = (undefined4 *)0x0;
  iVar2 = g_dbus_proxy_call_finish(param_1,param_2,&local_14);
  puVar1 = local_14;
  if (iVar2 == 0) {
    uVar3 = g_quark_to_string(*local_14);
    g_log(0,0x10,
          "Error setting property `%s\' on interface org.genivi.NodeStateManager.Consumer: %s (%s, %d)"
          ,*(undefined4 *)(param_3 + 4),puVar1[2],uVar3,puVar1[1]);
    g_error_free(local_14);
    return;
  }
  return;
}



//==== FUN_0001d124 @ 0001d124 size=764

uint FUN_0001d124(int *param_1,int *param_2)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  int *piVar5;
  uint uVar6;
  uint uVar7;
  int iVar8;
  int iVar9;
  uint uVar10;
  undefined4 extraout_s1;
  undefined4 extraout_s1_00;
  longlong lVar11;
  longlong lVar12;
  
  iVar8 = *param_1;
  if (iVar8 != *param_2) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateConsumer.c",0x69,"_g_value_equal",
               "G_VALUE_TYPE (a) == G_VALUE_TYPE (b)");
  }
  switch(iVar8) {
  case 0x10:
    iVar8 = g_value_get_uchar(param_1);
    iVar2 = g_value_get_uchar(param_2);
    return (uint)(iVar8 == iVar2);
  default:
    iVar2 = g_strv_get_type();
    if (iVar8 == iVar2) {
      piVar5 = (int *)g_value_get_boxed(param_1);
      uVar4 = g_value_get_boxed(param_2);
      uVar10 = 1 - (int)piVar5;
      if ((int *)0x1 < piVar5) {
        uVar10 = 0;
      }
      uVar6 = 1 - uVar4;
      if (1 < uVar4) {
        uVar6 = 0;
      }
      if ((uVar6 & uVar10) != 0) goto LAB_0001d520;
      if (uVar6 == 0 && uVar10 == 0) {
        iVar8 = g_strv_length(piVar5);
        iVar2 = g_strv_length(uVar4);
        if (iVar8 == iVar2) {
          iVar8 = *piVar5;
          if (iVar8 != 0) {
            iVar9 = 4 - (int)piVar5;
            iVar2 = 0;
            do {
              iVar8 = g_strcmp0(iVar8,*(undefined4 *)(uVar4 + iVar2));
              if (iVar8 != 0) goto LAB_0001d47c;
              iVar2 = iVar9 + (int)piVar5;
              piVar5 = piVar5 + 1;
              iVar8 = *piVar5;
            } while (iVar8 != 0);
          }
          goto LAB_0001d520;
        }
      }
    }
    else {
      uVar3 = g_type_name(iVar8);
      g_log(0,8,"_g_value_equal() does not handle type %s",uVar3);
    }
LAB_0001d47c:
    uVar4 = 0;
    break;
  case 0x14:
    iVar8 = g_value_get_boolean(param_1);
    iVar2 = g_value_get_boolean(param_2);
    return (uint)(iVar8 == iVar2);
  case 0x18:
    iVar8 = g_value_get_int(param_1);
    iVar2 = g_value_get_int(param_2);
    return (uint)(iVar8 == iVar2);
  case 0x1c:
    iVar8 = g_value_get_uint(param_1);
    iVar2 = g_value_get_uint(param_2);
    return (uint)(iVar8 == iVar2);
  case 0x28:
    lVar11 = g_value_get_int64(param_1);
    lVar12 = g_value_get_int64(param_2);
    return (uint)(lVar11 == lVar12);
  case 0x2c:
    lVar11 = g_value_get_uint64(param_1);
    lVar12 = g_value_get_uint64(param_2);
    return (uint)(lVar11 == lVar12);
  case 0x3c:
    uVar3 = g_value_get_double(param_1);
    uVar1 = g_value_get_double(param_2);
    return (uint)((double)CONCAT44(extraout_s1,uVar3) == (double)CONCAT44(extraout_s1_00,uVar1));
  case 0x40:
    uVar3 = g_value_get_string(param_1);
    uVar1 = g_value_get_string(param_2);
    uVar4 = g_strcmp0(uVar3,uVar1);
    uVar10 = 1 - uVar4;
    if (1 < uVar4) {
      uVar10 = 0;
    }
    return uVar10;
  case 0x54:
    uVar4 = g_value_get_variant(param_1);
    uVar10 = g_value_get_variant(param_2);
    uVar6 = 1 - uVar4;
    if (1 < uVar4) {
      uVar6 = 0;
    }
    uVar7 = 1 - uVar10;
    if (1 < uVar10) {
      uVar7 = 0;
    }
    if ((uVar7 & uVar6) == 0) {
      if (uVar7 == 0 && uVar6 == 0) {
        uVar4 = g_variant_equal(uVar4,uVar10);
        return uVar4;
      }
      return 0;
    }
LAB_0001d520:
    uVar4 = 1;
  }
  return uVar4;
}



//==== node_state_consumer_interface_info @ 0001d5e4 size=12

undefined * node_state_consumer_interface_info(void)

{
  return &DAT_000267b0;
}



//==== node_state_consumer_override_properties @ 0001d5f0 size=96

int node_state_consumer_override_properties(undefined4 param_1,int param_2)

{
  g_object_class_override_property(param_1,param_2,"restart-reason");
  g_object_class_override_property(param_1,param_2 + 1,"shutdown-reason");
  g_object_class_override_property(param_1,param_2 + 2,"wake-up-reason");
  g_object_class_override_property(param_1,param_2 + 3,"boot-mode");
  return param_2 + 3;
}



//==== FUN_0001d650 @ 0001d650 size=148

void FUN_0001d650(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  
  DAT_00030eec = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(undefined **)(iVar1 + 0x10) = &DAT_0001d52c;
  *(undefined **)(iVar1 + 0xc) = &DAT_0001cfcc;
  *(code **)(iVar1 + 0x18) = FUN_0001f06c;
  uVar2 = g_dbus_proxy_get_type();
  iVar3 = g_type_check_class_cast(param_1,uVar2);
  *(code **)(iVar3 + 0x48) = FUN_0001d818;
  *(code **)(iVar3 + 0x44) = FUN_0001ef3c;
  node_state_consumer_override_properties(iVar1,1);
  return;
}



//==== FUN_0001d6e4 @ 0001d6e4 size=172

void FUN_0001d6e4(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_00030ef0 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_00020610;
  *(code **)(iVar1 + 0xc) = FUN_00020340;
  *(code **)(iVar1 + 0x10) = FUN_00020534;
  *(code **)(iVar1 + 0x20) = FUN_0002024c;
  node_state_consumer_override_properties(iVar1,1);
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_0001cac8;
  *(code **)(iVar1 + 0x4c) = FUN_0002014c;
  *(code **)(iVar1 + 0x50) = FUN_00020098;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_0001cad4;
  return;
}



//==== node_state_consumer_get_type @ 0001d790 size=136

int node_state_consumer_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if ((DAT_00030ef4 == 0) && (iVar1 = g_once_init_enter(&DAT_00030ef4), iVar1 != 0)) {
    uVar2 = g_intern_static_string("NodeStateConsumer");
    uVar2 = g_type_register_static_simple(8,uVar2,0x50,FUN_0001cb38,0,0,0);
    g_type_interface_add_prerequisite(uVar2,0x50);
    g_once_init_leave(&DAT_00030ef4,uVar2);
  }
  return DAT_00030ef4;
}



//==== FUN_0001d818 @ 0001d818 size=300

void FUN_0001d818(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  undefined1 auStack_60 [64];
  
  iVar1 = g_dbus_interface_info_lookup_signal(&DAT_000267b0,param_3);
  if (iVar1 != 0) {
    iVar7 = 0;
    iVar2 = g_variant_n_children(param_4);
    iVar2 = iVar2 + 1;
    iVar3 = g_malloc0_n(iVar2,0x18);
    uVar4 = node_state_consumer_get_type();
    g_value_init(iVar3,uVar4);
    g_value_set_object(iVar3,param_1);
    g_variant_iter_init(auStack_60,param_4);
    iVar6 = iVar3;
    while( true ) {
      iVar6 = iVar6 + 0x18;
      iVar5 = g_variant_iter_next_value(auStack_60);
      if (iVar5 == 0) break;
      if (*(int *)(*(int *)(*(int *)(iVar1 + 8) + iVar7) + 0x10) == 0) {
        g_dbus_gvariant_to_gvalue(iVar5,iVar6);
      }
      else {
        g_value_init(iVar6,0x54);
        g_value_set_variant(iVar6,iVar5);
      }
      iVar7 = iVar7 + 4;
      g_variant_unref(iVar5);
    }
    uVar4 = g_signal_lookup(*(undefined4 *)(iVar1 + 0x10),uVar4);
    g_signal_emitv(iVar3,uVar4,0,0);
    if (iVar2 != 0) {
      iVar1 = 0;
      iVar6 = iVar3;
      do {
        iVar1 = iVar1 + 1;
        g_value_unset(iVar6);
        iVar6 = iVar6 + 0x18;
      } while (iVar2 != iVar1);
    }
    g_free(iVar3);
  }
  return;
}



//==== node_state_consumer_get_restart_reason @ 0001d944 size=40

void node_state_consumer_get_restart_reason(undefined4 *param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_get_type();
  iVar2 = g_type_interface_peek(*param_1,uVar1);
  (**(code **)(iVar2 + 0x38))(param_1);
  return;
}



//==== node_state_consumer_set_restart_reason @ 0001d96c size=40

void node_state_consumer_set_restart_reason(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_type_check_instance_cast(param_1,0x50);
  g_object_set(uVar1,"restart-reason",param_2,0);
  return;
}



//==== node_state_consumer_get_shutdown_reason @ 0001d994 size=40

void node_state_consumer_get_shutdown_reason(undefined4 *param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_get_type();
  iVar2 = g_type_interface_peek(*param_1,uVar1);
  (**(code **)(iVar2 + 0x3c))(param_1);
  return;
}



//==== node_state_consumer_set_shutdown_reason @ 0001d9bc size=40

void node_state_consumer_set_shutdown_reason(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_type_check_instance_cast(param_1,0x50);
  g_object_set(uVar1,"shutdown-reason",param_2,0);
  return;
}



//==== node_state_consumer_get_wake_up_reason @ 0001d9e4 size=40

void node_state_consumer_get_wake_up_reason(undefined4 *param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_get_type();
  iVar2 = g_type_interface_peek(*param_1,uVar1);
  (**(code **)(iVar2 + 0x40))(param_1);
  return;
}



//==== node_state_consumer_set_wake_up_reason @ 0001da0c size=52

void node_state_consumer_set_wake_up_reason(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_type_check_instance_cast(param_1,0x50);
  g_object_set(uVar1,"wake-up-reason",param_2,0);
  return;
}



//==== node_state_consumer_get_boot_mode @ 0001da34 size=40

void node_state_consumer_get_boot_mode(undefined4 *param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_get_type();
  iVar2 = g_type_interface_peek(*param_1,uVar1);
  (**(code **)(iVar2 + 0x34))(param_1);
  return;
}



//==== node_state_consumer_set_boot_mode @ 0001da5c size=40

void node_state_consumer_set_boot_mode(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_type_check_instance_cast(param_1,0x50);
  g_object_set(uVar1,"boot-mode",param_2,0);
  return;
}



//==== node_state_consumer_emit_node_state @ 0001da84 size=16

void node_state_consumer_emit_node_state(undefined4 param_1,undefined4 param_2)

{
  g_signal_emit_by_name(param_1,"node-state",param_2);
  return;
}



//==== node_state_consumer_emit_node_application_mode @ 0001da94 size=16

void node_state_consumer_emit_node_application_mode(undefined4 param_1,undefined4 param_2)

{
  g_signal_emit_by_name(param_1,"node-application-mode",param_2);
  return;
}



//==== node_state_consumer_emit_session_state_changed @ 0001daa4 size=44

void node_state_consumer_emit_session_state_changed
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  g_signal_emit_by_name(param_1,"session-state-changed",param_2,param_3,param_4);
  return;
}



//==== node_state_consumer_call_get_node_state @ 0001dad0 size=108

void node_state_consumer_call_get_node_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000271b4);
  g_dbus_proxy_call(uVar1,"GetNodeState",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== node_state_consumer_call_get_node_state_finish @ 0001db3c size=100

bool node_state_consumer_call_get_node_state_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_4,param_5);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000271c8,param_2,param_3);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_get_node_state_sync @ 0001dba0 size=152

bool node_state_consumer_call_get_node_state_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000271b4);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"GetNodeState",uVar2,0,0xffffffff,param_4,param_5);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000271c8,param_2,param_3);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_set_session_state @ 0001dc38 size=140

void node_state_consumer_call_set_session_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssii)",param_2,param_3,param_4,param_5);
  g_dbus_proxy_call(uVar1,"SetSessionState",uVar2,0);
  return;
}



//==== node_state_consumer_call_set_session_state_finish @ 0001dcc4 size=92

bool node_state_consumer_call_set_session_state_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_set_session_state_sync @ 0001dd20 size=172

bool node_state_consumer_call_set_session_state_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7,undefined4 param_8)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssii)",param_2,param_3,param_4,param_5);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"SetSessionState",uVar2,0,0xffffffff,param_7,param_8);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_6);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_get_session_state @ 0001ddcc size=124

void node_state_consumer_call_get_session_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000265e4,param_2,param_3);
  g_dbus_proxy_call(uVar1,"GetSessionState",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== node_state_consumer_call_get_session_state_finish @ 0001de48 size=100

bool node_state_consumer_call_get_session_state_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_4,param_5);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000271c8,param_2,param_3);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_get_session_state_sync @ 0001deac size=164

bool node_state_consumer_call_get_session_state_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000265e4,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"GetSessionState",uVar2,0,0xffffffff,param_6,param_7);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000271c8,param_4,param_5);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_get_application_mode @ 0001df50 size=108

void node_state_consumer_call_get_application_mode
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000271b4);
  g_dbus_proxy_call(uVar1,"GetApplicationMode",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== node_state_consumer_call_get_application_mode_finish @ 0001dfbc size=100

bool node_state_consumer_call_get_application_mode_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_4,param_5);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000271c8,param_2,param_3);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_get_application_mode_sync @ 0001e020 size=152

bool node_state_consumer_call_get_application_mode_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000271b4);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"GetApplicationMode",uVar2,0,0xffffffff,param_4,param_5);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000271c8,param_2,param_3);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_register_shutdown_client @ 0001e0b8 size=140

void node_state_consumer_call_register_shutdown_client
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssuu)",param_2,param_3,param_4,param_5);
  g_dbus_proxy_call(uVar1,"RegisterShutdownClient",uVar2,0);
  return;
}



//==== node_state_consumer_call_register_shutdown_client_finish @ 0001e144 size=92

bool node_state_consumer_call_register_shutdown_client_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_register_shutdown_client_sync @ 0001e1a0 size=172

bool node_state_consumer_call_register_shutdown_client_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7,undefined4 param_8)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssuu)",param_2,param_3,param_4,param_5);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"RegisterShutdownClient",uVar2,0,0xffffffff,param_7,param_8);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_6);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_un_register_shutdown_client @ 0001e24c size=132

void node_state_consumer_call_un_register_shutdown_client
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssu)",param_2,param_3,param_4);
  g_dbus_proxy_call(uVar1,"UnRegisterShutdownClient",uVar2,0,0xffffffff,param_5,param_6,param_7);
  return;
}



//==== node_state_consumer_call_un_register_shutdown_client_finish @ 0001e2d0 size=92

bool node_state_consumer_call_un_register_shutdown_client_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_un_register_shutdown_client_sync @ 0001e32c size=164

bool node_state_consumer_call_un_register_shutdown_client_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssu)",param_2,param_3,param_4);
  iVar3 = g_dbus_proxy_call_sync
                    (uVar1,"UnRegisterShutdownClient",uVar2,0,0xffffffff,param_6,param_7);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_5);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_register_session @ 0001e3d0 size=140

void node_state_consumer_call_register_session
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssii)",param_2,param_3,param_4,param_5);
  g_dbus_proxy_call(uVar1,"RegisterSession",uVar2,0);
  return;
}



//==== node_state_consumer_call_register_session_finish @ 0001e45c size=92

bool node_state_consumer_call_register_session_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_register_session_sync @ 0001e4b8 size=172

bool node_state_consumer_call_register_session_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7,undefined4 param_8)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssii)",param_2,param_3,param_4,param_5);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"RegisterSession",uVar2,0,0xffffffff,param_7,param_8);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_6);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_un_register_session @ 0001e564 size=132

void node_state_consumer_call_un_register_session
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssi)",param_2,param_3,param_4);
  g_dbus_proxy_call(uVar1,"UnRegisterSession",uVar2,0,0xffffffff,param_5,param_6,param_7);
  return;
}



//==== node_state_consumer_call_un_register_session_finish @ 0001e5e8 size=92

bool node_state_consumer_call_un_register_session_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_un_register_session_sync @ 0001e644 size=164

bool node_state_consumer_call_un_register_session_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssi)",param_2,param_3,param_4);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"UnRegisterSession",uVar2,0,0xffffffff,param_6,param_7);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_5);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_get_app_health_count @ 0001e6e8 size=108

void node_state_consumer_call_get_app_health_count
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000271b4);
  g_dbus_proxy_call(uVar1,"GetAppHealthCount",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== node_state_consumer_call_get_app_health_count_finish @ 0001e754 size=92

bool node_state_consumer_call_get_app_health_count_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_00023f30,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_get_app_health_count_sync @ 0001e7b0 size=144

bool node_state_consumer_call_get_app_health_count_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000271b4);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"GetAppHealthCount",uVar2,0,0xffffffff,param_3,param_4);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_00023f30,param_2);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_get_interface_version @ 0001e840 size=108

void node_state_consumer_call_get_interface_version
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000271b4);
  g_dbus_proxy_call(uVar1,"GetInterfaceVersion",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== node_state_consumer_call_get_interface_version_finish @ 0001e8ac size=92

bool node_state_consumer_call_get_interface_version_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_00023f30,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_get_interface_version_sync @ 0001e908 size=144

bool node_state_consumer_call_get_interface_version_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000271b4);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"GetInterfaceVersion",uVar2,0,0xffffffff,param_3,param_4);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_00023f30,param_2);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_lifecycle_request_complete @ 0001e998 size=124

void node_state_consumer_call_lifecycle_request_complete
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0002725c,param_2,param_3);
  g_dbus_proxy_call(uVar1,"LifecycleRequestComplete",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== node_state_consumer_call_lifecycle_request_complete_finish @ 0001ea14 size=92

bool node_state_consumer_call_lifecycle_request_complete_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_lifecycle_request_complete_sync @ 0001ea70 size=160

bool node_state_consumer_call_lifecycle_request_complete_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0002725c,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync
                    (uVar1,"LifecycleRequestComplete",uVar2,0,0xffffffff,param_5,param_6);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_4);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_complete_get_node_state @ 0001eb10 size=44

void node_state_consumer_complete_get_node_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000271c8,param_3,param_4);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_set_session_state @ 0001eb3c size=40

void node_state_consumer_complete_set_session_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_get_session_state @ 0001eb64 size=44

void node_state_consumer_complete_get_session_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000271c8,param_3,param_4);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_get_application_mode @ 0001eb90 size=44

void node_state_consumer_complete_get_application_mode
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000271c8,param_3,param_4);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_register_shutdown_client @ 0001ebbc size=40

void node_state_consumer_complete_register_shutdown_client
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_un_register_shutdown_client @ 0001ebe4 size=40

void node_state_consumer_complete_un_register_shutdown_client
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_register_session @ 0001ec0c size=52

void node_state_consumer_complete_register_session
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_un_register_session @ 0001ec34 size=40

void node_state_consumer_complete_un_register_session
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_get_app_health_count @ 0001ec5c size=40

void node_state_consumer_complete_get_app_health_count
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_00023f30,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_get_interface_version @ 0001ec84 size=40

void node_state_consumer_complete_get_interface_version
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_00023f30,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_lifecycle_request_complete @ 0001ecac size=40

void node_state_consumer_complete_lifecycle_request_complete
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_proxy_get_type @ 0001ecd4 size=188

int node_state_consumer_proxy_get_type(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined1 *local_1c;
  int local_18;
  int local_14;
  
  iVar1 = DAT_00030ef8;
  DataMemoryBarrier(0xf);
  if ((DAT_00030ef8 == 0) && (iVar2 = g_once_init_enter(&DAT_00030ef8), iVar2 != 0)) {
    uVar3 = g_dbus_proxy_get_type();
    uVar4 = g_intern_static_string("NodeStateConsumerProxy");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0xcc,FUN_0001d650,0x14,FUN_0001ef00,0);
    local_18 = iVar1;
    local_14 = iVar1;
    local_1c = &LAB_0001ca94;
    uVar4 = node_state_consumer_get_type();
    g_type_add_interface_static(uVar3,uVar4,&local_1c);
    g_once_init_leave(&DAT_00030ef8,uVar3);
  }
  return DAT_00030ef8;
}



//==== FUN_0001ed90 @ 0001ed90 size=92

undefined4 FUN_0001ed90(undefined4 param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = node_state_consumer_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_proxy_get_cached_property(uVar1,"BootMode");
  if (iVar3 == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = g_variant_get_int32();
    g_variant_unref(iVar3);
  }
  return uVar1;
}



//==== FUN_0001edec @ 0001edec size=92

undefined4 FUN_0001edec(undefined4 param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = node_state_consumer_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_proxy_get_cached_property(uVar1,"WakeUpReason");
  if (iVar3 == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = g_variant_get_int32();
    g_variant_unref(iVar3);
  }
  return uVar1;
}



//==== FUN_0001ee48 @ 0001ee48 size=92

undefined4 FUN_0001ee48(undefined4 param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = node_state_consumer_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_proxy_get_cached_property(uVar1,"ShutdownReason");
  if (iVar3 == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = g_variant_get_int32();
    g_variant_unref(iVar3);
  }
  return uVar1;
}



//==== FUN_0001eea4 @ 0001eea4 size=92

undefined4 FUN_0001eea4(undefined4 param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = node_state_consumer_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_proxy_get_cached_property(uVar1,"RestartReason");
  if (iVar3 == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = g_variant_get_int32();
    g_variant_unref(iVar3);
  }
  return uVar1;
}



//==== FUN_0001ef00 @ 0001ef00 size=60

void FUN_0001ef00(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = node_state_consumer_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  g_dbus_proxy_set_interface_info(uVar1,&DAT_000267b0);
  return;
}



//==== FUN_0001ef3c @ 0001ef3c size=304

void FUN_0001ef3c(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = node_state_consumer_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_1c);
  while (iVar3 = g_variant_iter_next(local_1c,"{&sv}",&local_20,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_000267b0,local_20);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_20);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_1c);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_000267b0);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(*param_3);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
    iVar3 = param_3[1];
    param_3 = param_3 + 1;
  }
  return;
}



//==== FUN_0001f06c @ 0001f06c size=68

void FUN_0001f06c(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_00030eec,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== node_state_consumer_proxy_new @ 0001f0b0 size=160

void node_state_consumer_proxy_new
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = node_state_consumer_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name",
             "org.genivi.NodeStateManager.Consumer",0);
  return;
}



//==== node_state_consumer_proxy_new_finish @ 0001f150 size=96

undefined4 node_state_consumer_proxy_new_finish(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  uVar1 = node_state_consumer_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== node_state_consumer_proxy_new_sync @ 0001f1b0 size=180

void node_state_consumer_proxy_new_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.NodeStateManager.Consumer",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = node_state_consumer_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== node_state_consumer_proxy_new_for_bus @ 0001f264 size=160

void node_state_consumer_proxy_new_for_bus
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = node_state_consumer_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name","org.genivi.NodeStateManager.Consumer",0);
  return;
}



//==== node_state_consumer_proxy_new_for_bus_finish @ 0001f304 size=96

undefined4 node_state_consumer_proxy_new_for_bus_finish(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  uVar1 = node_state_consumer_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== node_state_consumer_proxy_new_for_bus_sync @ 0001f364 size=180

void node_state_consumer_proxy_new_for_bus_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.NodeStateManager.Consumer",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = node_state_consumer_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== node_state_consumer_skeleton_get_type @ 0001f418 size=188

int node_state_consumer_skeleton_get_type(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined1 *local_1c;
  int local_18;
  int local_14;
  
  iVar1 = DAT_00030efc;
  DataMemoryBarrier(0xf);
  if ((DAT_00030efc == 0) && (iVar2 = g_once_init_enter(&DAT_00030efc), iVar2 != 0)) {
    uVar3 = g_dbus_interface_skeleton_get_type();
    uVar4 = g_intern_static_string("NodeStateConsumerSkeleton");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0x98,FUN_0001d6e4,0x14,FUN_0001f8f4,0);
    local_18 = iVar1;
    local_14 = iVar1;
    local_1c = &LAB_0001cae0;
    uVar4 = node_state_consumer_get_type();
    g_type_add_interface_static(uVar3,uVar4,&local_1c);
    g_once_init_leave(&DAT_00030efc,uVar3);
  }
  return DAT_00030efc;
}



//==== FUN_0001f4d4 @ 0001f4d4 size=144

undefined4 FUN_0001f4d4(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10))
    ;
  }
  uVar1 = g_value_get_int(*(int *)(**(int **)(iVar2 + 0x10) + 4) + 0x48);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)
              (*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  return uVar1;
}



//==== FUN_0001f564 @ 0001f564 size=144

undefined4 FUN_0001f564(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10))
    ;
  }
  uVar1 = g_value_get_int(*(int *)(**(int **)(iVar2 + 0x10) + 4) + 0x30);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)
              (*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  return uVar1;
}



//==== FUN_0001f5f4 @ 0001f5f4 size=144

undefined4 FUN_0001f5f4(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10))
    ;
  }
  uVar1 = g_value_get_int(*(int *)(**(int **)(iVar2 + 0x10) + 4) + 0x18);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)
              (*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  return uVar1;
}



//==== FUN_0001f684 @ 0001f684 size=140

undefined4 FUN_0001f684(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10))
    ;
  }
  uVar1 = g_value_get_int(*(undefined4 *)(**(int **)(iVar2 + 0x10) + 4));
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)
              (*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  return uVar1;
}



//==== FUN_0001f710 @ 0001f710 size=172

void FUN_0001f710(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_interface_skeleton_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_interface_skeleton_get_connection();
  if (iVar3 != 0) {
    g_type_check_instance_cast(uVar1,uVar2);
    uVar1 = g_dbus_interface_skeleton_get_object_path();
    uVar2 = g_variant_new("(sii)",param_2,param_3,param_4);
    g_dbus_connection_emit_signal
              (iVar3,0,uVar1,"org.genivi.NodeStateManager.Consumer","SessionStateChanged",uVar2,0);
  }
  return;
}



//==== FUN_0001f7bc @ 0001f7bc size=156

void FUN_0001f7bc(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_interface_skeleton_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_interface_skeleton_get_connection();
  if (iVar3 != 0) {
    g_type_check_instance_cast(uVar1,uVar2);
    uVar1 = g_dbus_interface_skeleton_get_object_path();
    uVar2 = g_variant_new(&DAT_000243b8,param_2);
    g_dbus_connection_emit_signal
              (iVar3,0,uVar1,"org.genivi.NodeStateManager.Consumer","NodeApplicationMode",uVar2,0);
  }
  return;
}



//==== FUN_0001f858 @ 0001f858 size=156

void FUN_0001f858(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_interface_skeleton_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_interface_skeleton_get_connection();
  if (iVar3 != 0) {
    g_type_check_instance_cast(uVar1,uVar2);
    uVar1 = g_dbus_interface_skeleton_get_object_path();
    uVar2 = g_variant_new(&DAT_000243b8,param_2);
    g_dbus_connection_emit_signal
              (iVar3,0,uVar1,"org.genivi.NodeStateManager.Consumer","NodeState",uVar2,0);
  }
  return;
}



//==== FUN_0001f8f4 @ 0001f8f4 size=260

void FUN_0001f8f4(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 *puVar3;
  undefined4 *puVar4;
  int iVar5;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*(code *)g_thread_functions_for_glib_use._0_4_)();
  iVar5 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar2 + 0x10) = uVar1;
  uVar1 = g_main_context_get_thread_default();
  puVar4 = *(undefined4 **)(param_1 + 0x10);
  *(undefined4 *)(iVar5 + 0xc) = uVar1;
  if (puVar4[3] != 0) {
    g_main_context_ref();
    puVar4 = *(undefined4 **)(param_1 + 0x10);
  }
  uVar1 = g_value_array_new(4);
  puVar3 = *(undefined4 **)(param_1 + 0x10);
  *puVar4 = uVar1;
  g_value_array_append(*puVar3,0);
  g_value_init(*(undefined4 *)(**(int **)(param_1 + 0x10) + 4),0x18);
  g_value_array_append(**(undefined4 **)(param_1 + 0x10),0);
  g_value_init(*(int *)(**(int **)(param_1 + 0x10) + 4) + 0x18);
  g_value_array_append(**(undefined4 **)(param_1 + 0x10),0);
  g_value_init(*(int *)(**(int **)(param_1 + 0x10) + 4) + 0x30,0x18);
  g_value_array_append(**(undefined4 **)(param_1 + 0x10),0);
  g_value_init(*(int *)(**(int **)(param_1 + 0x10) + 4) + 0x48,0x18);
  return;
}



//==== FUN_0001f9f8 @ 0001f9f8 size=268

undefined4 FUN_0001f9f8(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_000267b0,in_stack_00000000);
  if (iVar3 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateConsumer.c",0xe69,
               "_node_state_consumer_skeleton_handle_set_property","info != NULL");
  }
  iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
  if (iVar4 == 0) {
    uVar1 = g_dbus_error_quark();
    g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
    uVar1 = 0;
  }
  else {
    if (*(int *)(iVar3 + 0x18) == 0) {
      g_dbus_gvariant_to_gvalue(in_stack_00000004,&local_30);
    }
    else {
      g_value_set_variant(&local_30,in_stack_00000004);
    }
    uVar1 = g_type_check_instance_cast(puVar2,0x50);
    g_object_set_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
    g_value_unset(&local_30);
    uVar1 = 1;
  }
  return uVar1;
}



//==== FUN_0001fb08 @ 0001fb08 size=260

undefined4 FUN_0001fb08(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_000267b0,in_stack_00000000);
  if (iVar3 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateConsumer.c",0xe47,
               "_node_state_consumer_skeleton_handle_get_property","info != NULL");
  }
  iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
  if (iVar4 == 0) {
    uVar1 = g_dbus_error_quark();
    g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
    uVar1 = 0;
  }
  else {
    g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
    uVar1 = g_type_check_instance_cast(puVar2,0x50);
    g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
    uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
    uVar1 = g_dbus_gvalue_to_gvariant(&local_30,uVar1);
    g_value_unset(&local_30);
  }
  return uVar1;
}



//==== FUN_0001fc10 @ 0001fc10 size=612

void FUN_0001fc10(void)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  undefined4 in_r3;
  int iVar7;
  int iVar8;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined4 local_80;
  undefined4 local_7c;
  undefined4 local_78;
  undefined4 local_74;
  undefined4 local_70;
  undefined4 local_6c;
  undefined1 auStack_68 [68];
  
  uVar1 = node_state_consumer_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_80 = 0;
  local_7c = 0;
  local_78 = 0;
  local_74 = 0;
  local_70 = 0;
  local_6c = 0;
  iVar2 = g_dbus_method_invocation_get_method_info(in_stack_00000008);
  if (iVar2 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateConsumer.c",0xe0c,
               "_node_state_consumer_skeleton_handle_method_call","info != NULL");
  }
  iVar3 = g_variant_n_children(in_stack_00000004);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar3 = iVar3 + 2;
    iVar8 = 2;
  }
  else {
    iVar8 = 3;
    iVar3 = iVar3 + 3;
  }
  iVar4 = g_malloc0_n(iVar3,0x18);
  uVar5 = node_state_consumer_get_type();
  g_value_init(iVar4,uVar5);
  g_value_set_object(iVar4,uVar1);
  uVar1 = g_dbus_method_invocation_get_type();
  g_value_init(iVar4 + 0x18,uVar1);
  g_value_set_object(iVar4 + 0x18,in_stack_00000008);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar7 = 2;
  }
  else {
    uVar1 = g_unix_fd_list_get_type();
    iVar7 = 3;
    g_value_init(iVar4 + 0x30,uVar1);
    g_dbus_method_invocation_get_message(in_stack_00000008);
    uVar1 = g_dbus_message_get_unix_fd_list();
    g_value_set_object(iVar4 + 0x30,uVar1);
  }
  g_variant_iter_init(auStack_68,in_stack_00000004);
  iVar8 = (iVar7 - iVar8) * 4;
  iVar7 = iVar4 + iVar7 * 0x18;
  while (iVar6 = g_variant_iter_next_value(auStack_68), iVar6 != 0) {
    if (*(int *)(*(int *)(*(int *)(iVar2 + 8) + iVar8) + 0x10) == 0) {
      g_dbus_gvariant_to_gvalue(iVar6,iVar7);
    }
    else {
      g_value_init(iVar7,0x54);
      g_value_set_variant(iVar7,iVar6);
    }
    iVar7 = iVar7 + 0x18;
    g_variant_unref(iVar6);
    iVar8 = iVar8 + 4;
  }
  uVar1 = g_signal_lookup(*(undefined4 *)(iVar2 + 0x14),uVar5);
  g_value_init(&local_80,0x14);
  g_signal_emitv(iVar4,uVar1,0,&local_80);
  iVar2 = g_value_get_boolean(&local_80);
  if (iVar2 == 0) {
    uVar1 = g_dbus_error_quark();
    g_dbus_method_invocation_return_error
              (in_stack_00000008,uVar1,0x13,"Method %s is not implemented on interface %s",
               in_stack_00000000,in_r3);
  }
  g_value_unset(&local_80);
  if (iVar3 != 0) {
    iVar8 = 0;
    iVar2 = iVar4;
    do {
      iVar8 = iVar8 + 1;
      g_value_unset(iVar2);
      iVar2 = iVar2 + 0x18;
    } while (iVar8 != iVar3);
  }
  g_free(iVar4);
  return;
}



//==== FUN_00020098 @ 00020098 size=724

undefined4 FUN_00020098(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  undefined4 *puVar7;
  int *piVar8;
  int *piVar9;
  int iVar10;
  bool bVar11;
  undefined1 auStack_a0 [64];
  undefined1 auStack_60 [80];
  
  uVar4 = node_state_consumer_skeleton_get_type();
  iVar5 = g_type_check_instance_cast(param_1,uVar4);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(*(int *)(iVar5 + 0x10) + 0x10))
    ;
  }
  iVar6 = *(int *)(iVar5 + 0x10);
  bVar11 = *(int *)(iVar6 + 8) == 0;
  if (!bVar11) {
    g_source_destroy();
    iVar6 = *(int *)(iVar5 + 0x10);
    *(undefined4 *)(iVar6 + 8) = 0;
  }
  if (g_threads_got_initialized == 0) {
    if (bVar11) {
      return 0;
    }
  }
  else {
    uVar4 = (*(code *)g_thread_functions_for_glib_use._12_4_)(*(undefined4 *)(iVar6 + 0x10));
    if (bVar11) {
      return uVar4;
    }
  }
  uVar4 = node_state_consumer_skeleton_get_type();
  iVar5 = g_type_check_instance_cast(iVar5,uVar4);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(*(int *)(iVar5 + 0x10) + 0x10))
    ;
  }
  uVar4 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_a0,uVar4);
  uVar4 = g_variant_type_checked_(&DAT_000272d4);
  g_variant_builder_init(auStack_60,uVar4);
  piVar9 = *(int **)(iVar5 + 0x10);
  puVar7 = (undefined4 *)piVar9[1];
  if (puVar7 != (undefined4 *)0x0) {
    iVar6 = 0;
    while( true ) {
      piVar8 = (int *)*puVar7;
      iVar10 = *(int *)(*piVar9 + 4) + piVar8[1] * 0x18 + -0x18;
      iVar1 = FUN_0001d124(iVar10,piVar8 + 2);
      if (iVar1 == 0) {
        iVar6 = iVar6 + 1;
        uVar4 = g_variant_type_checked_(*(undefined4 *)(*piVar8 + 8));
        uVar4 = g_dbus_gvalue_to_gvariant(iVar10,uVar4);
        g_variant_builder_add(auStack_a0,&DAT_000272d8,*(undefined4 *)(*piVar8 + 4),uVar4);
        g_variant_unref(uVar4);
        puVar7 = (undefined4 *)puVar7[1];
      }
      else {
        puVar7 = (undefined4 *)puVar7[1];
      }
      if (puVar7 == (undefined4 *)0x0) break;
      piVar9 = *(int **)(iVar5 + 0x10);
    }
    if (iVar6 != 0) {
      uVar4 = g_dbus_interface_skeleton_get_type();
      g_type_check_instance_cast(iVar5,uVar4);
      uVar2 = g_dbus_interface_skeleton_get_connection();
      g_type_check_instance_cast(iVar5,uVar4);
      uVar4 = g_dbus_interface_skeleton_get_object_path();
      uVar3 = g_variant_new("(sa{sv}as)","org.genivi.NodeStateManager.Consumer",auStack_a0,
                            auStack_60);
      g_dbus_connection_emit_signal
                (uVar2,0,uVar4,"org.freedesktop.DBus.Properties","PropertiesChanged",uVar3,0);
      goto LAB_00020008;
    }
  }
  g_variant_builder_clear(auStack_a0);
  g_variant_builder_clear(auStack_60);
LAB_00020008:
  g_list_foreach(*(undefined4 *)(*(int *)(iVar5 + 0x10) + 4),FUN_0001cfb0,0);
  g_list_free(*(undefined4 *)(*(int *)(iVar5 + 0x10) + 4));
  iVar5 = *(int *)(iVar5 + 0x10);
  bVar11 = g_threads_got_initialized != 0;
  *(undefined4 *)(iVar5 + 4) = 0;
  *(undefined4 *)(iVar5 + 8) = 0;
  if (bVar11) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)(*(undefined4 *)(iVar5 + 0x10));
  }
  return 0;
}



//==== FUN_0002014c @ 0002014c size=252

void FUN_0002014c(undefined4 param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *puVar5;
  undefined *puVar6;
  undefined1 auStack_60 [68];
  
  uVar1 = node_state_consumer_skeleton_get_type();
  puVar6 = &DAT_00026820;
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  puVar5 = &UNK_00026908;
  uVar2 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_60,uVar2);
  do {
    if ((*(uint *)(puVar5 + 0xc) & 1) == 0) {
LAB_00020194:
      puVar5 = *(undefined **)(puVar6 + 4);
    }
    else {
      uVar2 = g_dbus_interface_skeleton_get_type();
      g_type_check_instance_cast(uVar1,uVar2);
      uVar3 = g_dbus_interface_skeleton_get_connection();
      g_type_check_instance_cast(uVar1,uVar2);
      uVar2 = g_dbus_interface_skeleton_get_object_path();
      iVar4 = FUN_0001fb08(uVar3,0,uVar2,"org.genivi.NodeStateManager.Consumer",
                           *(undefined4 *)(puVar5 + 4),0,uVar1);
      if (iVar4 == 0) goto LAB_00020194;
      g_variant_take_ref();
      g_variant_builder_add(auStack_60,&DAT_000272d8,*(undefined4 *)(puVar5 + 4),iVar4);
      g_variant_unref(iVar4);
      puVar5 = *(undefined **)(puVar6 + 4);
    }
    puVar6 = puVar6 + 4;
    if (puVar5 == (undefined *)0x0) {
      g_variant_builder_end(auStack_60);
      return;
    }
  } while( true );
}



//==== FUN_0002024c @ 0002024c size=244

void FUN_0002024c(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10))
    ;
  }
  iVar3 = *(int *)(iVar2 + 0x10);
  if ((*(int *)(iVar3 + 4) != 0) && (*(int *)(iVar3 + 8) == 0)) {
    uVar1 = g_idle_source_new();
    iVar5 = *(int *)(iVar2 + 0x10);
    *(undefined4 *)(iVar3 + 8) = uVar1;
    g_source_set_priority(*(undefined4 *)(iVar5 + 8),0);
    uVar4 = *(undefined4 *)(*(int *)(iVar2 + 0x10) + 8);
    uVar1 = g_object_ref(iVar2);
    g_source_set_callback(uVar4,0x1fe78,uVar1,g_object_unref);
    g_source_attach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 8),
                    *(undefined4 *)(*(int *)(iVar2 + 0x10) + 0xc));
    g_source_unref(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 8));
  }
  if (g_threads_got_initialized == 0) {
    return;
  }
  (*(code *)g_thread_functions_for_glib_use._12_4_)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  return;
}



//==== FUN_00020340 @ 00020340 size=496

void FUN_00020340(undefined4 param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int *piVar4;
  undefined4 *puVar5;
  undefined4 uVar6;
  int iVar7;
  int iVar8;
  int iVar9;
  int iVar10;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (3 < param_2 - 1U) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateConsumer.c",0xf78,"node_state_consumer_skeleton_set_property",
               "prop_id != 0 && prop_id - 1 < 4");
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10))
    ;
  }
  g_object_freeze_notify(param_1);
  iVar9 = param_2 * 0x18 + -0x18;
  iVar3 = FUN_0001d124(param_3,*(int *)(**(int **)(iVar2 + 0x10) + 4) + iVar9);
  if (iVar3 == 0) {
    uVar1 = g_dbus_interface_skeleton_get_type();
    g_type_check_instance_cast(iVar2,uVar1);
    iVar3 = g_dbus_interface_skeleton_get_connection();
    if (iVar3 == 0) {
      iVar3 = *(int *)(**(int **)(iVar2 + 0x10) + 4) + iVar9;
    }
    else {
      iVar8 = *(int *)(&DAT_00026820 + (param_2 - 1U) * 4);
      iVar10 = *(int *)(**(int **)(iVar2 + 0x10) + 4);
      iVar3 = iVar10 + iVar9;
      for (puVar5 = (undefined4 *)(*(int **)(iVar2 + 0x10))[1]; puVar5 != (undefined4 *)0x0;
          puVar5 = (undefined4 *)puVar5[1]) {
        if (iVar8 == *(int *)*puVar5) goto LAB_000204e0;
      }
      piVar4 = (int *)g_malloc0(0x20);
      iVar7 = *(int *)(iVar2 + 0x10);
      piVar4[1] = param_2;
      *piVar4 = iVar8;
      uVar1 = g_list_prepend(*(undefined4 *)(iVar7 + 4),piVar4);
      uVar6 = *(undefined4 *)(iVar10 + iVar9);
      *(undefined4 *)(iVar7 + 4) = uVar1;
      g_value_init(piVar4 + 2,uVar6);
      g_value_copy(iVar3,piVar4 + 2);
      iVar3 = *(int *)(**(int **)(iVar2 + 0x10) + 4) + iVar9;
    }
LAB_000204e0:
    g_value_copy(param_3,iVar3);
    g_object_notify_by_pspec(param_1,param_4);
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)
              (*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  g_object_thaw_notify(param_1);
  return;
}



//==== FUN_00020534 @ 00020534 size=216

void FUN_00020534(undefined4 param_1,int param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (3 < param_2 - 1U) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateConsumer.c",0xf0c,"node_state_consumer_skeleton_get_property",
               "prop_id != 0 && prop_id - 1 < 4");
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._4_4_)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10))
    ;
  }
  g_value_copy(*(int *)(**(int **)(iVar2 + 0x10) + 4) + param_2 * 0x18 + -0x18,param_3);
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._12_4_)
              (*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  return;
}



//==== FUN_00020610 @ 00020610 size=196

void FUN_00020610(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_value_array_free(**(undefined4 **)(iVar2 + 0x10));
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),FUN_0001cfb0,0);
  g_list_free(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4));
  iVar3 = *(int *)(iVar2 + 0x10);
  if (*(int *)(iVar3 + 8) != 0) {
    g_source_destroy();
    iVar3 = *(int *)(iVar2 + 0x10);
  }
  if (*(int *)(iVar3 + 0xc) != 0) {
    g_main_context_unref();
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._16_4_)
              (*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_00030ef0,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== node_state_consumer_skeleton_new @ 000206d4 size=40

void node_state_consumer_skeleton_new(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = node_state_consumer_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== FUN_00020728 @ 00020728 size=404

void FUN_00020728(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-request-node-restart",*param_1,2,0xc,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,3,uVar1,0x18,0x1c);
  g_signal_new("handle-set-application-mode",*param_1,2,0x14,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,2,uVar1,0x18);
  g_signal_new("handle-set-node-state",*param_1,2,0x1c,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,2,uVar1,0x18);
  g_signal_new("handle-set-boot-mode",*param_1,2,0x18,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,2,uVar1,0x18);
  g_signal_new("handle-set-app-health-status",*param_1,2,0x10,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,3,uVar1,0x40,0x14);
  g_signal_new("handle-check-luc-required",*param_1,2,8,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,1,uVar1);
  return;
}



//==== FUN_000208bc @ 000208bc size=128

void FUN_000208bc(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_00030f00 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_00021738;
  *(undefined **)(iVar1 + 0x10) = &DAT_000206fc;
  *(undefined **)(iVar1 + 0xc) = &DAT_00020700;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(code **)(iVar1 + 0x48) = FUN_00020a74;
  *(code **)(iVar1 + 0x44) = FUN_00021608;
  return;
}



//==== FUN_0002093c @ 0002093c size=28

void FUN_0002093c(int param_1)

{
  g_value_unset(param_1 + 8);
  g_free(param_1);
  return;
}



//==== FUN_00020958 @ 00020958 size=128

void FUN_00020958(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_00030f04 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_000220bc;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_00020708;
  *(code **)(iVar1 + 0x4c) = FUN_00022078;
  *(undefined **)(iVar1 + 0x50) = &DAT_00020720;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_00020714;
  return;
}



//==== node_state_lifecycle_control_interface_info @ 000209d8 size=12

undefined * node_state_lifecycle_control_interface_info(void)

{
  return &DAT_000273b0;
}



//==== node_state_lifecycle_control_override_properties @ 000209e4 size=8

int node_state_lifecycle_control_override_properties(undefined4 param_1,int param_2)

{
  return param_2 + -1;
}



//==== node_state_lifecycle_control_get_type @ 000209ec size=136

int node_state_lifecycle_control_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if ((DAT_00030f08 == 0) && (iVar1 = g_once_init_enter(&DAT_00030f08), iVar1 != 0)) {
    uVar2 = g_intern_static_string("NodeStateLifecycleControl");
    uVar2 = g_type_register_static_simple(8,uVar2,0x20,FUN_00020728,0,0,0);
    g_type_interface_add_prerequisite(uVar2,0x50);
    g_once_init_leave(&DAT_00030f08,uVar2);
  }
  return DAT_00030f08;
}



//==== FUN_00020a74 @ 00020a74 size=300

void FUN_00020a74(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  undefined1 auStack_60 [64];
  
  iVar1 = g_dbus_interface_info_lookup_signal(&DAT_000273b0,param_3);
  if (iVar1 != 0) {
    iVar7 = 0;
    iVar2 = g_variant_n_children(param_4);
    iVar2 = iVar2 + 1;
    iVar3 = g_malloc0_n(iVar2,0x18);
    uVar4 = node_state_lifecycle_control_get_type();
    g_value_init(iVar3,uVar4);
    g_value_set_object(iVar3,param_1);
    g_variant_iter_init(auStack_60,param_4);
    iVar6 = iVar3;
    while( true ) {
      iVar6 = iVar6 + 0x18;
      iVar5 = g_variant_iter_next_value(auStack_60);
      if (iVar5 == 0) break;
      if (*(int *)(*(int *)(*(int *)(iVar1 + 8) + iVar7) + 0x10) == 0) {
        g_dbus_gvariant_to_gvalue(iVar5,iVar6);
      }
      else {
        g_value_init(iVar6,0x54);
        g_value_set_variant(iVar6,iVar5);
      }
      iVar7 = iVar7 + 4;
      g_variant_unref(iVar5);
    }
    uVar4 = g_signal_lookup(*(undefined4 *)(iVar1 + 0x10),uVar4);
    g_signal_emitv(iVar3,uVar4,0,0);
    if (iVar2 != 0) {
      iVar1 = 0;
      iVar6 = iVar3;
      do {
        iVar1 = iVar1 + 1;
        g_value_unset(iVar6);
        iVar6 = iVar6 + 0x18;
      } while (iVar2 != iVar1);
    }
    g_free(iVar3);
  }
  return;
}



//==== node_state_lifecycle_control_call_request_node_restart @ 00020ba0 size=124

void node_state_lifecycle_control_call_request_node_restart
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000276f0,param_2,param_3);
  g_dbus_proxy_call(uVar1,"RequestNodeRestart",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== node_state_lifecycle_control_call_request_node_restart_finish @ 00020c1c size=92

bool node_state_lifecycle_control_call_request_node_restart_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_lifecycle_control_call_request_node_restart_sync @ 00020c78 size=160

bool node_state_lifecycle_control_call_request_node_restart_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000276f0,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"RequestNodeRestart",uVar2,0,0xffffffff,param_5,param_6);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_4);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_lifecycle_control_call_set_application_mode @ 00020d18 size=116

void node_state_lifecycle_control_call_set_application_mode
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000243b8,param_2);
  g_dbus_proxy_call(uVar1,"SetApplicationMode",uVar2,0,0xffffffff,param_3,param_4,param_5);
  return;
}



//==== node_state_lifecycle_control_call_set_application_mode_finish @ 00020d8c size=92

bool node_state_lifecycle_control_call_set_application_mode_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_lifecycle_control_call_set_application_mode_sync @ 00020de8 size=152

bool node_state_lifecycle_control_call_set_application_mode_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000243b8,param_2);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"SetApplicationMode",uVar2,0,0xffffffff,param_4,param_5);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_3);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_lifecycle_control_call_set_node_state @ 00020e80 size=116

void node_state_lifecycle_control_call_set_node_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000243b8,param_2);
  g_dbus_proxy_call(uVar1,"SetNodeState",uVar2,0,0xffffffff,param_3,param_4,param_5);
  return;
}



//==== node_state_lifecycle_control_call_set_node_state_finish @ 00020ef4 size=92

bool node_state_lifecycle_control_call_set_node_state_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_lifecycle_control_call_set_node_state_sync @ 00020f50 size=152

bool node_state_lifecycle_control_call_set_node_state_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000243b8,param_2);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"SetNodeState",uVar2,0,0xffffffff,param_4,param_5);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_3);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_lifecycle_control_call_set_boot_mode @ 00020fe8 size=116

void node_state_lifecycle_control_call_set_boot_mode
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000243b8,param_2);
  g_dbus_proxy_call(uVar1,"SetBootMode",uVar2,0,0xffffffff,param_3,param_4,param_5);
  return;
}



//==== node_state_lifecycle_control_call_set_boot_mode_finish @ 0002105c size=92

bool node_state_lifecycle_control_call_set_boot_mode_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_lifecycle_control_call_set_boot_mode_sync @ 000210b8 size=152

bool node_state_lifecycle_control_call_set_boot_mode_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000243b8,param_2);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"SetBootMode",uVar2,0,0xffffffff,param_4,param_5);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_3);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_lifecycle_control_call_set_app_health_status @ 00021150 size=124

void node_state_lifecycle_control_call_set_app_health_status
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_00027728,param_2,param_3);
  g_dbus_proxy_call(uVar1,"SetAppHealthStatus",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== node_state_lifecycle_control_call_set_app_health_status_finish @ 000211cc size=92

bool node_state_lifecycle_control_call_set_app_health_status_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_lifecycle_control_call_set_app_health_status_sync @ 00021228 size=160

bool node_state_lifecycle_control_call_set_app_health_status_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_00027728,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"SetAppHealthStatus",uVar2,0,0xffffffff,param_5,param_6);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_4);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_lifecycle_control_call_check_luc_required @ 000212c8 size=108

void node_state_lifecycle_control_call_check_luc_required
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000271b4);
  g_dbus_proxy_call(uVar1,"CheckLucRequired",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== node_state_lifecycle_control_call_check_luc_required_finish @ 00021334 size=92

bool node_state_lifecycle_control_call_check_luc_required_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_00027758,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_lifecycle_control_call_check_luc_required_sync @ 00021390 size=144

bool node_state_lifecycle_control_call_check_luc_required_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_000271b4);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"CheckLucRequired",uVar2,0,0xffffffff,param_3,param_4);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_00027758,param_2);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_lifecycle_control_complete_request_node_restart @ 00021420 size=40

void node_state_lifecycle_control_complete_request_node_restart
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_lifecycle_control_complete_set_application_mode @ 00021448 size=40

void node_state_lifecycle_control_complete_set_application_mode
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_lifecycle_control_complete_set_node_state @ 00021470 size=40

void node_state_lifecycle_control_complete_set_node_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_lifecycle_control_complete_set_boot_mode @ 00021498 size=40

void node_state_lifecycle_control_complete_set_boot_mode
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_lifecycle_control_complete_set_app_health_status @ 000214c0 size=40

void node_state_lifecycle_control_complete_set_app_health_status
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_lifecycle_control_complete_check_luc_required @ 000214e8 size=40

void node_state_lifecycle_control_complete_check_luc_required
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_00027758,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_lifecycle_control_proxy_get_type @ 00021510 size=188

int node_state_lifecycle_control_proxy_get_type(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  iVar1 = DAT_00030f0c;
  DataMemoryBarrier(0xf);
  if ((DAT_00030f0c == 0) && (iVar2 = g_once_init_enter(&DAT_00030f0c), iVar2 != 0)) {
    uVar3 = g_dbus_proxy_get_type();
    uVar4 = g_intern_static_string("NodeStateLifecycleControlProxy");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0xcc,FUN_000208bc,0x14,FUN_000215cc,0);
    local_18 = iVar1;
    local_14 = iVar1;
    local_1c = &DAT_00020704;
    uVar4 = node_state_lifecycle_control_get_type();
    g_type_add_interface_static(uVar3,uVar4,&local_1c);
    g_once_init_leave(&DAT_00030f0c,uVar3);
  }
  return DAT_00030f0c;
}



//==== FUN_000215cc @ 000215cc size=60

void FUN_000215cc(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = node_state_lifecycle_control_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  g_dbus_proxy_set_interface_info(uVar1,&DAT_000273b0);
  return;
}



//==== FUN_00021608 @ 00021608 size=304

void FUN_00021608(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = node_state_lifecycle_control_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_1c);
  while (iVar3 = g_variant_iter_next(local_1c,"{&sv}",&local_20,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_000273b0,local_20);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_20);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_1c);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_000273b0);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(*param_3);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
    iVar3 = param_3[1];
    param_3 = param_3 + 1;
  }
  return;
}



//==== FUN_00021738 @ 00021738 size=68

void FUN_00021738(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_lifecycle_control_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_00030f00,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== node_state_lifecycle_control_proxy_new @ 0002177c size=160

void node_state_lifecycle_control_proxy_new
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = node_state_lifecycle_control_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name",
             "org.genivi.NodeStateManager.LifecycleControl",0);
  return;
}



//==== node_state_lifecycle_control_proxy_new_finish @ 0002181c size=96

undefined4 node_state_lifecycle_control_proxy_new_finish(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  uVar1 = node_state_lifecycle_control_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== node_state_lifecycle_control_proxy_new_sync @ 0002187c size=180

void node_state_lifecycle_control_proxy_new_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_lifecycle_control_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.NodeStateManager.LifecycleControl",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = node_state_lifecycle_control_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== node_state_lifecycle_control_proxy_new_for_bus @ 00021930 size=160

void node_state_lifecycle_control_proxy_new_for_bus
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = node_state_lifecycle_control_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name",
             "org.genivi.NodeStateManager.LifecycleControl",0);
  return;
}



//==== node_state_lifecycle_control_proxy_new_for_bus_finish @ 000219d0 size=96

undefined4
node_state_lifecycle_control_proxy_new_for_bus_finish(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  uVar1 = node_state_lifecycle_control_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== node_state_lifecycle_control_proxy_new_for_bus_sync @ 00021a30 size=180

void node_state_lifecycle_control_proxy_new_for_bus_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_lifecycle_control_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.NodeStateManager.LifecycleControl",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = node_state_lifecycle_control_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== node_state_lifecycle_control_skeleton_get_type @ 00021ae4 size=188

int node_state_lifecycle_control_skeleton_get_type(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  iVar1 = DAT_00030f10;
  DataMemoryBarrier(0xf);
  if ((DAT_00030f10 == 0) && (iVar2 = g_once_init_enter(&DAT_00030f10), iVar2 != 0)) {
    uVar3 = g_dbus_interface_skeleton_get_type();
    uVar4 = g_intern_static_string("NodeStateLifecycleControlSkeleton");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0x98,FUN_00020958,0x14,FUN_00021ba0,0);
    local_18 = iVar1;
    local_14 = iVar1;
    local_1c = &DAT_00020724;
    uVar4 = node_state_lifecycle_control_get_type();
    g_type_add_interface_static(uVar3,uVar4,&local_1c);
    g_once_init_leave(&DAT_00030f10,uVar3);
  }
  return DAT_00030f10;
}



//==== FUN_00021ba0 @ 00021ba0 size=88

void FUN_00021ba0(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = node_state_lifecycle_control_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*(code *)g_thread_functions_for_glib_use._0_4_)();
  iVar3 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar2 + 0x10) = uVar1;
  uVar1 = g_main_context_get_thread_default();
  iVar2 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar3 + 0xc) = uVar1;
  if (*(int *)(iVar2 + 0xc) == 0) {
    return;
  }
  g_main_context_ref();
  return;
}



//==== FUN_00021bf8 @ 00021bf8 size=268

undefined4 FUN_00021bf8(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = node_state_lifecycle_control_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_000273b0,in_stack_00000000);
  if (iVar3 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateLifecycleControl.c",0x769,
               "_node_state_lifecycle_control_skeleton_handle_set_property","info != NULL");
  }
  iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
  if (iVar4 == 0) {
    uVar1 = g_dbus_error_quark();
    g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
    uVar1 = 0;
  }
  else {
    if (*(int *)(iVar3 + 0x18) == 0) {
      g_dbus_gvariant_to_gvalue(in_stack_00000004,&local_30);
    }
    else {
      g_value_set_variant(&local_30,in_stack_00000004);
    }
    uVar1 = g_type_check_instance_cast(puVar2,0x50);
    g_object_set_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
    g_value_unset(&local_30);
    uVar1 = 1;
  }
  return uVar1;
}



//==== FUN_00021d08 @ 00021d08 size=260

undefined4 FUN_00021d08(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = node_state_lifecycle_control_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_000273b0,in_stack_00000000);
  if (iVar3 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateLifecycleControl.c",0x747,
               "_node_state_lifecycle_control_skeleton_handle_get_property","info != NULL");
  }
  iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
  if (iVar4 == 0) {
    uVar1 = g_dbus_error_quark();
    g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
    uVar1 = 0;
  }
  else {
    g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
    uVar1 = g_type_check_instance_cast(puVar2,0x50);
    g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
    uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
    uVar1 = g_dbus_gvalue_to_gvariant(&local_30,uVar1);
    g_value_unset(&local_30);
  }
  return uVar1;
}



//==== FUN_00021e10 @ 00021e10 size=612

void FUN_00021e10(void)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  undefined4 in_r3;
  int iVar7;
  int iVar8;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined4 local_80;
  undefined4 local_7c;
  undefined4 local_78;
  undefined4 local_74;
  undefined4 local_70;
  undefined4 local_6c;
  undefined1 auStack_68 [68];
  
  uVar1 = node_state_lifecycle_control_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_80 = 0;
  local_7c = 0;
  local_78 = 0;
  local_74 = 0;
  local_70 = 0;
  local_6c = 0;
  iVar2 = g_dbus_method_invocation_get_method_info(in_stack_00000008);
  if (iVar2 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateLifecycleControl.c",0x70c,
               "_node_state_lifecycle_control_skeleton_handle_method_call","info != NULL");
  }
  iVar3 = g_variant_n_children(in_stack_00000004);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar3 = iVar3 + 2;
    iVar8 = 2;
  }
  else {
    iVar8 = 3;
    iVar3 = iVar3 + 3;
  }
  iVar4 = g_malloc0_n(iVar3,0x18);
  uVar5 = node_state_lifecycle_control_get_type();
  g_value_init(iVar4,uVar5);
  g_value_set_object(iVar4,uVar1);
  uVar1 = g_dbus_method_invocation_get_type();
  g_value_init(iVar4 + 0x18,uVar1);
  g_value_set_object(iVar4 + 0x18,in_stack_00000008);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar7 = 2;
  }
  else {
    uVar1 = g_unix_fd_list_get_type();
    iVar7 = 3;
    g_value_init(iVar4 + 0x30,uVar1);
    g_dbus_method_invocation_get_message(in_stack_00000008);
    uVar1 = g_dbus_message_get_unix_fd_list();
    g_value_set_object(iVar4 + 0x30,uVar1);
  }
  g_variant_iter_init(auStack_68,in_stack_00000004);
  iVar8 = (iVar7 - iVar8) * 4;
  iVar7 = iVar4 + iVar7 * 0x18;
  while (iVar6 = g_variant_iter_next_value(auStack_68), iVar6 != 0) {
    if (*(int *)(*(int *)(*(int *)(iVar2 + 8) + iVar8) + 0x10) == 0) {
      g_dbus_gvariant_to_gvalue(iVar6,iVar7);
    }
    else {
      g_value_init(iVar7,0x54);
      g_value_set_variant(iVar7,iVar6);
    }
    iVar7 = iVar7 + 0x18;
    g_variant_unref(iVar6);
    iVar8 = iVar8 + 4;
  }
  uVar1 = g_signal_lookup(*(undefined4 *)(iVar2 + 0x14),uVar5);
  g_value_init(&local_80,0x14);
  g_signal_emitv(iVar4,uVar1,0,&local_80);
  iVar2 = g_value_get_boolean(&local_80);
  if (iVar2 == 0) {
    uVar1 = g_dbus_error_quark();
    g_dbus_method_invocation_return_error
              (in_stack_00000008,uVar1,0x13,"Method %s is not implemented on interface %s",
               in_stack_00000000,in_r3);
  }
  g_value_unset(&local_80);
  if (iVar3 != 0) {
    iVar8 = 0;
    iVar2 = iVar4;
    do {
      iVar8 = iVar8 + 1;
      g_value_unset(iVar2);
      iVar2 = iVar2 + 0x18;
    } while (iVar8 != iVar3);
  }
  g_free(iVar4);
  return;
}



//==== FUN_00022078 @ 00022078 size=68

void FUN_00022078(undefined4 param_1)

{
  undefined4 uVar1;
  undefined1 auStack_48 [64];
  
  uVar1 = node_state_lifecycle_control_skeleton_get_type();
  g_type_check_instance_cast(param_1,uVar1);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_48,uVar1);
  g_variant_builder_end(auStack_48);
  return;
}



//==== FUN_000220bc @ 000220bc size=184

void FUN_000220bc(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = node_state_lifecycle_control_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),FUN_0002093c,0,*(int *)(iVar2 + 0x10),
                 param_4);
  g_list_free(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4));
  iVar3 = *(int *)(iVar2 + 0x10);
  if (*(int *)(iVar3 + 8) != 0) {
    g_source_destroy();
    iVar3 = *(int *)(iVar2 + 0x10);
  }
  if (*(int *)(iVar3 + 0xc) != 0) {
    g_main_context_unref();
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._16_4_)
              (*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_00030f04,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== node_state_lifecycle_control_skeleton_new @ 00022174 size=40

void node_state_lifecycle_control_skeleton_new(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = node_state_lifecycle_control_skeleton_get_type();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = node_state_lifecycle_control_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== FUN_000221c8 @ 000221c8 size=112

void FUN_000221c8(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-lifecycle-request",*param_1,2,8,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,3,uVar1,0x1c,0x1c);
  return;
}



//==== FUN_00022238 @ 00022238 size=128

void FUN_00022238(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_00030f14 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_000228e4;
  *(undefined **)(iVar1 + 0x10) = &DAT_0002219c;
  *(undefined **)(iVar1 + 0xc) = &DAT_000221a0;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(code **)(iVar1 + 0x48) = FUN_000223f0;
  *(code **)(iVar1 + 0x44) = FUN_000227b4;
  return;
}



//==== FUN_000222b8 @ 000222b8 size=28

void FUN_000222b8(int param_1)

{
  g_value_unset(param_1 + 8);
  g_free(param_1);
  return;
}



//==== FUN_000222d4 @ 000222d4 size=128

void FUN_000222d4(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_00030f18 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_00023268;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_000221a8;
  *(code **)(iVar1 + 0x4c) = FUN_00023224;
  *(undefined **)(iVar1 + 0x50) = &DAT_000221c0;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_000221b4;
  return;
}



//==== node_state_life_cycle_consumer_interface_info @ 00022354 size=12

undefined * node_state_life_cycle_consumer_interface_info(void)

{
  return &DAT_00027838;
}



//==== node_state_life_cycle_consumer_override_properties @ 00022360 size=8

int node_state_life_cycle_consumer_override_properties(undefined4 param_1,int param_2)

{
  return param_2 + -1;
}



//==== node_state_life_cycle_consumer_get_type @ 00022368 size=136

int node_state_life_cycle_consumer_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if ((DAT_00030f1c == 0) && (iVar1 = g_once_init_enter(&DAT_00030f1c), iVar1 != 0)) {
    uVar2 = g_intern_static_string("NodeStateLifeCycleConsumer");
    uVar2 = g_type_register_static_simple(8,uVar2,0xc,FUN_000221c8,0,0,0);
    g_type_interface_add_prerequisite(uVar2,0x50);
    g_once_init_leave(&DAT_00030f1c,uVar2);
  }
  return DAT_00030f1c;
}



//==== FUN_000223f0 @ 000223f0 size=300

void FUN_000223f0(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  undefined1 auStack_60 [64];
  
  iVar1 = g_dbus_interface_info_lookup_signal(&DAT_00027838,param_3);
  if (iVar1 != 0) {
    iVar7 = 0;
    iVar2 = g_variant_n_children(param_4);
    iVar2 = iVar2 + 1;
    iVar3 = g_malloc0_n(iVar2,0x18);
    uVar4 = node_state_life_cycle_consumer_get_type();
    g_value_init(iVar3,uVar4);
    g_value_set_object(iVar3,param_1);
    g_variant_iter_init(auStack_60,param_4);
    iVar6 = iVar3;
    while( true ) {
      iVar6 = iVar6 + 0x18;
      iVar5 = g_variant_iter_next_value(auStack_60);
      if (iVar5 == 0) break;
      if (*(int *)(*(int *)(*(int *)(iVar1 + 8) + iVar7) + 0x10) == 0) {
        g_dbus_gvariant_to_gvalue(iVar5,iVar6);
      }
      else {
        g_value_init(iVar6,0x54);
        g_value_set_variant(iVar6,iVar5);
      }
      iVar7 = iVar7 + 4;
      g_variant_unref(iVar5);
    }
    uVar4 = g_signal_lookup(*(undefined4 *)(iVar1 + 0x10),uVar4);
    g_signal_emitv(iVar3,uVar4,0,0);
    if (iVar2 != 0) {
      iVar1 = 0;
      iVar6 = iVar3;
      do {
        iVar1 = iVar1 + 1;
        g_value_unset(iVar6);
        iVar6 = iVar6 + 0x18;
      } while (iVar2 != iVar1);
    }
    g_free(iVar3);
  }
  return;
}



//==== node_state_life_cycle_consumer_call_lifecycle_request @ 0002251c size=124

void node_state_life_cycle_consumer_call_lifecycle_request
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0002449c,param_2,param_3);
  g_dbus_proxy_call(uVar1,"LifecycleRequest",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== node_state_life_cycle_consumer_call_lifecycle_request_finish @ 00022598 size=92

bool node_state_life_cycle_consumer_call_lifecycle_request_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_000243b8,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_life_cycle_consumer_call_lifecycle_request_sync @ 000225f4 size=160

bool node_state_life_cycle_consumer_call_lifecycle_request_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0002449c,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"LifecycleRequest",uVar2,0,0xffffffff,param_5,param_6);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_000243b8,param_4);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_life_cycle_consumer_complete_lifecycle_request @ 00022694 size=40

void node_state_life_cycle_consumer_complete_lifecycle_request
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_000243b8,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_life_cycle_consumer_proxy_get_type @ 000226bc size=188

int node_state_life_cycle_consumer_proxy_get_type(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  iVar1 = DAT_00030f20;
  DataMemoryBarrier(0xf);
  if ((DAT_00030f20 == 0) && (iVar2 = g_once_init_enter(&DAT_00030f20), iVar2 != 0)) {
    uVar3 = g_dbus_proxy_get_type();
    uVar4 = g_intern_static_string("NodeStateLifeCycleConsumerProxy");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0xcc,FUN_00022238,0x14,FUN_00022778,0);
    local_18 = iVar1;
    local_14 = iVar1;
    local_1c = &DAT_000221a4;
    uVar4 = node_state_life_cycle_consumer_get_type();
    g_type_add_interface_static(uVar3,uVar4,&local_1c);
    g_once_init_leave(&DAT_00030f20,uVar3);
  }
  return DAT_00030f20;
}



//==== FUN_00022778 @ 00022778 size=60

void FUN_00022778(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = node_state_life_cycle_consumer_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  g_dbus_proxy_set_interface_info(uVar1,&DAT_00027838);
  return;
}



//==== FUN_000227b4 @ 000227b4 size=304

void FUN_000227b4(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = node_state_life_cycle_consumer_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_1c);
  while (iVar3 = g_variant_iter_next(local_1c,"{&sv}",&local_20,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_00027838,local_20);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_20);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_1c);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_00027838);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(*param_3);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
    iVar3 = param_3[1];
    param_3 = param_3 + 1;
  }
  return;
}



//==== FUN_000228e4 @ 000228e4 size=68

void FUN_000228e4(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_life_cycle_consumer_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_00030f14,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== node_state_life_cycle_consumer_proxy_new @ 00022928 size=160

void node_state_life_cycle_consumer_proxy_new
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = node_state_life_cycle_consumer_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name",
             "org.genivi.NodeStateManager.LifeCycleConsumer",0);
  return;
}



//==== node_state_life_cycle_consumer_proxy_new_finish @ 000229c8 size=96

undefined4 node_state_life_cycle_consumer_proxy_new_finish(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  uVar1 = node_state_life_cycle_consumer_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== node_state_life_cycle_consumer_proxy_new_sync @ 00022a28 size=180

void node_state_life_cycle_consumer_proxy_new_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_life_cycle_consumer_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.NodeStateManager.LifeCycleConsumer",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = node_state_life_cycle_consumer_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== node_state_life_cycle_consumer_proxy_new_for_bus @ 00022adc size=160

void node_state_life_cycle_consumer_proxy_new_for_bus
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = node_state_life_cycle_consumer_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name",
             "org.genivi.NodeStateManager.LifeCycleConsumer",0);
  return;
}



//==== node_state_life_cycle_consumer_proxy_new_for_bus_finish @ 00022b7c size=96

undefined4
node_state_life_cycle_consumer_proxy_new_for_bus_finish(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  uVar1 = node_state_life_cycle_consumer_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== node_state_life_cycle_consumer_proxy_new_for_bus_sync @ 00022bdc size=180

void node_state_life_cycle_consumer_proxy_new_for_bus_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_life_cycle_consumer_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.NodeStateManager.LifeCycleConsumer",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = node_state_life_cycle_consumer_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== node_state_life_cycle_consumer_skeleton_get_type @ 00022c90 size=188

int node_state_life_cycle_consumer_skeleton_get_type(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  iVar1 = DAT_00030f24;
  DataMemoryBarrier(0xf);
  if ((DAT_00030f24 == 0) && (iVar2 = g_once_init_enter(&DAT_00030f24), iVar2 != 0)) {
    uVar3 = g_dbus_interface_skeleton_get_type();
    uVar4 = g_intern_static_string("NodeStateLifeCycleConsumerSkeleton");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0x98,FUN_000222d4,0x14,FUN_00022d4c,0);
    local_18 = iVar1;
    local_14 = iVar1;
    local_1c = &DAT_000221c4;
    uVar4 = node_state_life_cycle_consumer_get_type();
    g_type_add_interface_static(uVar3,uVar4,&local_1c);
    g_once_init_leave(&DAT_00030f24,uVar3);
  }
  return DAT_00030f24;
}



//==== FUN_00022d4c @ 00022d4c size=88

void FUN_00022d4c(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = node_state_life_cycle_consumer_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*(code *)g_thread_functions_for_glib_use._0_4_)();
  iVar3 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar2 + 0x10) = uVar1;
  uVar1 = g_main_context_get_thread_default();
  iVar2 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar3 + 0xc) = uVar1;
  if (*(int *)(iVar2 + 0xc) == 0) {
    return;
  }
  g_main_context_ref();
  return;
}



//==== FUN_00022da4 @ 00022da4 size=268

undefined4 FUN_00022da4(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = node_state_life_cycle_consumer_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_00027838,in_stack_00000000);
  if (iVar3 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateLifecycleConsumer.c",0x395,
               "_node_state_life_cycle_consumer_skeleton_handle_set_property","info != NULL");
  }
  iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
  if (iVar4 == 0) {
    uVar1 = g_dbus_error_quark();
    g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
    uVar1 = 0;
  }
  else {
    if (*(int *)(iVar3 + 0x18) == 0) {
      g_dbus_gvariant_to_gvalue(in_stack_00000004,&local_30);
    }
    else {
      g_value_set_variant(&local_30,in_stack_00000004);
    }
    uVar1 = g_type_check_instance_cast(puVar2,0x50);
    g_object_set_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
    g_value_unset(&local_30);
    uVar1 = 1;
  }
  return uVar1;
}



//==== FUN_00022eb4 @ 00022eb4 size=260

undefined4 FUN_00022eb4(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = node_state_life_cycle_consumer_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_00027838,in_stack_00000000);
  if (iVar3 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateLifecycleConsumer.c",0x373,
               "_node_state_life_cycle_consumer_skeleton_handle_get_property","info != NULL");
  }
  iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
  if (iVar4 == 0) {
    uVar1 = g_dbus_error_quark();
    g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
    uVar1 = 0;
  }
  else {
    g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
    uVar1 = g_type_check_instance_cast(puVar2,0x50);
    g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
    uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
    uVar1 = g_dbus_gvalue_to_gvariant(&local_30,uVar1);
    g_value_unset(&local_30);
  }
  return uVar1;
}



//==== FUN_00022fbc @ 00022fbc size=612

void FUN_00022fbc(void)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  undefined4 in_r3;
  int iVar7;
  int iVar8;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined4 local_80;
  undefined4 local_7c;
  undefined4 local_78;
  undefined4 local_74;
  undefined4 local_70;
  undefined4 local_6c;
  undefined1 auStack_68 [68];
  
  uVar1 = node_state_life_cycle_consumer_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_80 = 0;
  local_7c = 0;
  local_78 = 0;
  local_74 = 0;
  local_70 = 0;
  local_6c = 0;
  iVar2 = g_dbus_method_invocation_get_method_info(in_stack_00000008);
  if (iVar2 == 0) {
                    /* WARNING: Subroutine does not return */
    g_assertion_message_expr
              (0,"../gen/NodeStateLifecycleConsumer.c",0x338,
               "_node_state_life_cycle_consumer_skeleton_handle_method_call","info != NULL");
  }
  iVar3 = g_variant_n_children(in_stack_00000004);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar3 = iVar3 + 2;
    iVar8 = 2;
  }
  else {
    iVar8 = 3;
    iVar3 = iVar3 + 3;
  }
  iVar4 = g_malloc0_n(iVar3,0x18);
  uVar5 = node_state_life_cycle_consumer_get_type();
  g_value_init(iVar4,uVar5);
  g_value_set_object(iVar4,uVar1);
  uVar1 = g_dbus_method_invocation_get_type();
  g_value_init(iVar4 + 0x18,uVar1);
  g_value_set_object(iVar4 + 0x18,in_stack_00000008);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar7 = 2;
  }
  else {
    uVar1 = g_unix_fd_list_get_type();
    iVar7 = 3;
    g_value_init(iVar4 + 0x30,uVar1);
    g_dbus_method_invocation_get_message(in_stack_00000008);
    uVar1 = g_dbus_message_get_unix_fd_list();
    g_value_set_object(iVar4 + 0x30,uVar1);
  }
  g_variant_iter_init(auStack_68,in_stack_00000004);
  iVar8 = (iVar7 - iVar8) * 4;
  iVar7 = iVar4 + iVar7 * 0x18;
  while (iVar6 = g_variant_iter_next_value(auStack_68), iVar6 != 0) {
    if (*(int *)(*(int *)(*(int *)(iVar2 + 8) + iVar8) + 0x10) == 0) {
      g_dbus_gvariant_to_gvalue(iVar6,iVar7);
    }
    else {
      g_value_init(iVar7,0x54);
      g_value_set_variant(iVar7,iVar6);
    }
    iVar7 = iVar7 + 0x18;
    g_variant_unref(iVar6);
    iVar8 = iVar8 + 4;
  }
  uVar1 = g_signal_lookup(*(undefined4 *)(iVar2 + 0x14),uVar5);
  g_value_init(&local_80,0x14);
  g_signal_emitv(iVar4,uVar1,0,&local_80);
  iVar2 = g_value_get_boolean(&local_80);
  if (iVar2 == 0) {
    uVar1 = g_dbus_error_quark();
    g_dbus_method_invocation_return_error
              (in_stack_00000008,uVar1,0x13,"Method %s is not implemented on interface %s",
               in_stack_00000000,in_r3);
  }
  g_value_unset(&local_80);
  if (iVar3 != 0) {
    iVar8 = 0;
    iVar2 = iVar4;
    do {
      iVar8 = iVar8 + 1;
      g_value_unset(iVar2);
      iVar2 = iVar2 + 0x18;
    } while (iVar8 != iVar3);
  }
  g_free(iVar4);
  return;
}



//==== FUN_00023224 @ 00023224 size=68

void FUN_00023224(undefined4 param_1)

{
  undefined4 uVar1;
  undefined1 auStack_48 [64];
  
  uVar1 = node_state_life_cycle_consumer_skeleton_get_type();
  g_type_check_instance_cast(param_1,uVar1);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_48,uVar1);
  g_variant_builder_end(auStack_48);
  return;
}



//==== FUN_00023268 @ 00023268 size=184

void FUN_00023268(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = node_state_life_cycle_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),FUN_000222b8,0,*(int *)(iVar2 + 0x10),
                 param_4);
  g_list_free(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4));
  iVar3 = *(int *)(iVar2 + 0x10);
  if (*(int *)(iVar3 + 8) != 0) {
    g_source_destroy();
    iVar3 = *(int *)(iVar2 + 0x10);
  }
  if (*(int *)(iVar3 + 0xc) != 0) {
    g_main_context_unref();
  }
  if (g_threads_got_initialized != 0) {
    (*(code *)g_thread_functions_for_glib_use._16_4_)
              (*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_00030f18,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== node_state_life_cycle_consumer_skeleton_new @ 00023320 size=40

void node_state_life_cycle_consumer_skeleton_new(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = node_state_life_cycle_consumer_skeleton_get_type();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = node_state_life_cycle_consumer_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== FUN_00023348 @ 00023348 size=508

ulonglong FUN_00023348(uint param_1,uint param_2)

{
  uint uVar1;
  int iVar2;
  bool bVar3;
  bool bVar4;
  bool bVar5;
  bool bVar6;
  bool bVar7;
  bool bVar8;
  bool bVar9;
  bool bVar10;
  bool bVar11;
  bool bVar12;
  bool bVar13;
  bool bVar14;
  bool bVar15;
  bool bVar16;
  bool bVar17;
  bool bVar18;
  bool bVar19;
  bool bVar20;
  bool bVar21;
  bool bVar22;
  bool bVar23;
  bool bVar24;
  bool bVar25;
  bool bVar26;
  bool bVar27;
  bool bVar28;
  bool bVar29;
  bool bVar30;
  bool bVar31;
  bool bVar32;
  bool bVar33;
  ulonglong uVar34;
  
  if (param_2 - 1 == 0) {
    return CONCAT44(param_2,param_1);
  }
  if (param_2 == 0) {
    uVar1 = raise(8);
    return (ulonglong)uVar1;
  }
  if (param_1 <= param_2) {
    return CONCAT44(param_2,(uint)(param_1 == param_2));
  }
  if ((param_2 & param_2 - 1) == 0) {
    return CONCAT44(param_2,param_1 >> (0x1fU - LZCOUNT(param_2) & 0xff));
  }
  iVar2 = 0x1f - (LZCOUNT(param_2) - LZCOUNT(param_1));
  if (iVar2 != 0) {
                    /* WARNING: Could not recover jumptable at 0x0002337c. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    uVar34 = (*(code *)(iVar2 * 0xc + 0x23384))();
    return uVar34;
  }
  bVar3 = param_2 << 0x1f <= param_1;
  if (bVar3) {
    param_1 = param_1 + param_2 * -0x80000000;
  }
  bVar4 = param_2 << 0x1e <= param_1;
  if (bVar4) {
    param_1 = param_1 + param_2 * -0x40000000;
  }
  bVar5 = param_2 << 0x1d <= param_1;
  if (bVar5) {
    param_1 = param_1 + param_2 * -0x20000000;
  }
  bVar6 = param_2 << 0x1c <= param_1;
  if (bVar6) {
    param_1 = param_1 + param_2 * -0x10000000;
  }
  bVar7 = param_2 << 0x1b <= param_1;
  if (bVar7) {
    param_1 = param_1 + param_2 * -0x8000000;
  }
  bVar8 = param_2 << 0x1a <= param_1;
  if (bVar8) {
    param_1 = param_1 + param_2 * -0x4000000;
  }
  bVar9 = param_2 << 0x19 <= param_1;
  if (bVar9) {
    param_1 = param_1 + param_2 * -0x2000000;
  }
  bVar10 = param_2 << 0x18 <= param_1;
  if (bVar10) {
    param_1 = param_1 + param_2 * -0x1000000;
  }
  bVar11 = param_2 << 0x17 <= param_1;
  if (bVar11) {
    param_1 = param_1 + param_2 * -0x800000;
  }
  bVar12 = param_2 << 0x16 <= param_1;
  if (bVar12) {
    param_1 = param_1 + param_2 * -0x400000;
  }
  bVar13 = param_2 << 0x15 <= param_1;
  if (bVar13) {
    param_1 = param_1 + param_2 * -0x200000;
  }
  bVar14 = param_2 << 0x14 <= param_1;
  if (bVar14) {
    param_1 = param_1 + param_2 * -0x100000;
  }
  bVar15 = param_2 << 0x13 <= param_1;
  if (bVar15) {
    param_1 = param_1 + param_2 * -0x80000;
  }
  bVar16 = param_2 << 0x12 <= param_1;
  if (bVar16) {
    param_1 = param_1 + param_2 * -0x40000;
  }
  bVar17 = param_2 << 0x11 <= param_1;
  if (bVar17) {
    param_1 = param_1 + param_2 * -0x20000;
  }
  bVar18 = param_2 << 0x10 <= param_1;
  if (bVar18) {
    param_1 = param_1 + param_2 * -0x10000;
  }
  bVar19 = param_2 << 0xf <= param_1;
  if (bVar19) {
    param_1 = param_1 + param_2 * -0x8000;
  }
  bVar20 = param_2 << 0xe <= param_1;
  if (bVar20) {
    param_1 = param_1 + param_2 * -0x4000;
  }
  bVar21 = param_2 << 0xd <= param_1;
  if (bVar21) {
    param_1 = param_1 + param_2 * -0x2000;
  }
  bVar22 = param_2 << 0xc <= param_1;
  if (bVar22) {
    param_1 = param_1 + param_2 * -0x1000;
  }
  bVar23 = param_2 << 0xb <= param_1;
  if (bVar23) {
    param_1 = param_1 + param_2 * -0x800;
  }
  bVar24 = param_2 << 10 <= param_1;
  if (bVar24) {
    param_1 = param_1 + param_2 * -0x400;
  }
  bVar25 = param_2 << 9 <= param_1;
  if (bVar25) {
    param_1 = param_1 + param_2 * -0x200;
  }
  bVar26 = param_2 << 8 <= param_1;
  if (bVar26) {
    param_1 = param_1 + param_2 * -0x100;
  }
  bVar27 = param_2 << 7 <= param_1;
  if (bVar27) {
    param_1 = param_1 + param_2 * -0x80;
  }
  bVar28 = param_2 << 6 <= param_1;
  if (bVar28) {
    param_1 = param_1 + param_2 * -0x40;
  }
  bVar29 = param_2 << 5 <= param_1;
  if (bVar29) {
    param_1 = param_1 + param_2 * -0x20;
  }
  bVar30 = param_2 << 4 <= param_1;
  if (bVar30) {
    param_1 = param_1 + param_2 * -0x10;
  }
  bVar31 = param_2 << 3 <= param_1;
  if (bVar31) {
    param_1 = param_1 + param_2 * -8;
  }
  bVar32 = param_2 << 2 <= param_1;
  if (bVar32) {
    param_1 = param_1 + param_2 * -4;
  }
  bVar33 = param_2 << 1 <= param_1;
  if (bVar33) {
    param_1 = param_1 + param_2 * -2;
  }
  return CONCAT44(param_2,(((((((((((((((((((((((((((((((uint)bVar3 * 2 + (uint)bVar4) * 2 +
                                                      (uint)bVar5) * 2 + (uint)bVar6) * 2 +
                                                    (uint)bVar7) * 2 + (uint)bVar8) * 2 +
                                                  (uint)bVar9) * 2 + (uint)bVar10) * 2 +
                                                (uint)bVar11) * 2 + (uint)bVar12) * 2 + (uint)bVar13
                                              ) * 2 + (uint)bVar14) * 2 + (uint)bVar15) * 2 +
                                           (uint)bVar16) * 2 + (uint)bVar17) * 2 + (uint)bVar18) * 2
                                        + (uint)bVar19) * 2 + (uint)bVar20) * 2 + (uint)bVar21) * 2
                                     + (uint)bVar22) * 2 + (uint)bVar23) * 2 + (uint)bVar24) * 2 +
                                  (uint)bVar25) * 2 + (uint)bVar26) * 2 + (uint)bVar27) * 2 +
                               (uint)bVar28) * 2 + (uint)bVar29) * 2 + (uint)bVar30) * 2 +
                            (uint)bVar31) * 2 + (uint)bVar32) * 2 + (uint)bVar33) * 2 +
                          (uint)(param_2 <= param_1));
}



//==== __libc_csu_init @ 00023564 size=92

/* WARNING: Removing unreachable block (ram,0x00023590) */

void __libc_csu_init(EVP_PKEY_CTX *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 *puVar2;
  
  _init(param_1);
  puVar2 = (undefined4 *)0x30830;
  iVar1 = 0;
  do {
    iVar1 = iVar1 + 1;
    puVar2 = puVar2 + 1;
    (*(code *)*puVar2)(param_1,param_2,param_3,(code *)*puVar2,param_4);
  } while (iVar1 != 1);
  return;
}



//==== __libc_csu_fini @ 000235c8 size=4

void __libc_csu_fini(void)

{
  return;
}



//==== _fini @ 000235cc size=8

void _fini(void)

{
  return;
}



