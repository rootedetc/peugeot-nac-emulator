// decompiled from: ProdSwlUtils arch=ARM/little/32/v8
//==== _init @ 00009dd8 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_0000a8d4();
  return iVar1;
}



//==== FUN_0000a2e4 @ 0000a2e4 size=1448

int FUN_0000a2e4(void)

{
  int iVar1;
  int iVar2;
  int iVar3;
  _union_1051 local_8b4 [35];
  undefined1 auStack_828 [2072];
  
  dlt_check_library_version(&DAT_0000cbc8,&DAT_0000cbcc);
  dlt_register_app(&DAT_0000cbd0,"SWL Prod Utils App");
  dlt_register_context(&DAT_00015358,&DAT_0000ca0c,"SWL Utility Application");
  if (((DAT_00015360 != (char *)0x0) && ('\x03' < *DAT_00015360)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
    dlt_user_log_write_string(auStack_828,"swlProdUtils_Init");
    dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
    dlt_user_log_write_string(auStack_828,&DAT_0000cbec);
    dlt_user_log_write_string(auStack_828,"build date&time: ");
    dlt_user_log_write_string(auStack_828,"Aug 21 2023");
    dlt_user_log_write_string(auStack_828,"11:21:36");
    dlt_user_log_write_finish(auStack_828);
  }
  memset(local_8b4,0,0x8c);
  local_8b4[0].sa_handler = (__sighandler_t)&LAB_0000bf00;
  iVar1 = sigaction(2,(sigaction *)local_8b4,(sigaction *)0x0);
  if (((iVar1 != 0) && (DAT_00015360 != (char *)0x0)) &&
     (('\x02' < *DAT_00015360 &&
      (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_828,3), 0 < iVar1)))) {
    dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
    dlt_user_log_write_string(auStack_828,"swlProdUtils_Init");
    dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
    dlt_user_log_write_string(auStack_828," Failed to register for SIGINT signal");
    dlt_user_log_write_finish(auStack_828);
  }
  iVar1 = sigaction(0xf,(sigaction *)local_8b4,(sigaction *)0x0);
  if (((iVar1 != 0) && (DAT_00015360 != (char *)0x0)) &&
     (('\x02' < *DAT_00015360 &&
      (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_828,3), 0 < iVar1)))) {
    dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
    dlt_user_log_write_string(auStack_828,"swlProdUtils_Init");
    dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
    dlt_user_log_write_string(auStack_828," Failed to register for SIGTERM signal");
    dlt_user_log_write_finish(auStack_828);
  }
  iVar1 = sigaction(6,(sigaction *)local_8b4,(sigaction *)0x0);
  if ((((iVar1 != 0) && (DAT_00015360 != (char *)0x0)) && ('\x02' < *DAT_00015360)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_828,3), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
    dlt_user_log_write_string(auStack_828,"swlProdUtils_Init");
    dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
    dlt_user_log_write_string(auStack_828," Failed to register for SIGABRT signal");
    dlt_user_log_write_finish(auStack_828);
  }
  g_type_init();
  iVar1 = g_bus_own_name(1,"com.contiautomotive.ssw.ovip.swl",0,FUN_0000bf20,&DAT_0000c594,
                         FUN_0000bdc8,0,0);
  if (iVar1 == 0) {
    if ((DAT_00015360 != (char *)0x0) && ('\x01' < *DAT_00015360)) {
      iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_828,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
        dlt_user_log_write_string(auStack_828,&DAT_0000ca3c);
        dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
        dlt_user_log_write_string(auStack_828,"Could not establish connection. Exit!");
        dlt_user_log_write_finish(auStack_828);
      }
      iVar1 = 1;
      goto LAB_0000a514;
    }
  }
  else {
    if (((DAT_00015360 != (char *)0x0) && ('\x04' < *DAT_00015360)) &&
       (iVar3 = dlt_user_log_write_start(&DAT_00015358,auStack_828,5), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_828,&DAT_0000ca3c);
      dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_828,"DBUS Id =");
      dlt_user_log_write_uint(auStack_828,iVar1);
      dlt_user_log_write_finish(auStack_828);
    }
    DAT_0001534c = g_main_loop_new(0,0);
    if (DAT_0001534c != 0) {
      g_main_loop_run();
      g_main_loop_unref(DAT_0001534c);
      iVar1 = 0;
      DAT_0001534c = 0;
      goto LAB_0000a514;
    }
    if (((DAT_00015360 != (char *)0x0) && ('\x01' < *DAT_00015360)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_828,&DAT_0000ca3c);
      dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_828,"Could not create main loop. Exit!");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  iVar1 = 1;
LAB_0000a514:
  iVar3 = DAT_00015350;
  if ((((DAT_00015350 != 0) && (iVar1 = iVar3, DAT_00015360 != (char *)0x0)) &&
      ('\x03' < *DAT_00015360)) &&
     (iVar2 = dlt_user_log_write_start(&DAT_00015358,auStack_828,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
    dlt_user_log_write_string(auStack_828,&DAT_0000ca3c);
    dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
    dlt_user_log_write_string(auStack_828," Shutting down due to signal received:");
    dlt_user_log_write_int(auStack_828,iVar3);
    dlt_user_log_write_finish(auStack_828);
  }
  dlt_unregister_context(&DAT_00015358);
  dlt_unregister_app();
  return iVar1;
}



//==== entry @ 0000a898 size=48

void processEntry entry(undefined4 param_1,undefined4 param_2,undefined1 param_3)

{
  __libc_start_main(FUN_0000a2e4,param_2,&param_3,FUN_0000c5bc,&DAT_0000c620,param_1);
                    /* WARNING: Subroutine does not return */
  abort();
}



//==== FUN_0000a8d4 @ 0000a8d4 size=40

/* WARNING: Removing unreachable block (ram,0x0000a8e8) */

void FUN_0000a8d4(void)

{
  __gmon_start__();
  return;
}



//==== FUN_0000a8f8 @ 0000a8f8 size=52

/* WARNING: Removing unreachable block (ram,0x0000a924) */
/* WARNING: Removing unreachable block (ram,0x0000a914) */

void FUN_0000a8f8(void)

{
  return;
}



//==== _FINI_0 @ 0000a970 size=40

void _FINI_0(void)

{
  if (DAT_00015334 == '\0') {
    FUN_0000a8f8();
    DAT_00015334 = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 0000a998 size=116

/* WARNING: Removing unreachable block (ram,0x0000a958) */
/* WARNING: Removing unreachable block (ram,0x0000a964) */
/* WARNING: Removing unreachable block (ram,0x0000a9c0) */
/* WARNING: Removing unreachable block (ram,0x0000a968) */

void _INIT_0(void)

{
  return;
}



//==== FUN_0000aa04 @ 0000aa04 size=208

void FUN_0000aa04(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-begin-data-update",*param_1,2,8,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,1,uVar1);
  g_signal_new("handle-end-data-update",*param_1,2,0xc,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,1,uVar1);
  g_signal_new("request-complete",*param_1,2,0x10,0,0,g_cclosure_marshal_generic,4,1,0x18);
  return;
}



//==== FUN_0000aad4 @ 0000aad4 size=128

void FUN_0000aad4(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_00015338 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_0000b2c8;
  *(undefined **)(iVar1 + 0x10) = &DAT_0000a9cc;
  *(undefined **)(iVar1 + 0xc) = &DAT_0000a9d0;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(code **)(iVar1 + 0x48) = FUN_0000ac8c;
  *(code **)(iVar1 + 0x44) = FUN_0000b198;
  return;
}



//==== FUN_0000ab54 @ 0000ab54 size=28

void FUN_0000ab54(int param_1)

{
  g_value_unset(param_1 + 8);
  g_free(param_1);
  return;
}



//==== FUN_0000ab70 @ 0000ab70 size=128

void FUN_0000ab70(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_0001533c = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_0000bce8;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_0000a9d8;
  *(code **)(iVar1 + 0x4c) = FUN_0000bca4;
  *(undefined **)(iVar1 + 0x50) = &DAT_0000a9f0;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_0000a9e4;
  return;
}



//==== FUN_0000ac04 @ 0000ac04 size=136

int FUN_0000ac04(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if ((DAT_00015340 == 0) && (iVar1 = g_once_init_enter(&DAT_00015340), iVar1 != 0)) {
    uVar2 = g_intern_static_string("SwlDataUpdate");
    uVar2 = g_type_register_static_simple(8,uVar2,0x14,FUN_0000aa04,0,0,0);
    g_type_interface_add_prerequisite(uVar2,0x50);
    g_once_init_leave(&DAT_00015340,uVar2);
  }
  return DAT_00015340;
}



//==== FUN_0000ac8c @ 0000ac8c size=300

void FUN_0000ac8c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  undefined1 auStack_60 [64];
  
  iVar1 = g_dbus_interface_info_lookup_signal(&DAT_0000c630,param_3);
  if (iVar1 != 0) {
    iVar7 = 0;
    iVar2 = g_variant_n_children(param_4);
    iVar2 = iVar2 + 1;
    iVar3 = g_malloc0_n(iVar2,0x18);
    uVar4 = FUN_0000ac04();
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



//==== FUN_0000adb8 @ 0000adb8 size=28

void FUN_0000adb8(undefined4 param_1,undefined4 param_2)

{
  g_signal_emit_by_name(param_1,"request-complete",param_2);
  return;
}



//==== FUN_0000adc8 @ 0000adc8 size=108

void FUN_0000adc8(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0000c7dc);
  g_dbus_proxy_call(uVar1,"BeginDataUpdate",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== FUN_0000ae34 @ 0000ae34 size=84

bool FUN_0000ae34(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_2,param_3);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_0000c7dc);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== FUN_0000ae88 @ 0000ae88 size=136

bool FUN_0000ae88(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0000c7dc);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"BeginDataUpdate",uVar2,0,0xffffffff,param_2,param_3);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_0000c7dc);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== FUN_0000af10 @ 0000af10 size=108

void FUN_0000af10(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0000c7dc);
  g_dbus_proxy_call(uVar1,"EndDataUpdate",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== FUN_0000af7c @ 0000af7c size=84

bool FUN_0000af7c(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_2,param_3);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_0000c7dc);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== FUN_0000afd0 @ 0000afd0 size=136

bool FUN_0000afd0(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0000c7dc);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"EndDataUpdate",uVar2,0,0xffffffff,param_2,param_3);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_0000c7dc);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== FUN_0000b058 @ 0000b058 size=48

void FUN_0000b058(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_0000c7dc);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== FUN_0000b07c @ 0000b07c size=36

void FUN_0000b07c(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_0000c7dc);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== FUN_0000b0a0 @ 0000b0a0 size=188

int FUN_0000b0a0(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  iVar1 = DAT_00015344;
  DataMemoryBarrier(0xf);
  if ((DAT_00015344 == 0) && (iVar2 = g_once_init_enter(&DAT_00015344), iVar2 != 0)) {
    uVar3 = g_dbus_proxy_get_type();
    uVar4 = g_intern_static_string("SwlDataUpdateProxy");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0xcc,FUN_0000aad4,0x14,FUN_0000b15c,0);
    local_18 = iVar1;
    local_14 = iVar1;
    local_1c = &DAT_0000a9d4;
    uVar4 = FUN_0000ac04();
    g_type_add_interface_static(uVar3,uVar4,&local_1c);
    g_once_init_leave(&DAT_00015344,uVar3);
  }
  return DAT_00015344;
}



//==== FUN_0000b15c @ 0000b15c size=72

void FUN_0000b15c(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = FUN_0000b0a0();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  g_dbus_proxy_set_interface_info(uVar1,&DAT_0000c630);
  return;
}



//==== FUN_0000b198 @ 0000b198 size=304

void FUN_0000b198(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = FUN_0000b0a0();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_1c);
  while (iVar3 = g_variant_iter_next(local_1c,"{&sv}",&local_20,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_0000c630,local_20);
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
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_0000c630);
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



//==== FUN_0000b2c8 @ 0000b2c8 size=68

void FUN_0000b2c8(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = FUN_0000b0a0();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_00015338,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== FUN_0000b30c @ 0000b30c size=160

void FUN_0000b30c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = FUN_0000b0a0();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name",
             "com.contiautomotive.ssw.ovip.swl.DataUpdate",0);
  return;
}



//==== FUN_0000b3ac @ 0000b3ac size=96

undefined4 FUN_0000b3ac(undefined4 param_1,undefined4 param_2)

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
  uVar1 = FUN_0000ac04();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== FUN_0000b40c @ 0000b40c size=180

void FUN_0000b40c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = FUN_0000b0a0();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "com.contiautomotive.ssw.ovip.swl.DataUpdate",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = FUN_0000ac04();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== FUN_0000b4c0 @ 0000b4c0 size=160

void FUN_0000b4c0(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = FUN_0000b0a0();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name",
             "com.contiautomotive.ssw.ovip.swl.DataUpdate",0);
  return;
}



//==== FUN_0000b560 @ 0000b560 size=96

undefined4 FUN_0000b560(undefined4 param_1,undefined4 param_2)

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
  uVar1 = FUN_0000ac04();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== FUN_0000b5c0 @ 0000b5c0 size=180

void FUN_0000b5c0(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = FUN_0000b0a0();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "com.contiautomotive.ssw.ovip.swl.DataUpdate",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = FUN_0000ac04();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== FUN_0000b674 @ 0000b674 size=188

int FUN_0000b674(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined1 *local_1c;
  int local_18;
  int local_14;
  
  iVar1 = DAT_00015348;
  DataMemoryBarrier(0xf);
  if ((DAT_00015348 == 0) && (iVar2 = g_once_init_enter(&DAT_00015348), iVar2 != 0)) {
    uVar3 = g_dbus_interface_skeleton_get_type();
    uVar4 = g_intern_static_string("SwlDataUpdateSkeleton");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0x98,FUN_0000ab70,0x14,FUN_0000b7cc,0);
    local_18 = iVar1;
    local_14 = iVar1;
    local_1c = &LAB_0000a9f4;
    uVar4 = FUN_0000ac04();
    g_type_add_interface_static(uVar3,uVar4,&local_1c);
    g_once_init_leave(&DAT_00015348,uVar3);
  }
  return DAT_00015348;
}



//==== FUN_0000b730 @ 0000b730 size=156

void FUN_0000b730(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = FUN_0000b674();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_interface_skeleton_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_interface_skeleton_get_connection();
  if (iVar3 != 0) {
    g_type_check_instance_cast(uVar1,uVar2);
    uVar1 = g_dbus_interface_skeleton_get_object_path();
    uVar2 = g_variant_new(&DAT_0000c8b8,param_2);
    g_dbus_connection_emit_signal
              (iVar3,0,uVar1,"com.contiautomotive.ssw.ovip.swl.DataUpdate","RequestComplete",uVar2,0
              );
  }
  return;
}



//==== FUN_0000b7cc @ 0000b7cc size=100

void FUN_0000b7cc(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = FUN_0000b674();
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



//==== FUN_0000b824 @ 0000b824 size=268

undefined4 FUN_0000b824(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 unaff_r7;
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
  
  uVar1 = FUN_0000b674();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_0000c630,in_stack_00000000);
  if (iVar3 == 0) {
    g_assertion_message_expr
              (0,"../src/generated/swlDataUpdateGen.c",0x429,
               "_swl_data_update_skeleton_handle_set_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    unaff_r7 = 0;
    if (iVar4 != 0) {
      if (*(int *)(iVar3 + 0x18) == 0) {
        g_dbus_gvariant_to_gvalue(in_stack_00000004,&local_30);
      }
      else {
        g_value_set_variant(&local_30,in_stack_00000004);
      }
      uVar1 = g_type_check_instance_cast(puVar2,0x50);
      g_object_set_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
      g_value_unset(&local_30);
      return 1;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return unaff_r7;
}



//==== FUN_0000b934 @ 0000b934 size=260

undefined4 FUN_0000b934(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 unaff_r7;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = FUN_0000b674();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_0000c630,in_stack_00000000);
  if (iVar3 == 0) {
    g_assertion_message_expr
              (0,"../src/generated/swlDataUpdateGen.c",0x407,
               "_swl_data_update_skeleton_handle_get_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    unaff_r7 = 0;
    if (iVar4 != 0) {
      g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
      uVar1 = g_type_check_instance_cast(puVar2,0x50);
      g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
      uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
      uVar1 = g_dbus_gvalue_to_gvariant(&local_30,uVar1);
      g_value_unset(&local_30);
      return uVar1;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return unaff_r7;
}



//==== FUN_0000bca4 @ 0000bca4 size=68

void FUN_0000bca4(undefined4 param_1)

{
  undefined4 uVar1;
  undefined1 auStack_48 [64];
  
  uVar1 = FUN_0000b674();
  g_type_check_instance_cast(param_1,uVar1);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_48,uVar1);
  g_variant_builder_end(auStack_48);
  return;
}



//==== FUN_0000bce8 @ 0000bce8 size=184

void FUN_0000bce8(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = FUN_0000b674();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),FUN_0000ab54,0,*(int *)(iVar2 + 0x10),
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
  iVar2 = g_type_check_class_cast(DAT_0001533c,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== FUN_0000bda0 @ 0000bda0 size=40

void FUN_0000bda0(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = FUN_0000b674();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = FUN_0000ac04();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== FUN_0000bdc8 @ 0000bdc8 size=312

void FUN_0000bdc8(int param_1)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (param_1 == 0) {
    if (((DAT_00015360 != (char *)0x0) && ('\x01' < *DAT_00015360)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_820,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_820,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_820,"swlProdUtils_OnNameLostCB");
      dlt_user_log_write_string(auStack_820,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_820,"Failed to establish DBUS connection");
      dlt_user_log_write_finish(auStack_820);
    }
  }
  else {
    if (((DAT_00015360 != (char *)0x0) && ('\x01' < *DAT_00015360)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_820,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_820,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_820,"swlProdUtils_OnNameLostCB");
      dlt_user_log_write_string(auStack_820,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_820,"Failed to obtain bus name");
      dlt_user_log_write_finish(auStack_820);
    }
    g_dbus_connection_close(param_1,0,0,0);
  }
  g_main_loop_quit(DAT_0001534c);
  return;
}



//==== FUN_0000bf20 @ 0000bf20 size=724

/* WARNING: Removing unreachable block (ram,0x0000c064) */
/* WARNING: Removing unreachable block (ram,0x0000c090) */

void FUN_0000bf20(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 local_834 [4];
  undefined1 auStack_830 [2076];
  
  DAT_00015354 = FUN_0000bda0();
  if (DAT_00015354 == 0) {
    if (((DAT_00015360 != (char *)0x0) && ('\x01' < *DAT_00015360)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00015358,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_830,"swlProdUtils_OnBusAcquiredCB");
      dlt_user_log_write_string(auStack_830,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_830,"Error skeleton");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    g_signal_connect_data(DAT_00015354,"handle-begin-data-update",FUN_0000c37c,0,0,0);
    g_signal_connect_data(DAT_00015354,"handle-end-data-update",FUN_0000c1f8,0,0,0);
    if (((DAT_00015360 != (char *)0x0) && ('\x03' < *DAT_00015360)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00015358,auStack_830,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_830,"swlProdUtils_OnBusAcquiredCB");
      dlt_user_log_write_string(auStack_830,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_830,"Connected signals");
      dlt_user_log_write_finish(auStack_830);
    }
    uVar1 = g_dbus_interface_skeleton_get_type();
    uVar1 = g_type_check_instance_cast(DAT_00015354,uVar1);
    iVar2 = g_dbus_interface_skeleton_export
                      (uVar1,param_1,"/com/contiautomotive/ssw/ovip/swl",local_834);
    if (iVar2 == 1) {
      if (((DAT_00015360 != (char *)0x0) && ('\x03' < *DAT_00015360)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00015358,auStack_830,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"SWL: ProdUtils: ");
        dlt_user_log_write_string(auStack_830,"swlProdUtils_OnBusAcquiredCB");
        dlt_user_log_write_string(auStack_830,&DAT_0000ca58);
        dlt_user_log_write_string(auStack_830,"Skeleton exported");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    else if (((DAT_00015360 != (char *)0x0) && ('\x01' < *DAT_00015360)) &&
            (iVar2 = dlt_user_log_write_start(&DAT_00015358,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_830,"swlProdUtils_OnBusAcquiredCB");
      dlt_user_log_write_string(auStack_830,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_830,"Error export = ");
      dlt_user_log_write_string(auStack_830,&DAT_0000caf8);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return;
}



//==== FUN_0000c1f8 @ 0000c1f8 size=384

undefined4 FUN_0000c1f8(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  int *piVar2;
  undefined4 uVar3;
  undefined1 auStack_828 [2072];
  
  iVar1 = mount((char *)0x0,"/mnt/mmc_ovip",(char *)0x0,0x21,(void *)0x0);
  if (iVar1 == 0) {
    if (((DAT_00015360 != (char *)0x0) && ('\x03' < *DAT_00015360)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_828,"swlProdUtils_EndDataUpdateCB");
      dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_828,"RO remount of eMMC successfully executed");
      dlt_user_log_write_finish(auStack_828);
    }
    uVar3 = 1;
  }
  else {
    if (((DAT_00015360 != (char *)0x0) && ('\x01' < *DAT_00015360)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_828,"swlProdUtils_EndDataUpdateCB");
      dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_828,"RO remount of ");
      dlt_user_log_write_string(auStack_828,"/mnt/mmc_ovip");
      dlt_user_log_write_string(auStack_828,"failed: ERRNO = ");
      piVar2 = __errno_location();
      dlt_user_log_write_int(auStack_828,*piVar2);
      dlt_user_log_write_finish(auStack_828);
    }
    uVar3 = 3;
  }
  FUN_0000b07c(param_1,param_2);
  FUN_0000adb8(param_1,uVar3);
  return 1;
}



//==== FUN_0000c37c @ 0000c37c size=376

undefined4 FUN_0000c37c(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  int *piVar2;
  undefined4 uVar3;
  undefined1 auStack_828 [2072];
  
  iVar1 = mount((char *)0x0,"/mnt/mmc_ovip",(char *)0x0,0x20,(void *)0x0);
  if (iVar1 == 0) {
    uVar3 = 0;
    if (((DAT_00015360 != (char *)0x0) && ('\x03' < *DAT_00015360)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_828,"swlProdUtils_BeginDataUpdateCB");
      dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_828,"RW eMMC remount successfully executed");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    if (((DAT_00015360 != (char *)0x0) && ('\x01' < *DAT_00015360)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"SWL: ProdUtils: ");
      dlt_user_log_write_string(auStack_828,"swlProdUtils_BeginDataUpdateCB");
      dlt_user_log_write_string(auStack_828,&DAT_0000ca58);
      dlt_user_log_write_string(auStack_828,"RW remount of ");
      dlt_user_log_write_string(auStack_828,"/mnt/mmc_ovip");
      dlt_user_log_write_string(auStack_828,"failed: ERRNO = ");
      piVar2 = __errno_location();
      dlt_user_log_write_int(auStack_828,*piVar2);
      dlt_user_log_write_finish(auStack_828);
    }
    uVar3 = 2;
  }
  FUN_0000b058(param_1,param_2);
  FUN_0000adb8(param_1,uVar3);
  return 1;
}



//==== FUN_0000c4f8 @ 0000c4f8 size=152

void FUN_0000c4f8(undefined *param_1)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  iVar1 = dlt_user_log_write_start(&DAT_00015358,auStack_820,4);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"SWL: ProdUtils: ");
    dlt_user_log_write_string(auStack_820,"swlProdUtils_OnNameAcquiredCB");
    dlt_user_log_write_string(auStack_820,&DAT_0000ca58);
    dlt_user_log_write_string(auStack_820,"Successfully obtained DBUS name =");
    if (param_1 == (undefined *)0x0) {
      param_1 = &DAT_0000caf8;
    }
    dlt_user_log_write_string(auStack_820,param_1);
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== FUN_0000c5bc @ 0000c5bc size=92

/* WARNING: Removing unreachable block (ram,0x0000c5e8) */

void FUN_0000c5bc(EVP_PKEY_CTX *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 *puVar2;
  
  _init(param_1);
  puVar2 = (undefined4 *)0x14ffc;
  iVar1 = 0;
  do {
    iVar1 = iVar1 + 1;
    puVar2 = puVar2 + 1;
    (*(code *)*puVar2)(param_1,param_2,param_3,(code *)*puVar2,param_4);
  } while (iVar1 != 1);
  return;
}



//==== _fini @ 0000c624 size=8

void _fini(void)

{
  return;
}



