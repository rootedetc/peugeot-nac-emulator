// decompiled from: libpers_common.so.2.1.6 arch=ARM/little/32/v8
//==== _init @ 356e7740 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = entry();
  return iVar1;
}



//==== entry @ 356e8438 size=40

/* WARNING: Removing unreachable block (ram,0x356e844c) */

void processEntry entry(void)

{
  __gmon_start__();
  return;
}



//==== FUN_356e845c @ 356e845c size=68

/* WARNING: Removing unreachable block (ram,0x356e8488) */
/* WARNING: Removing unreachable block (ram,0x356e8494) */
/* WARNING: Removing unreachable block (ram,0x356e8498) */

void FUN_356e845c(void)

{
  return;
}



//==== _FINI_0 @ 356e850c size=84

void _FINI_0(void)

{
  if (__bss_start__ == '\0') {
    __cxa_finalize(DAT_3570eb08);
    FUN_356e845c();
    __bss_start__ = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 356e8574 size=136

/* WARNING: Removing unreachable block (ram,0x356e84e0) */
/* WARNING: Removing unreachable block (ram,0x356e84ec) */
/* WARNING: Removing unreachable block (ram,0x356e84f0) */

void _INIT_0(void)

{
  if (DAT_3570da28 != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



//==== FUN_356e8650 @ 356e8650 size=336

void FUN_356e8650(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-register-pers-admin-notification",*param_1,2,0xc,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,6,uVar1,0x40,0x40,0x40,0x18,0x1c);
  g_signal_new("handle-un-register-pers-admin-notification",*param_1,2,0x10,(undefined *)0x6aa6f95c,
               0,(undefined *)0x6aa5c4dc,0x14,4,uVar1,0x40,0x40,0x18);
  g_signal_new("handle-persistence-admin-request-completed",*param_1,2,8,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,3,uVar1,0x1c,0x18);
  g_signal_new("service-restart",*param_1,2,0x14,0,0,(undefined *)0x6aa5c4dc,4,0);
  return;
}



//==== FUN_356e87bc @ 356e87bc size=120

void FUN_356e87bc(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-persistence-admin-request",*param_1,2,8,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,3,uVar1,0x18,0x18);
  return;
}



//==== FUN_356e88c4 @ 356e88c4 size=128

void FUN_356e88c4(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_3570eb84 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_356e9658;
  *(undefined **)(iVar1 + 0x10) = &DAT_356e85bc;
  *(undefined **)(iVar1 + 0xc) = &DAT_356e85c0;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined **)(iVar1 + 0x48) = &DAT_356e8d34;
  *(code **)(iVar1 + 0x44) = FUN_356e9504;
  return;
}



//==== FUN_356e895c @ 356e895c size=128

void FUN_356e895c(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_3570eb88 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_356ea870;
  *(undefined **)(iVar1 + 0x10) = &DAT_356e85f0;
  *(undefined **)(iVar1 + 0xc) = &DAT_356e85f4;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined **)(iVar1 + 0x48) = &DAT_356ea30c;
  *(code **)(iVar1 + 0x44) = FUN_356ea71c;
  return;
}



//==== FUN_356e89f4 @ 356e89f4 size=128

void FUN_356e89f4(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_3570eb8c = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_356eb86c;
  *(undefined **)(iVar1 + 0x10) = &DAT_356e8618;
  *(undefined **)(iVar1 + 0xc) = &DAT_356e861c;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined **)(iVar1 + 0x48) = &DAT_356eb488;
  *(code **)(iVar1 + 0x44) = FUN_356eb718;
  return;
}



//==== FUN_356e8aa8 @ 356e8aa8 size=128

void FUN_356e8aa8(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_3570eb90 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_356ea14c;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_356e8c84;
  *(code **)(iVar1 + 0x4c) = FUN_356ea104;
  *(undefined **)(iVar1 + 0x50) = &DAT_356e85d8;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_356e85c8;
  return;
}



//==== FUN_356e8b40 @ 356e8b40 size=128

void FUN_356e8b40(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_3570eb94 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_356eb2c8;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_356ea25c;
  *(code **)(iVar1 + 0x4c) = FUN_356eb280;
  *(undefined **)(iVar1 + 0x50) = &DAT_356e8610;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_356e85fc;
  return;
}



//==== FUN_356e8bd8 @ 356e8bd8 size=128

void FUN_356e8bd8(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_3570eb98 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_356ec38c;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_356eb3d8;
  *(code **)(iVar1 + 0x4c) = FUN_356ec344;
  *(undefined **)(iVar1 + 0x50) = &DAT_356e8638;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_356e8624;
  return;
}



//==== oip_persistence_admin_interface_info @ 356e8c70 size=16

undefined * oip_persistence_admin_interface_info(void)

{
  return &DAT_3570dab0;
}



//==== oip_persistence_admin_override_properties @ 356e8c88 size=8

int oip_persistence_admin_override_properties(undefined4 param_1,int param_2)

{
  return param_2 + -1;
}



//==== oip_persistence_admin_get_type @ 356e8c90 size=148

int oip_persistence_admin_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if (DAT_3570eb9c == 0) {
    iVar1 = g_once_init_enter(&DAT_3570eb9c);
    if (iVar1 != 0) {
      uVar2 = g_intern_static_string("OipPersistenceAdmin");
      uVar2 = g_type_register_static_simple(8,uVar2,0x18,FUN_356e8650,0,0,0);
      g_type_interface_add_prerequisite(uVar2,0x50);
      g_once_init_leave(&DAT_3570eb9c,uVar2);
    }
  }
  return DAT_3570eb9c;
}



//==== oip_persistence_admin_emit_service_restart @ 356e8e68 size=12

void oip_persistence_admin_emit_service_restart(undefined4 param_1)

{
  g_signal_emit_by_name(param_1,"service-restart");
  return;
}



//==== oip_persistence_admin_call_register_pers_admin_notification @ 356e8e78 size=148

void oip_persistence_admin_call_register_pers_admin_notification
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(sssiu)",param_2,param_3,param_4,param_5,param_6);
  g_dbus_proxy_call(uVar1,"RegisterPersAdminNotification",uVar2,0);
  return;
}



//==== oip_persistence_admin_call_register_pers_admin_notification_finish @ 356e8f14 size=92

bool oip_persistence_admin_call_register_pers_admin_notification_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== oip_persistence_admin_call_register_pers_admin_notification_sync @ 356e8f74 size=180

bool oip_persistence_admin_call_register_pers_admin_notification_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7,undefined4 param_8,
               undefined4 param_9)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(sssiu)",param_2,param_3,param_4,param_5,param_6);
  iVar3 = g_dbus_proxy_call_sync
                    (uVar1,"RegisterPersAdminNotification",uVar2,0,0xffffffff,param_8,param_9);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35700fc0,param_7);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== oip_persistence_admin_call_un_register_pers_admin_notification @ 356e9034 size=132

void oip_persistence_admin_call_un_register_pers_admin_notification
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssi)",param_2,param_3,param_4);
  g_dbus_proxy_call(uVar1,"UnRegisterPersAdminNotification",uVar2,0,0xffffffff,param_5,param_6,
                    param_7);
  return;
}



//==== oip_persistence_admin_call_un_register_pers_admin_notification_finish @ 356e90c0 size=92

bool oip_persistence_admin_call_un_register_pers_admin_notification_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== oip_persistence_admin_call_un_register_pers_admin_notification_sync @ 356e9120 size=164

bool oip_persistence_admin_call_un_register_pers_admin_notification_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(ssi)",param_2,param_3,param_4);
  iVar3 = g_dbus_proxy_call_sync
                    (uVar1,"UnRegisterPersAdminNotification",uVar2,0,0xffffffff,param_6,param_7);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35700fc0,param_5);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== oip_persistence_admin_call_persistence_admin_request_completed @ 356e91d0 size=124

void oip_persistence_admin_call_persistence_admin_request_completed
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_35700fec,param_2,param_3);
  g_dbus_proxy_call(uVar1,"PersistenceAdminRequestCompleted",uVar2,0,0xffffffff,param_4,param_5,
                    param_6);
  return;
}



//==== oip_persistence_admin_call_persistence_admin_request_completed_finish @ 356e9254 size=92

bool oip_persistence_admin_call_persistence_admin_request_completed_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== oip_persistence_admin_call_persistence_admin_request_completed_sync @ 356e92b4 size=160

bool oip_persistence_admin_call_persistence_admin_request_completed_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_35700fec,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync
                    (uVar1,"PersistenceAdminRequestCompleted",uVar2,0,0xffffffff,param_5,param_6);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35700fc0,param_4);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== oip_persistence_admin_complete_register_pers_admin_notification @ 356e9360 size=52

void oip_persistence_admin_complete_register_pers_admin_notification
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== oip_persistence_admin_complete_un_register_pers_admin_notification @ 356e938c size=40

void oip_persistence_admin_complete_un_register_pers_admin_notification
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== oip_persistence_admin_complete_persistence_admin_request_completed @ 356e93b8 size=40

void oip_persistence_admin_complete_persistence_admin_request_completed
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== oip_persistence_admin_proxy_get_type @ 356e93e4 size=196

int oip_persistence_admin_proxy_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_3570eba0;
  if (DAT_3570eba0 == 0) {
    iVar1 = g_once_init_enter(&DAT_3570eba0);
    if (iVar1 != 0) {
      uVar2 = g_dbus_proxy_get_type();
      uVar3 = g_intern_static_string("OipPersistenceAdminProxy");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_356e88c4,0x14,FUN_356e94c0,0);
      local_1c = &DAT_356e85c4;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = oip_persistence_admin_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_3570eba0,uVar2);
    }
  }
  return DAT_3570eba0;
}



//==== FUN_356e94c0 @ 356e94c0 size=68

void FUN_356e94c0(int param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = oip_persistence_admin_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = oip_persistence_admin_interface_info();
  g_dbus_proxy_set_interface_info(uVar1,uVar2);
  return;
}



//==== FUN_356e9504 @ 356e9504 size=324

void FUN_356e9504(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_28;
  undefined4 local_24;
  
  uVar1 = oip_persistence_admin_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_24);
  while (iVar3 = g_variant_iter_next(local_24,"{&sv}",&local_28,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dab0,local_28);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_28);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_24);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dab0);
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



//==== FUN_356e9658 @ 356e9658 size=68

void FUN_356e9658(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = oip_persistence_admin_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_3570eb84,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== oip_persistence_admin_proxy_new @ 356e96a0 size=156

void oip_persistence_admin_proxy_new
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = oip_persistence_admin_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name","org.genivi.persistence.admin",0);
  return;
}



//==== oip_persistence_admin_proxy_new_finish @ 356e9754 size=96

undefined4 oip_persistence_admin_proxy_new_finish(undefined4 param_1,undefined4 param_2)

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
  uVar1 = oip_persistence_admin_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== oip_persistence_admin_proxy_new_sync @ 356e97b4 size=176

void oip_persistence_admin_proxy_new_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = oip_persistence_admin_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.persistence.admin",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = oip_persistence_admin_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== oip_persistence_admin_proxy_new_for_bus @ 356e987c size=156

void oip_persistence_admin_proxy_new_for_bus
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = oip_persistence_admin_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name","org.genivi.persistence.admin",0);
  return;
}



//==== oip_persistence_admin_proxy_new_for_bus_finish @ 356e9930 size=96

undefined4 oip_persistence_admin_proxy_new_for_bus_finish(undefined4 param_1,undefined4 param_2)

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
  uVar1 = oip_persistence_admin_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== oip_persistence_admin_proxy_new_for_bus_sync @ 356e9990 size=176

void oip_persistence_admin_proxy_new_for_bus_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = oip_persistence_admin_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.persistence.admin",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = oip_persistence_admin_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== oip_persistence_admin_skeleton_get_type @ 356e9a58 size=196

int oip_persistence_admin_skeleton_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined1 *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_3570eba4;
  if (DAT_3570eba4 == 0) {
    iVar1 = g_once_init_enter(&DAT_3570eba4);
    if (iVar1 != 0) {
      uVar2 = g_dbus_interface_skeleton_get_type();
      uVar3 = g_intern_static_string("OipPersistenceAdminSkeleton");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0x98,FUN_356e8aa8,0x14,FUN_356e9bd4,0);
      local_1c = &LAB_356e85dc;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = oip_persistence_admin_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_3570eba4,uVar2);
    }
  }
  return DAT_3570eba4;
}



//==== FUN_356e9b34 @ 356e9b34 size=148

void FUN_356e9b34(undefined4 param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = oip_persistence_admin_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_interface_skeleton_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_interface_skeleton_get_connection();
  if (iVar3 != 0) {
    g_type_check_instance_cast(uVar1,uVar2);
    uVar1 = g_dbus_interface_skeleton_get_object_path();
    uVar2 = g_variant_new(&DAT_357010b0);
    g_dbus_connection_emit_signal
              (iVar3,0,uVar1,"org.genivi.persistence.admin","ServiceRestart",uVar2,0);
  }
  return;
}



//==== FUN_356e9bd4 @ 356e9bd4 size=100

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356e9bd4(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = oip_persistence_admin_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*_DAT_6aa078f4)();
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



//==== FUN_356e9c40 @ 356e9c40 size=276

char * FUN_356e9c40(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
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
  
  uVar1 = oip_persistence_admin_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dab0,in_stack_00000000);
  if (iVar3 == 0) {
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"generated/PasClientNotificationGen.c",0x5c3,
               "_oip_persistence_admin_skeleton_handle_set_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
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
      return (char *)0x1;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_356e9d68 @ 356e9d68 size=276

char * FUN_356e9d68(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = oip_persistence_admin_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dab0,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x17290;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"generated/PasClientNotificationGen.c",0x5a1,
               "_oip_persistence_admin_skeleton_handle_get_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
    if (iVar4 != 0) {
      g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
      uVar1 = g_type_check_instance_cast(puVar2,0x50);
      g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
      uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
      pcVar5 = (char *)g_dbus_gvalue_to_gvariant(&local_30,uVar1);
      g_value_unset(&local_30);
      return pcVar5;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_356ea104 @ 356ea104 size=68

void FUN_356ea104(undefined4 param_1)

{
  undefined4 uVar1;
  undefined1 auStack_48 [64];
  
  uVar1 = oip_persistence_admin_skeleton_get_type();
  g_type_check_instance_cast(param_1,uVar1);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_48,uVar1);
  g_variant_builder_end(auStack_48);
  return;
}



//==== FUN_356ea14c @ 356ea14c size=192

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356ea14c(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = oip_persistence_admin_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),&LAB_356e8a8c,0);
  g_list_free(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4));
  iVar3 = *(int *)(iVar2 + 0x10);
  if (*(int *)(iVar3 + 8) != 0) {
    g_source_destroy();
    iVar3 = *(int *)(iVar2 + 0x10);
  }
  if (*(int *)(iVar3 + 0xc) != 0) {
    g_main_context_unref();
  }
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa07904)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_3570eb90,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== oip_persistence_admin_skeleton_new @ 356ea220 size=40

void oip_persistence_admin_skeleton_new(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = oip_persistence_admin_skeleton_get_type();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = oip_persistence_admin_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== oip_persistence_adminconsumer_interface_info @ 356ea248 size=16

undefined * oip_persistence_adminconsumer_interface_info(void)

{
  return &DAT_3570dacc;
}



//==== oip_persistence_adminconsumer_override_properties @ 356ea260 size=8

int oip_persistence_adminconsumer_override_properties(undefined4 param_1,int param_2)

{
  return param_2 + -1;
}



//==== oip_persistence_adminconsumer_get_type @ 356ea268 size=148

int oip_persistence_adminconsumer_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if (DAT_3570eba8 == 0) {
    iVar1 = g_once_init_enter(&DAT_3570eba8);
    if (iVar1 != 0) {
      uVar2 = g_intern_static_string("OipPersistenceAdminconsumer");
      uVar2 = g_type_register_static_simple(8,uVar2,0xc,FUN_356e87bc,0,0,0);
      g_type_interface_add_prerequisite(uVar2,0x50);
      g_once_init_leave(&DAT_3570eba8,uVar2);
    }
  }
  return DAT_3570eba8;
}



//==== oip_persistence_adminconsumer_call_persistence_admin_request @ 356ea440 size=124

void oip_persistence_adminconsumer_call_persistence_admin_request
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_35701164,param_2,param_3);
  g_dbus_proxy_call(uVar1,"PersistenceAdminRequest",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== oip_persistence_adminconsumer_call_persistence_admin_request_finish @ 356ea4c4 size=92

bool oip_persistence_adminconsumer_call_persistence_admin_request_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== oip_persistence_adminconsumer_call_persistence_admin_request_sync @ 356ea524 size=160

bool oip_persistence_adminconsumer_call_persistence_admin_request_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_35701164,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"PersistenceAdminRequest",uVar2,0,0xffffffff,param_5,param_6)
  ;
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35700fc0,param_4);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== oip_persistence_adminconsumer_complete_persistence_admin_request @ 356ea5d0 size=40

void oip_persistence_adminconsumer_complete_persistence_admin_request
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== oip_persistence_adminconsumer_proxy_get_type @ 356ea5fc size=196

int oip_persistence_adminconsumer_proxy_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_3570ebac;
  if (DAT_3570ebac == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebac);
    if (iVar1 != 0) {
      uVar2 = g_dbus_proxy_get_type();
      uVar3 = g_intern_static_string("OipPersistenceAdminconsumerProxy");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_356e895c,0x14,FUN_356ea6d8,0);
      local_1c = &DAT_356e85f8;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = oip_persistence_adminconsumer_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_3570ebac,uVar2);
    }
  }
  return DAT_3570ebac;
}



//==== FUN_356ea6d8 @ 356ea6d8 size=68

void FUN_356ea6d8(int param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = oip_persistence_adminconsumer_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = oip_persistence_adminconsumer_interface_info();
  g_dbus_proxy_set_interface_info(uVar1,uVar2);
  return;
}



//==== FUN_356ea71c @ 356ea71c size=324

void FUN_356ea71c(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_28;
  undefined4 local_24;
  
  uVar1 = oip_persistence_adminconsumer_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_24);
  while (iVar3 = g_variant_iter_next(local_24,"{&sv}",&local_28,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dacc,local_28);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_28);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_24);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dacc);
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



//==== FUN_356ea870 @ 356ea870 size=68

void FUN_356ea870(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = oip_persistence_adminconsumer_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_3570eb88,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== oip_persistence_adminconsumer_proxy_new @ 356ea8b8 size=156

void oip_persistence_adminconsumer_proxy_new
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = oip_persistence_adminconsumer_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name",
             "org.genivi.persistence.adminconsumer",0);
  return;
}



//==== oip_persistence_adminconsumer_proxy_new_finish @ 356ea96c size=96

undefined4 oip_persistence_adminconsumer_proxy_new_finish(undefined4 param_1,undefined4 param_2)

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
  uVar1 = oip_persistence_adminconsumer_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== oip_persistence_adminconsumer_proxy_new_sync @ 356ea9cc size=176

void oip_persistence_adminconsumer_proxy_new_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = oip_persistence_adminconsumer_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.persistence.adminconsumer",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = oip_persistence_adminconsumer_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== oip_persistence_adminconsumer_proxy_new_for_bus @ 356eaa94 size=156

void oip_persistence_adminconsumer_proxy_new_for_bus
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = oip_persistence_adminconsumer_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name","org.genivi.persistence.adminconsumer",0);
  return;
}



//==== oip_persistence_adminconsumer_proxy_new_for_bus_finish @ 356eab48 size=96

undefined4
oip_persistence_adminconsumer_proxy_new_for_bus_finish(undefined4 param_1,undefined4 param_2)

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
  uVar1 = oip_persistence_adminconsumer_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== oip_persistence_adminconsumer_proxy_new_for_bus_sync @ 356eaba8 size=176

void oip_persistence_adminconsumer_proxy_new_for_bus_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = oip_persistence_adminconsumer_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.persistence.adminconsumer",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = oip_persistence_adminconsumer_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== oip_persistence_adminconsumer_skeleton_get_type @ 356eac70 size=196

int oip_persistence_adminconsumer_skeleton_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_3570ebb0;
  if (DAT_3570ebb0 == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebb0);
    if (iVar1 != 0) {
      uVar2 = g_dbus_interface_skeleton_get_type();
      uVar3 = g_intern_static_string("OipPersistenceAdminconsumerSkeleton");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0x98,FUN_356e8b40,0x14,FUN_356ead4c,0);
      local_1c = &DAT_356e8614;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = oip_persistence_adminconsumer_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_3570ebb0,uVar2);
    }
  }
  return DAT_3570ebb0;
}



//==== FUN_356ead4c @ 356ead4c size=100

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356ead4c(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = oip_persistence_adminconsumer_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*_DAT_6aa078f4)();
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



//==== FUN_356eadb8 @ 356eadb8 size=280

char * FUN_356eadb8(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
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
  
  uVar1 = oip_persistence_adminconsumer_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dacc,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x1623c;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"generated/PasClientNotificationGen.c",0x95d,
               "_oip_persistence_adminconsumer_skeleton_handle_set_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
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
      return (char *)0x1;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_356eaee4 @ 356eaee4 size=276

char * FUN_356eaee4(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = oip_persistence_adminconsumer_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dacc,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x16114;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"generated/PasClientNotificationGen.c",0x93b,
               "_oip_persistence_adminconsumer_skeleton_handle_get_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
    if (iVar4 != 0) {
      g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
      uVar1 = g_type_check_instance_cast(puVar2,0x50);
      g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
      uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
      pcVar5 = (char *)g_dbus_gvalue_to_gvariant(&local_30,uVar1);
      g_value_unset(&local_30);
      return pcVar5;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_356eb280 @ 356eb280 size=68

void FUN_356eb280(undefined4 param_1)

{
  undefined4 uVar1;
  undefined1 auStack_48 [64];
  
  uVar1 = oip_persistence_adminconsumer_skeleton_get_type();
  g_type_check_instance_cast(param_1,uVar1);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_48,uVar1);
  g_variant_builder_end(auStack_48);
  return;
}



//==== FUN_356eb2c8 @ 356eb2c8 size=192

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356eb2c8(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = oip_persistence_adminconsumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),&LAB_356e8a8c,0);
  g_list_free(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4));
  iVar3 = *(int *)(iVar2 + 0x10);
  if (*(int *)(iVar3 + 8) != 0) {
    g_source_destroy();
    iVar3 = *(int *)(iVar2 + 0x10);
  }
  if (*(int *)(iVar3 + 0xc) != 0) {
    g_main_context_unref();
  }
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa07904)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_3570eb94,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== oip_persistence_adminconsumer_skeleton_new @ 356eb39c size=40

void oip_persistence_adminconsumer_skeleton_new(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = oip_persistence_adminconsumer_skeleton_get_type();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = oip_persistence_adminconsumer_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== oip_persistence_pcl_interface_info @ 356eb3c4 size=16

undefined * oip_persistence_pcl_interface_info(void)

{
  return &DAT_3570dae8;
}



//==== oip_persistence_pcl_override_properties @ 356eb3dc size=8

int oip_persistence_pcl_override_properties(undefined4 param_1,int param_2)

{
  return param_2 + -1;
}



//==== oip_persistence_pcl_get_type @ 356eb3e4 size=148

int oip_persistence_pcl_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if (DAT_3570ebb4 == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebb4);
    if (iVar1 != 0) {
      uVar2 = g_intern_static_string("OipPersistencePcl");
      uVar2 = g_type_register_static_simple(8,uVar2,0xc,&LAB_356e8844,0,0,0);
      g_type_interface_add_prerequisite(uVar2,0x50);
      g_once_init_leave(&DAT_3570ebb4,uVar2);
    }
  }
  return DAT_3570ebb4;
}



//==== oip_persistence_pcl_emit_persistence_res_change @ 356eb5bc size=56

void oip_persistence_pcl_emit_persistence_res_change
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  g_signal_emit_by_name(param_1,"persistence-res-change",param_2,param_3,param_4,param_5,param_6);
  return;
}



//==== oip_persistence_pcl_proxy_get_type @ 356eb5f8 size=196

int oip_persistence_pcl_proxy_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_3570ebb8;
  if (DAT_3570ebb8 == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebb8);
    if (iVar1 != 0) {
      uVar2 = g_dbus_proxy_get_type();
      uVar3 = g_intern_static_string("OipPersistencePclProxy");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_356e89f4,0x14,FUN_356eb6d4,0);
      local_1c = &DAT_356e8620;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = oip_persistence_pcl_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_3570ebb8,uVar2);
    }
  }
  return DAT_3570ebb8;
}



//==== FUN_356eb6d4 @ 356eb6d4 size=68

void FUN_356eb6d4(int param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = oip_persistence_pcl_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = oip_persistence_pcl_interface_info();
  g_dbus_proxy_set_interface_info(uVar1,uVar2);
  return;
}



//==== FUN_356eb718 @ 356eb718 size=324

void FUN_356eb718(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_28;
  undefined4 local_24;
  
  uVar1 = oip_persistence_pcl_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_24);
  while (iVar3 = g_variant_iter_next(local_24,"{&sv}",&local_28,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dae8,local_28);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_28);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_24);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dae8);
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



//==== FUN_356eb86c @ 356eb86c size=68

void FUN_356eb86c(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = oip_persistence_pcl_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_3570eb8c,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== oip_persistence_pcl_proxy_new @ 356eb8b4 size=156

void oip_persistence_pcl_proxy_new
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = oip_persistence_pcl_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name","org.genivi.persistence.pcl",0);
  return;
}



//==== oip_persistence_pcl_proxy_new_finish @ 356eb968 size=96

undefined4 oip_persistence_pcl_proxy_new_finish(undefined4 param_1,undefined4 param_2)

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
  uVar1 = oip_persistence_pcl_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== oip_persistence_pcl_proxy_new_sync @ 356eb9c8 size=176

void oip_persistence_pcl_proxy_new_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = oip_persistence_pcl_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.persistence.pcl",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = oip_persistence_pcl_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== oip_persistence_pcl_proxy_new_for_bus @ 356eba90 size=156

void oip_persistence_pcl_proxy_new_for_bus
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = oip_persistence_pcl_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name","org.genivi.persistence.pcl",0);
  return;
}



//==== oip_persistence_pcl_proxy_new_for_bus_finish @ 356ebb44 size=96

undefined4 oip_persistence_pcl_proxy_new_for_bus_finish(undefined4 param_1,undefined4 param_2)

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
  uVar1 = oip_persistence_pcl_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== oip_persistence_pcl_proxy_new_for_bus_sync @ 356ebba4 size=176

void oip_persistence_pcl_proxy_new_for_bus_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = oip_persistence_pcl_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.persistence.pcl",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = oip_persistence_pcl_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== oip_persistence_pcl_skeleton_get_type @ 356ebc6c size=196

int oip_persistence_pcl_skeleton_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined1 *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_3570ebbc;
  if (DAT_3570ebbc == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebbc);
    if (iVar1 != 0) {
      uVar2 = g_dbus_interface_skeleton_get_type();
      uVar3 = g_intern_static_string("OipPersistencePclSkeleton");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0x98,FUN_356e8bd8,0x14,FUN_356ebe10,0);
      local_1c = &LAB_356e863c;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = oip_persistence_pcl_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_3570ebbc,uVar2);
    }
  }
  return DAT_3570ebbc;
}



//==== FUN_356ebd48 @ 356ebd48 size=188

void FUN_356ebd48(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = oip_persistence_pcl_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_interface_skeleton_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_interface_skeleton_get_connection();
  if (iVar3 != 0) {
    g_type_check_instance_cast(uVar1,uVar2);
    uVar1 = g_dbus_interface_skeleton_get_object_path();
    uVar2 = g_variant_new("(usuuu)",param_2,param_3,param_4,param_5,param_6);
    g_dbus_connection_emit_signal
              (iVar3,0,uVar1,"org.genivi.persistence.pcl","PersistenceResChange",uVar2,0);
  }
  return;
}



//==== FUN_356ebe10 @ 356ebe10 size=100

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356ebe10(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = oip_persistence_pcl_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*_DAT_6aa078f4)();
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



//==== FUN_356ebe7c @ 356ebe7c size=280

char * FUN_356ebe7c(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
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
  
  uVar1 = oip_persistence_pcl_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dae8,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x15178;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"generated/PasClientNotificationGen.c",0xc8d,
               "_oip_persistence_pcl_skeleton_handle_set_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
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
      return (char *)0x1;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_356ebfa8 @ 356ebfa8 size=276

char * FUN_356ebfa8(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = oip_persistence_pcl_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570dae8,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x15050;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"generated/PasClientNotificationGen.c",0xc6b,
               "_oip_persistence_pcl_skeleton_handle_get_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
    if (iVar4 != 0) {
      g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
      uVar1 = g_type_check_instance_cast(puVar2,0x50);
      g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
      uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
      pcVar5 = (char *)g_dbus_gvalue_to_gvariant(&local_30,uVar1);
      g_value_unset(&local_30);
      return pcVar5;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_356ec344 @ 356ec344 size=68

void FUN_356ec344(undefined4 param_1)

{
  undefined4 uVar1;
  undefined1 auStack_48 [64];
  
  uVar1 = oip_persistence_pcl_skeleton_get_type();
  g_type_check_instance_cast(param_1,uVar1);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_48,uVar1);
  g_variant_builder_end(auStack_48);
  return;
}



//==== FUN_356ec38c @ 356ec38c size=192

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356ec38c(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = oip_persistence_pcl_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),&LAB_356e8a8c,0);
  g_list_free(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4));
  iVar3 = *(int *)(iVar2 + 0x10);
  if (*(int *)(iVar3 + 8) != 0) {
    g_source_destroy();
    iVar3 = *(int *)(iVar2 + 0x10);
  }
  if (*(int *)(iVar3 + 0xc) != 0) {
    g_main_context_unref();
  }
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa07904)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_3570eb98,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== oip_persistence_pcl_skeleton_new @ 356ec460 size=40

void oip_persistence_pcl_skeleton_new(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = oip_persistence_pcl_skeleton_get_type();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = oip_persistence_pcl_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== FUN_356ec558 @ 356ec558 size=1168

void FUN_356ec558(undefined4 *param_1)

{
  undefined4 uVar1;
  undefined **ppuVar2;
  
  uVar1 = g_dbus_method_invocation_get_type();
  ppuVar2 = &__DT_PLTGOT;
  g_signal_new("handle-get-node-state",*param_1,2,0x14,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,1,uVar1);
  g_signal_new("handle-set-session-state",*param_1,2,0x28,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,5,uVar1,0x40,0x40,0x18,0x18,ppuVar2);
  g_signal_new("handle-get-session-state",*param_1,2,0x18,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,3,uVar1,0x40,0x18);
  g_signal_new("handle-get-application-mode",*param_1,2,0xc,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,1,uVar1);
  g_signal_new("handle-register-shutdown-client",*param_1,2,0x24,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,5,uVar1,0x40,0x40,0x1c,0x1c);
  g_signal_new("handle-un-register-shutdown-client",*param_1,2,0x30,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,4,uVar1,0x40,0x40,0x1c);
  g_signal_new("handle-register-session",*param_1,2,0x20,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,5,uVar1,0x40,0x40,0x18,0x18);
  g_signal_new("handle-un-register-session",*param_1,2,0x2c,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,4,uVar1,0x40,0x40,0x18);
  g_signal_new("handle-get-app-health-count",*param_1,2,8,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,1,uVar1);
  g_signal_new("handle-get-interface-version",*param_1,2,0x10,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,1,uVar1);
  g_signal_new("handle-lifecycle-request-complete",*param_1,2,0x1c,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,3,uVar1,0x1c,0x18);
  g_signal_new("node-state",*param_1,2,0x48,0,0,(undefined *)0x6aa5c4dc,4,1,0x18);
  g_signal_new("node-application-mode",*param_1,2,0x44,0,0,(undefined *)0x6aa5c4dc,4,1,0x18);
  g_signal_new("session-state-changed",*param_1,2,0x4c,0,0,(undefined *)0x6aa5c4dc,4,3,0x40,0x18,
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



//==== FUN_356ecb68 @ 356ecb68 size=120

void FUN_356ecb68(undefined4 param_1,undefined4 param_2,int param_3)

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



//==== FUN_356ecbe4 @ 356ecbe4 size=1048

/* WARNING: Type propagation algorithm not settling */

uint FUN_356ecbe4(int *param_1,int *param_2)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 uVar3;
  int *piVar4;
  uint uVar5;
  uint uVar6;
  uint uVar7;
  uint uVar8;
  int iVar9;
  int iVar10;
  undefined4 extraout_s1;
  undefined4 extraout_s1_00;
  longlong lVar11;
  longlong lVar12;
  
  iVar9 = *param_1;
  if (iVar9 != *param_2) {
    param_1 = (int *)0x149cc;
    g_assertion_message_expr
              (0,"generated/NodeStateConsumer.c",0x69,"_g_value_equal",
               "G_VALUE_TYPE (a) == G_VALUE_TYPE (b)");
  }
  switch(iVar9) {
  case 0x10:
    iVar9 = g_value_get_uchar(param_1);
    iVar2 = g_value_get_uchar(param_2);
    return (uint)(iVar9 == iVar2);
  case 0x11:
    break;
  case 0x12:
    break;
  case 0x13:
    break;
  case 0x14:
    iVar9 = g_value_get_boolean(param_1);
    iVar2 = g_value_get_boolean(param_2);
    return (uint)(iVar9 == iVar2);
  case 0x15:
    break;
  case 0x16:
    break;
  case 0x17:
    break;
  case 0x18:
    iVar9 = g_value_get_int(param_1);
    iVar2 = g_value_get_int(param_2);
    return (uint)(iVar9 == iVar2);
  case 0x19:
    break;
  case 0x1a:
    break;
  case 0x1b:
    break;
  case 0x1c:
    iVar9 = g_value_get_uint(param_1);
    iVar2 = g_value_get_uint(param_2);
    return (uint)(iVar9 == iVar2);
  case 0x1d:
    break;
  case 0x1e:
    break;
  case 0x1f:
    break;
  case 0x20:
    break;
  case 0x21:
    break;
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
    lVar11 = g_value_get_int64(param_1);
    lVar12 = g_value_get_int64(param_2);
    return (uint)(lVar11 == lVar12);
  case 0x29:
    break;
  case 0x2a:
    break;
  case 0x2b:
    break;
  case 0x2c:
    lVar11 = g_value_get_uint64(param_1);
    lVar12 = g_value_get_uint64(param_2);
    return (uint)(lVar11 == lVar12);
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
    uVar3 = g_value_get_double(param_1);
    uVar1 = g_value_get_double(param_2);
    return (uint)((double)CONCAT44(extraout_s1,uVar3) == (double)CONCAT44(extraout_s1_00,uVar1));
  case 0x3d:
    break;
  case 0x3e:
    break;
  case 0x3f:
    break;
  case 0x40:
    uVar3 = g_value_get_string(param_1);
    uVar1 = g_value_get_string(param_2);
    uVar5 = g_strcmp0(uVar3,uVar1);
    uVar7 = 1 - uVar5;
    if (1 < uVar5) {
      uVar7 = 0;
    }
    return uVar7;
  case 0x41:
    break;
  case 0x42:
    break;
  case 0x43:
    break;
  case 0x44:
    break;
  case 0x45:
    break;
  case 0x46:
    break;
  case 0x47:
    break;
  case 0x48:
    break;
  case 0x49:
    break;
  case 0x4a:
    break;
  case 0x4b:
    break;
  case 0x4c:
    break;
  case 0x4d:
    break;
  case 0x4e:
    break;
  case 0x4f:
    break;
  case 0x50:
    break;
  case 0x51:
    break;
  case 0x52:
    break;
  case 0x53:
    break;
  case 0x54:
    uVar5 = g_value_get_variant(param_1);
    uVar7 = g_value_get_variant(param_2);
    uVar6 = 1 - uVar5;
    if (1 < uVar5) {
      uVar6 = 0;
    }
    uVar8 = 1 - uVar7;
    if (1 < uVar7) {
      uVar8 = 0;
    }
    if ((uVar8 & uVar6) != 0) {
      return 1;
    }
    if (uVar8 == 0 && uVar6 == 0) {
      uVar5 = g_variant_equal(uVar5,uVar7);
      return uVar5;
    }
    return 0;
  }
  iVar2 = g_strv_get_type();
  if (iVar9 == iVar2) {
    piVar4 = (int *)g_value_get_boxed(param_1);
    uVar5 = g_value_get_boxed(param_2);
    uVar7 = 1 - (int)piVar4;
    if ((int *)0x1 < piVar4) {
      uVar7 = 0;
    }
    uVar6 = 1 - uVar5;
    if (1 < uVar5) {
      uVar6 = 0;
    }
    if ((uVar6 & uVar7) != 0) {
      return 1;
    }
    if (uVar6 == 0 && uVar7 == 0) {
      iVar9 = g_strv_length(piVar4);
      iVar2 = g_strv_length(uVar5);
      if (iVar9 == iVar2) {
        iVar9 = *piVar4;
        if (iVar9 == 0) {
          return 1;
        }
        iVar10 = 4 - (int)piVar4;
        iVar2 = 0;
        do {
          iVar9 = g_strcmp0(iVar9,*(undefined4 *)(uVar5 + iVar2));
          if (iVar9 != 0) {
            return 0;
          }
          iVar2 = iVar10 + (int)piVar4;
          piVar4 = piVar4 + 1;
          iVar9 = *piVar4;
        } while (iVar9 != 0);
        return 1;
      }
    }
  }
  else {
    uVar3 = g_type_name(iVar9);
    g_log(0,8,"_g_value_equal() does not handle type %s",uVar3);
  }
  return 0;
}



//==== node_state_consumer_interface_info @ 356ed0cc size=16

undefined * node_state_consumer_interface_info(void)

{
  return &DAT_3570de20;
}



//==== node_state_consumer_override_properties @ 356ed0e4 size=96

int node_state_consumer_override_properties(undefined4 param_1,int param_2)

{
  g_object_class_override_property(param_1,param_2,"restart-reason");
  g_object_class_override_property(param_1,param_2 + 1,"shutdown-reason");
  g_object_class_override_property(param_1,param_2 + 2,"wake-up-reason");
  g_object_class_override_property(param_1,param_2 + 3,"boot-mode");
  return param_2 + 3;
}



//==== FUN_356ed154 @ 356ed154 size=148

void FUN_356ed154(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  
  DAT_3570ebc0 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(undefined **)(iVar1 + 0x10) = &DAT_356ed000;
  *(code **)(iVar1 + 0x18) = FUN_356eed7c;
  *(undefined **)(iVar1 + 0xc) = &DAT_356eca68;
  uVar2 = g_dbus_proxy_get_type();
  iVar3 = g_type_check_class_cast(param_1,uVar2);
  *(undefined **)(iVar3 + 0x48) = &DAT_356ed374;
  *(code **)(iVar3 + 0x44) = FUN_356eec28;
  node_state_consumer_override_properties(iVar1,1,FUN_356eec28,param_4);
  return;
}



//==== FUN_356ed200 @ 356ed200 size=172

void FUN_356ed200(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_3570ebc4 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14,&DAT_3570ebc0,0x219a0,param_4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0xc) = FUN_356f0234;
  *(code **)(iVar1 + 0x20) = FUN_356f0124;
  *(code **)(iVar1 + 0x10) = FUN_356f0450;
  *(code **)(iVar1 + 0x18) = FUN_356f0550;
  node_state_consumer_override_properties(iVar1,1);
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_356ed0e0;
  *(code **)(iVar1 + 0x4c) = FUN_356f0000;
  *(code **)(iVar1 + 0x50) = FUN_356eff38;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_356ec4cc;
  return;
}



//==== node_state_consumer_get_type @ 356ed2d0 size=148

int node_state_consumer_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if (DAT_3570ebc8 == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebc8);
    if (iVar1 != 0) {
      uVar2 = g_intern_static_string("NodeStateConsumer");
      uVar2 = g_type_register_static_simple(8,uVar2,0x50,FUN_356ec558,0,0,0);
      g_type_interface_add_prerequisite(uVar2,0x50);
      g_once_init_leave(&DAT_3570ebc8,uVar2);
    }
  }
  return DAT_3570ebc8;
}



//==== node_state_consumer_get_restart_reason @ 356ed4a8 size=40

void node_state_consumer_get_restart_reason(undefined4 *param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_get_type();
  iVar2 = g_type_interface_peek(*param_1,uVar1);
  (**(code **)(iVar2 + 0x38))(param_1);
  return;
}



//==== node_state_consumer_set_restart_reason @ 356ed4d0 size=40

void node_state_consumer_set_restart_reason(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_type_check_instance_cast(param_1,0x50);
  g_object_set(uVar1,"restart-reason",param_2,0);
  return;
}



//==== node_state_consumer_get_shutdown_reason @ 356ed4fc size=40

void node_state_consumer_get_shutdown_reason(undefined4 *param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_get_type();
  iVar2 = g_type_interface_peek(*param_1,uVar1);
  (**(code **)(iVar2 + 0x3c))(param_1);
  return;
}



//==== node_state_consumer_set_shutdown_reason @ 356ed524 size=40

void node_state_consumer_set_shutdown_reason(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_type_check_instance_cast(param_1,0x50);
  g_object_set(uVar1,"shutdown-reason",param_2,0);
  return;
}



//==== node_state_consumer_get_wake_up_reason @ 356ed550 size=40

void node_state_consumer_get_wake_up_reason(undefined4 *param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_get_type();
  iVar2 = g_type_interface_peek(*param_1,uVar1);
  (**(code **)(iVar2 + 0x40))(param_1);
  return;
}



//==== node_state_consumer_set_wake_up_reason @ 356ed578 size=52

void node_state_consumer_set_wake_up_reason(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_type_check_instance_cast(param_1,0x50);
  g_object_set(uVar1,"wake-up-reason",param_2,0);
  return;
}



//==== node_state_consumer_get_boot_mode @ 356ed5a4 size=40

void node_state_consumer_get_boot_mode(undefined4 *param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_get_type();
  iVar2 = g_type_interface_peek(*param_1,uVar1);
  (**(code **)(iVar2 + 0x34))(param_1);
  return;
}



//==== node_state_consumer_set_boot_mode @ 356ed5cc size=40

void node_state_consumer_set_boot_mode(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_type_check_instance_cast(param_1,0x50);
  g_object_set(uVar1,"boot-mode",param_2,0);
  return;
}



//==== node_state_consumer_emit_node_state @ 356ed5f8 size=16

void node_state_consumer_emit_node_state(undefined4 param_1,undefined4 param_2)

{
  g_signal_emit_by_name(param_1,"node-state",param_2);
  return;
}



//==== node_state_consumer_emit_node_application_mode @ 356ed60c size=16

void node_state_consumer_emit_node_application_mode(undefined4 param_1,undefined4 param_2)

{
  g_signal_emit_by_name(param_1,"node-application-mode",param_2);
  return;
}



//==== node_state_consumer_emit_session_state_changed @ 356ed620 size=44

void node_state_consumer_emit_session_state_changed
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  g_signal_emit_by_name(param_1,"session-state-changed",param_2,param_3,param_4);
  return;
}



//==== node_state_consumer_call_get_node_state @ 356ed650 size=108

void node_state_consumer_call_get_node_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_357010b0);
  g_dbus_proxy_call(uVar1,"GetNodeState",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== node_state_consumer_call_get_node_state_finish @ 356ed6c4 size=100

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
    g_variant_get(iVar2,&DAT_35701164,param_2,param_3);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_get_node_state_sync @ 356ed72c size=152

bool node_state_consumer_call_get_node_state_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_357010b0);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"GetNodeState",uVar2,0,0xffffffff,param_4,param_5);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35701164,param_2,param_3);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_set_session_state @ 356ed7d0 size=140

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



//==== node_state_consumer_call_set_session_state_finish @ 356ed864 size=92

bool node_state_consumer_call_set_session_state_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_set_session_state_sync @ 356ed8c4 size=172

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
    g_variant_get(iVar3,&DAT_35700fc0,param_6);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_get_session_state @ 356ed97c size=124

void node_state_consumer_call_get_session_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_3570177c,param_2,param_3);
  g_dbus_proxy_call(uVar1,"GetSessionState",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== node_state_consumer_call_get_session_state_finish @ 356eda00 size=100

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
    g_variant_get(iVar2,&DAT_35701164,param_2,param_3);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_get_session_state_sync @ 356eda68 size=164

bool node_state_consumer_call_get_session_state_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_3570177c,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"GetSessionState",uVar2,0,0xffffffff,param_6,param_7);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35701164,param_4,param_5);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_get_application_mode @ 356edb18 size=108

void node_state_consumer_call_get_application_mode
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_357010b0);
  g_dbus_proxy_call(uVar1,"GetApplicationMode",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== node_state_consumer_call_get_application_mode_finish @ 356edb8c size=100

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
    g_variant_get(iVar2,&DAT_35701164,param_2,param_3);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_get_application_mode_sync @ 356edbf4 size=152

bool node_state_consumer_call_get_application_mode_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_357010b0);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"GetApplicationMode",uVar2,0,0xffffffff,param_4,param_5);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35701164,param_2,param_3);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_register_shutdown_client @ 356edc98 size=140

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



//==== node_state_consumer_call_register_shutdown_client_finish @ 356edd2c size=92

bool node_state_consumer_call_register_shutdown_client_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_register_shutdown_client_sync @ 356edd8c size=172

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
    g_variant_get(iVar3,&DAT_35700fc0,param_6);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_un_register_shutdown_client @ 356ede44 size=132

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



//==== node_state_consumer_call_un_register_shutdown_client_finish @ 356eded0 size=92

bool node_state_consumer_call_un_register_shutdown_client_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_un_register_shutdown_client_sync @ 356edf30 size=164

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
    g_variant_get(iVar3,&DAT_35700fc0,param_5);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_register_session @ 356edfe0 size=140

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



//==== node_state_consumer_call_register_session_finish @ 356ee074 size=92

bool node_state_consumer_call_register_session_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_register_session_sync @ 356ee0d4 size=172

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
    g_variant_get(iVar3,&DAT_35700fc0,param_6);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_un_register_session @ 356ee18c size=132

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



//==== node_state_consumer_call_un_register_session_finish @ 356ee218 size=92

bool node_state_consumer_call_un_register_session_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_un_register_session_sync @ 356ee278 size=164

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
    g_variant_get(iVar3,&DAT_35700fc0,param_5);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_get_app_health_count @ 356ee328 size=108

void node_state_consumer_call_get_app_health_count
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_357010b0);
  g_dbus_proxy_call(uVar1,"GetAppHealthCount",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== node_state_consumer_call_get_app_health_count_finish @ 356ee39c size=92

bool node_state_consumer_call_get_app_health_count_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35701824,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_get_app_health_count_sync @ 356ee3fc size=144

bool node_state_consumer_call_get_app_health_count_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_357010b0);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"GetAppHealthCount",uVar2,0,0xffffffff,param_3,param_4);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35701824,param_2);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_get_interface_version @ 356ee498 size=108

void node_state_consumer_call_get_interface_version
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_357010b0);
  g_dbus_proxy_call(uVar1,"GetInterfaceVersion",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== node_state_consumer_call_get_interface_version_finish @ 356ee50c size=92

bool node_state_consumer_call_get_interface_version_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35701824,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_get_interface_version_sync @ 356ee56c size=144

bool node_state_consumer_call_get_interface_version_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_357010b0);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"GetInterfaceVersion",uVar2,0,0xffffffff,param_3,param_4);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35701824,param_2);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_call_lifecycle_request_complete @ 356ee608 size=124

void node_state_consumer_call_lifecycle_request_complete
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_35700fec,param_2,param_3);
  g_dbus_proxy_call(uVar1,"LifecycleRequestComplete",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== node_state_consumer_call_lifecycle_request_complete_finish @ 356ee68c size=92

bool node_state_consumer_call_lifecycle_request_complete_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_consumer_call_lifecycle_request_complete_sync @ 356ee6ec size=160

bool node_state_consumer_call_lifecycle_request_complete_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_35700fec,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync
                    (uVar1,"LifecycleRequestComplete",uVar2,0,0xffffffff,param_5,param_6);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35700fc0,param_4);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_consumer_complete_get_node_state @ 356ee798 size=44

void node_state_consumer_complete_get_node_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35701164,param_3,param_4);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_set_session_state @ 356ee7c8 size=40

void node_state_consumer_complete_set_session_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_get_session_state @ 356ee7f4 size=44

void node_state_consumer_complete_get_session_state
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35701164,param_3,param_4);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_get_application_mode @ 356ee824 size=44

void node_state_consumer_complete_get_application_mode
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35701164,param_3,param_4);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_register_shutdown_client @ 356ee854 size=40

void node_state_consumer_complete_register_shutdown_client
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_un_register_shutdown_client @ 356ee880 size=40

void node_state_consumer_complete_un_register_shutdown_client
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_register_session @ 356ee8ac size=40

void node_state_consumer_complete_register_session
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_un_register_session @ 356ee8d8 size=40

void node_state_consumer_complete_un_register_session
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_get_app_health_count @ 356ee904 size=40

void node_state_consumer_complete_get_app_health_count
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35701824,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_get_interface_version @ 356ee930 size=40

void node_state_consumer_complete_get_interface_version
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35701824,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_complete_lifecycle_request_complete @ 356ee95c size=40

void node_state_consumer_complete_lifecycle_request_complete
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_consumer_proxy_get_type @ 356ee988 size=196

int node_state_consumer_proxy_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined1 *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_3570ebcc;
  if (DAT_3570ebcc == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebcc);
    if (iVar1 != 0) {
      uVar2 = g_dbus_proxy_get_type();
      uVar3 = g_intern_static_string("NodeStateConsumerProxy");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_356ed154,0x14,FUN_356eebe4,0);
      local_1c = &LAB_356ec488;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = node_state_consumer_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_3570ebcc,uVar2);
    }
  }
  return DAT_3570ebcc;
}



//==== FUN_356eea64 @ 356eea64 size=92

undefined4 FUN_356eea64(undefined4 param_1)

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



//==== FUN_356eeac4 @ 356eeac4 size=92

undefined4 FUN_356eeac4(undefined4 param_1)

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



//==== FUN_356eeb24 @ 356eeb24 size=92

undefined4 FUN_356eeb24(undefined4 param_1)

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



//==== FUN_356eeb84 @ 356eeb84 size=92

undefined4 FUN_356eeb84(undefined4 param_1)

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



//==== FUN_356eebe4 @ 356eebe4 size=68

void FUN_356eebe4(int param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = node_state_consumer_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = node_state_consumer_interface_info();
  g_dbus_proxy_set_interface_info(uVar1,uVar2);
  return;
}



//==== FUN_356eec28 @ 356eec28 size=324

void FUN_356eec28(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_28;
  undefined4 local_24;
  
  uVar1 = node_state_consumer_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_24);
  while (iVar3 = g_variant_iter_next(local_24,"{&sv}",&local_28,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570de20,local_28);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_28);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_24);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570de20);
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



//==== FUN_356eed7c @ 356eed7c size=68

void FUN_356eed7c(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_3570ebc0,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== node_state_consumer_proxy_new @ 356eedc4 size=156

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



//==== node_state_consumer_proxy_new_finish @ 356eee78 size=96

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



//==== node_state_consumer_proxy_new_sync @ 356eeed8 size=176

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



//==== node_state_consumer_proxy_new_for_bus @ 356eefa0 size=156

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



//==== node_state_consumer_proxy_new_for_bus_finish @ 356ef054 size=96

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



//==== node_state_consumer_proxy_new_for_bus_sync @ 356ef0b4 size=176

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



//==== node_state_consumer_skeleton_get_type @ 356ef17c size=196

int node_state_consumer_skeleton_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined1 *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_3570ebd0;
  if (DAT_3570ebd0 == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebd0);
    if (iVar1 != 0) {
      uVar2 = g_dbus_interface_skeleton_get_type();
      uVar3 = g_intern_static_string("NodeStateConsumerSkeleton");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0x98,FUN_356ed200,0x14,FUN_356ef6ec,0);
      local_1c = &LAB_356ec4dc;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = node_state_consumer_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_3570ebd0,uVar2);
    }
  }
  return DAT_3570ebd0;
}



//==== FUN_356ef258 @ 356ef258 size=152

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356ef258(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa078f8)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  uVar1 = g_value_get_int(*(int *)(**(int **)(iVar2 + 0x10) + 4) + 0x48);
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa07900)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  return uVar1;
}



//==== FUN_356ef2fc @ 356ef2fc size=152

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356ef2fc(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa078f8)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  uVar1 = g_value_get_int(*(int *)(**(int **)(iVar2 + 0x10) + 4) + 0x30);
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa07900)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  return uVar1;
}



//==== FUN_356ef3a0 @ 356ef3a0 size=152

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356ef3a0(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa078f8)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  uVar1 = g_value_get_int(*(int *)(**(int **)(iVar2 + 0x10) + 4) + 0x18);
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa07900)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  return uVar1;
}



//==== FUN_356ef444 @ 356ef444 size=148

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356ef444(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa078f8)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  uVar1 = g_value_get_int(*(undefined4 *)(**(int **)(iVar2 + 0x10) + 4));
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa07900)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  return uVar1;
}



//==== FUN_356ef4e4 @ 356ef4e4 size=172

void FUN_356ef4e4(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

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



//==== FUN_356ef59c @ 356ef59c size=156

void FUN_356ef59c(undefined4 param_1,undefined4 param_2)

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
    uVar2 = g_variant_new(&DAT_35700fc0,param_2);
    g_dbus_connection_emit_signal
              (iVar3,0,uVar1,"org.genivi.NodeStateManager.Consumer","NodeApplicationMode",uVar2,0);
  }
  return;
}



//==== FUN_356ef644 @ 356ef644 size=156

void FUN_356ef644(undefined4 param_1,undefined4 param_2)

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
    uVar2 = g_variant_new(&DAT_35700fc0,param_2);
    g_dbus_connection_emit_signal
              (iVar3,0,uVar1,"org.genivi.NodeStateManager.Consumer","NodeState",uVar2,0);
  }
  return;
}



//==== FUN_356ef6ec @ 356ef6ec size=272

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356ef6ec(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 *puVar3;
  int iVar4;
  undefined4 *puVar5;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*_DAT_6aa078f4)();
  iVar4 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar2 + 0x10) = uVar1;
  uVar1 = g_main_context_get_thread_default();
  puVar3 = *(undefined4 **)(param_1 + 0x10);
  *(undefined4 *)(iVar4 + 0xc) = uVar1;
  if (puVar3[3] != 0) {
    g_main_context_ref();
    puVar3 = *(undefined4 **)(param_1 + 0x10);
  }
  uVar1 = g_value_array_new(4);
  puVar5 = *(undefined4 **)(param_1 + 0x10);
  *puVar3 = uVar1;
  g_value_array_append(*puVar5,0);
  g_value_init(*(undefined4 *)(**(int **)(param_1 + 0x10) + 4),0x18);
  g_value_array_append(**(undefined4 **)(param_1 + 0x10),0);
  g_value_init(*(int *)(**(int **)(param_1 + 0x10) + 4) + 0x18);
  g_value_array_append(**(undefined4 **)(param_1 + 0x10),0);
  g_value_init(*(int *)(**(int **)(param_1 + 0x10) + 4) + 0x30,0x18);
  g_value_array_append(**(undefined4 **)(param_1 + 0x10),0);
  g_value_init(*(int *)(**(int **)(param_1 + 0x10) + 4) + 0x48,0x18);
  return;
}



//==== FUN_356ef804 @ 356ef804 size=280

char * FUN_356ef804(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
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
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570de20,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x11d0c;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"generated/NodeStateConsumer.c",0xe69,
               "_node_state_consumer_skeleton_handle_set_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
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
      return (char *)0x1;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_356ef930 @ 356ef930 size=276

char * FUN_356ef930(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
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
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570de20,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x11be4;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"generated/NodeStateConsumer.c",0xe47,
               "_node_state_consumer_skeleton_handle_get_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
    if (iVar4 != 0) {
      g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
      uVar1 = g_type_check_instance_cast(puVar2,0x50);
      g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
      uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
      pcVar5 = (char *)g_dbus_gvalue_to_gvariant(&local_30,uVar1);
      g_value_unset(&local_30);
      return pcVar5;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_356efa58 @ 356efa58 size=612

/* WARNING: Control flow encountered bad instruction data */

void FUN_356efa58(void)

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
    g_assertion_message_expr
              (0,"generated/NodeStateConsumer.c",0xe0c,
               "_node_state_consumer_skeleton_handle_method_call","info != NULL");
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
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



//==== FUN_356eff38 @ 356eff38 size=764

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356eff38(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int *piVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  undefined4 *puVar9;
  int *piVar10;
  bool bVar11;
  undefined1 auStack_a8 [64];
  undefined1 auStack_68 [80];
  undefined4 local_18;
  
  local_18 = param_4;
  uVar5 = node_state_consumer_skeleton_get_type();
  iVar6 = g_type_check_instance_cast(param_1,uVar5);
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa078f8)(*(undefined4 *)(*(int *)(iVar6 + 0x10) + 0x10));
  }
  iVar7 = *(int *)(iVar6 + 0x10);
  bVar11 = *(int *)(iVar7 + 8) == 0;
  if (!bVar11) {
    g_source_destroy();
    iVar7 = *(int *)(iVar6 + 0x10);
    *(undefined4 *)(iVar7 + 8) = 0;
  }
  if (_DAT_6aa07d3c == 0) {
    if (bVar11) {
      return 0;
    }
  }
  else {
    uVar5 = (*_DAT_6aa07900)(*(undefined4 *)(iVar7 + 0x10));
    if (bVar11) {
      return uVar5;
    }
  }
  uVar5 = node_state_consumer_skeleton_get_type();
  iVar6 = g_type_check_instance_cast(iVar6,uVar5);
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa078f8)(*(undefined4 *)(*(int *)(iVar6 + 0x10) + 0x10));
  }
  uVar5 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_a8,uVar5);
  uVar5 = g_variant_type_checked_(&DAT_357018c8);
  g_variant_builder_init(auStack_68,uVar5);
  piVar1 = *(int **)(iVar6 + 0x10);
  puVar9 = (undefined4 *)piVar1[1];
  if (puVar9 != (undefined4 *)0x0) {
    iVar7 = 0;
    while( true ) {
      piVar10 = (int *)*puVar9;
      iVar8 = *(int *)(*piVar1 + 4) + piVar10[1] * 0x18 + -0x18;
      iVar2 = FUN_356ecbe4(iVar8,piVar10 + 2);
      if (iVar2 == 0) {
        iVar7 = iVar7 + 1;
        uVar5 = g_variant_type_checked_(*(undefined4 *)(*piVar10 + 8));
        uVar5 = g_dbus_gvalue_to_gvariant(iVar8,uVar5);
        g_variant_builder_add(auStack_a8,&DAT_357018cc,*(undefined4 *)(*piVar10 + 4),uVar5);
        g_variant_unref(uVar5);
        puVar9 = (undefined4 *)puVar9[1];
      }
      else {
        puVar9 = (undefined4 *)puVar9[1];
      }
      if (puVar9 == (undefined4 *)0x0) break;
      piVar1 = *(int **)(iVar6 + 0x10);
    }
    if (iVar7 != 0) {
      uVar5 = g_dbus_interface_skeleton_get_type();
      g_type_check_instance_cast(iVar6,uVar5);
      uVar3 = g_dbus_interface_skeleton_get_connection();
      g_type_check_instance_cast(iVar6,uVar5);
      uVar5 = g_dbus_interface_skeleton_get_object_path();
      uVar4 = g_variant_new("(sa{sv}as)","org.genivi.NodeStateManager.Consumer",auStack_a8,
                            auStack_68);
      g_dbus_connection_emit_signal
                (uVar3,0,uVar5,"org.freedesktop.DBus.Properties","PropertiesChanged",uVar4,0);
      goto LAB_356efe78;
    }
  }
  g_variant_builder_clear(auStack_a8);
  g_variant_builder_clear(auStack_68);
LAB_356efe78:
  g_list_foreach(*(undefined4 *)(*(int *)(iVar6 + 0x10) + 4),&LAB_356eca4c,0);
  g_list_free(*(undefined4 *)(*(int *)(iVar6 + 0x10) + 4));
  iVar7 = _DAT_6aa07d3c;
  iVar6 = *(int *)(iVar6 + 0x10);
  *(undefined4 *)(iVar6 + 4) = 0;
  *(undefined4 *)(iVar6 + 8) = 0;
  if (iVar7 != 0) {
    (*_DAT_6aa07900)(*(undefined4 *)(iVar6 + 0x10));
  }
  return 0;
}



//==== FUN_356f0000 @ 356f0000 size=276

void FUN_356f0000(undefined4 param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  undefined *puVar6;
  undefined1 auStack_68 [68];
  
  uVar1 = node_state_consumer_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_68,uVar2);
  iVar5 = 0x3570de3c;
  puVar6 = &DAT_3570de0c;
  do {
    if ((*(uint *)(iVar5 + 0xc) & 1) == 0) {
LAB_356f0068:
      iVar5 = *(int *)(puVar6 + 4);
    }
    else {
      uVar2 = g_dbus_interface_skeleton_get_type();
      g_type_check_instance_cast(uVar1,uVar2);
      uVar3 = g_dbus_interface_skeleton_get_connection();
      g_type_check_instance_cast(uVar1,uVar2);
      uVar2 = g_dbus_interface_skeleton_get_object_path();
      iVar4 = FUN_356ef930(uVar3,0,uVar2,"org.genivi.NodeStateManager.Consumer",
                           *(undefined4 *)(iVar5 + 4),0,uVar1);
      if (iVar4 == 0) goto LAB_356f0068;
      g_variant_take_ref();
      g_variant_builder_add(auStack_68,&DAT_357018cc,*(undefined4 *)(iVar5 + 4),iVar4);
      g_variant_unref(iVar4);
      iVar5 = *(int *)(puVar6 + 4);
    }
    puVar6 = puVar6 + 4;
    if (iVar5 == 0) {
      g_variant_builder_end(auStack_68);
      return;
    }
  } while( true );
}



//==== FUN_356f0124 @ 356f0124 size=252

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356f0124(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa078f8)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar4 = *(int *)(iVar2 + 0x10);
  if ((*(int *)(iVar4 + 4) != 0) && (*(int *)(iVar4 + 8) == 0)) {
    uVar1 = g_idle_source_new();
    iVar3 = *(int *)(iVar2 + 0x10);
    *(undefined4 *)(iVar4 + 8) = uVar1;
    g_source_set_priority(*(undefined4 *)(iVar3 + 8),0);
    uVar5 = *(undefined4 *)(*(int *)(iVar2 + 0x10) + 8);
    uVar1 = g_object_ref(iVar2);
    g_source_set_callback(uVar5,0x356efccc,uVar1,(undefined *)0x6aa5de74);
    g_source_attach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 8),
                    *(undefined4 *)(*(int *)(iVar2 + 0x10) + 0xc));
    g_source_unref(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 8));
  }
  if (_DAT_6aa07d3c == 0) {
    return;
  }
  (*_DAT_6aa07900)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  return;
}



//==== FUN_356f0234 @ 356f0234 size=512

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356f0234(undefined4 param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 *puVar4;
  undefined4 uVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  char *pcVar9;
  int *piVar10;
  int iVar11;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  if (param_2 - 1U < 4) {
    pcVar9 = &DAT_6aa07d3c;
    if (_DAT_6aa07d3c == 0) goto LAB_356f0288;
  }
  else {
    pcVar9 = "node_state_consumer_proxy_set_property";
    g_assertion_message_expr
              (0,"generated/NodeStateConsumer.c",0xf78,"node_state_consumer_skeleton_set_property",
               "prop_id != 0 && prop_id - 1 < 4");
  }
  (*_DAT_6aa078f8)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
LAB_356f0288:
  g_object_freeze_notify(param_1);
  iVar7 = param_2 * 0x18 + -0x18;
  iVar3 = FUN_356ecbe4(param_3,*(int *)(**(int **)(iVar2 + 0x10) + 4) + iVar7);
  if (iVar3 == 0) {
    uVar1 = g_dbus_interface_skeleton_get_type();
    g_type_check_instance_cast(iVar2,uVar1);
    iVar3 = g_dbus_interface_skeleton_get_connection();
    piVar10 = *(int **)(iVar2 + 0x10);
    if (iVar3 == 0) {
      iVar3 = *(int *)(*piVar10 + 4) + iVar7;
    }
    else {
      iVar11 = *(int *)(*piVar10 + 4);
      iVar8 = *(int *)(&DAT_3570de0c + (param_2 - 1U) * 4);
      iVar3 = iVar11 + iVar7;
      for (puVar4 = (undefined4 *)piVar10[1]; puVar4 != (undefined4 *)0x0;
          puVar4 = (undefined4 *)puVar4[1]) {
        if (iVar8 == *(int *)*puVar4) goto LAB_356f03e8;
      }
      piVar10 = (int *)g_malloc0(0x20);
      iVar6 = *(int *)(iVar2 + 0x10);
      piVar10[1] = param_2;
      *piVar10 = iVar8;
      uVar1 = g_list_prepend(*(undefined4 *)(iVar6 + 4),piVar10);
      uVar5 = *(undefined4 *)(iVar11 + iVar7);
      *(undefined4 *)(iVar6 + 4) = uVar1;
      g_value_init(piVar10 + 2,uVar5);
      g_value_copy(iVar3,piVar10 + 2);
      iVar3 = *(int *)(**(int **)(iVar2 + 0x10) + 4) + iVar7;
    }
LAB_356f03e8:
    g_value_copy(param_3,iVar3);
    g_object_notify_by_pspec(param_1,param_4);
  }
  if (*(int *)pcVar9 != 0) {
    (*_DAT_6aa07900)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  g_object_thaw_notify(param_1);
  return;
}



//==== FUN_356f0450 @ 356f0450 size=232

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356f0450(undefined4 param_1,int param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  undefined **ppuVar3;
  char *pcVar4;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  ppuVar3 = &__DT_PLTGOT;
  if (param_2 - 1U < 4) {
    pcVar4 = &DAT_6aa07d3c;
    if (_DAT_6aa07d3c == 0) goto LAB_356f04a0;
  }
  else {
    ppuVar3 = (undefined **)0x110e4;
    pcVar4 = "prop_id != 0 && prop_id - 1 < 4";
    g_assertion_message_expr
              (0,"generated/NodeStateConsumer.c",0xf0c,"node_state_consumer_skeleton_get_property",
               "prop_id != 0 && prop_id - 1 < 4");
  }
  (**(code **)(ppuVar3[0x11b] + 4))(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
LAB_356f04a0:
  g_value_copy(*(int *)(**(int **)(iVar2 + 0x10) + 4) + param_2 * 0x18 + -0x18,param_3);
  if (*(int *)pcVar4 != 0) {
    (**(code **)(ppuVar3[0x11b] + 0xc))(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  return;
}



//==== FUN_356f0550 @ 356f0550 size=204

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356f0550(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = node_state_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_value_array_free(**(undefined4 **)(iVar2 + 0x10));
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),&LAB_356eca4c,0);
  g_list_free(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4));
  iVar3 = *(int *)(iVar2 + 0x10);
  if (*(int *)(iVar3 + 8) != 0) {
    g_source_destroy();
    iVar3 = *(int *)(iVar2 + 0x10);
  }
  if (*(int *)(iVar3 + 0xc) != 0) {
    g_main_context_unref();
  }
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa07904)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_3570ebc4,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== node_state_consumer_skeleton_new @ 356f0630 size=40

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



//==== FUN_356f067c @ 356f067c size=120

void FUN_356f067c(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-lifecycle-request",*param_1,2,8,(undefined *)0x6aa6f95c,0,
               (undefined *)0x6aa5c4dc,0x14,3,uVar1,0x1c,0x1c);
  return;
}



//==== FUN_356f0704 @ 356f0704 size=128

void FUN_356f0704(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_3570ebd4 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_356f0e78;
  *(undefined **)(iVar1 + 0x10) = &DAT_356f0658;
  *(undefined **)(iVar1 + 0xc) = &DAT_356f065c;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined **)(iVar1 + 0x48) = &DAT_356f0914;
  *(code **)(iVar1 + 0x44) = FUN_356f0d24;
  return;
}



//==== FUN_356f07b8 @ 356f07b8 size=128

void FUN_356f07b8(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_3570ebd8 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_356f18cc;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_356f0864;
  *(code **)(iVar1 + 0x4c) = FUN_356f1884;
  *(undefined **)(iVar1 + 0x50) = &DAT_356f0674;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_356f0664;
  return;
}



//==== node_state_life_cycle_consumer_interface_info @ 356f0850 size=16

undefined * node_state_life_cycle_consumer_interface_info(void)

{
  return &DAT_3570e4b4;
}



//==== node_state_life_cycle_consumer_override_properties @ 356f0868 size=8

int node_state_life_cycle_consumer_override_properties(undefined4 param_1,int param_2)

{
  return param_2 + -1;
}



//==== node_state_life_cycle_consumer_get_type @ 356f0870 size=148

int node_state_life_cycle_consumer_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if (DAT_3570ebdc == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebdc);
    if (iVar1 != 0) {
      uVar2 = g_intern_static_string("NodeStateLifeCycleConsumer");
      uVar2 = g_type_register_static_simple(8,uVar2,0xc,FUN_356f067c,0,0,0);
      g_type_interface_add_prerequisite(uVar2,0x50);
      g_once_init_leave(&DAT_3570ebdc,uVar2);
    }
  }
  return DAT_3570ebdc;
}



//==== node_state_life_cycle_consumer_call_lifecycle_request @ 356f0a48 size=124

void node_state_life_cycle_consumer_call_lifecycle_request
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_35701a80,param_2,param_3);
  g_dbus_proxy_call(uVar1,"LifecycleRequest",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== node_state_life_cycle_consumer_call_lifecycle_request_finish @ 356f0acc size=92

bool node_state_life_cycle_consumer_call_lifecycle_request_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_35700fc0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== node_state_life_cycle_consumer_call_lifecycle_request_sync @ 356f0b2c size=160

bool node_state_life_cycle_consumer_call_lifecycle_request_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_35701a80,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"LifecycleRequest",uVar2,0,0xffffffff,param_5,param_6);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_35700fc0,param_4);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== node_state_life_cycle_consumer_complete_lifecycle_request @ 356f0bd8 size=40

void node_state_life_cycle_consumer_complete_lifecycle_request
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_35700fc0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== node_state_life_cycle_consumer_proxy_get_type @ 356f0c04 size=196

int node_state_life_cycle_consumer_proxy_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_3570ebe0;
  if (DAT_3570ebe0 == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebe0);
    if (iVar1 != 0) {
      uVar2 = g_dbus_proxy_get_type();
      uVar3 = g_intern_static_string("NodeStateLifeCycleConsumerProxy");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_356f0704,0x14,FUN_356f0ce0,0);
      local_1c = &DAT_356f0660;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = node_state_life_cycle_consumer_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_3570ebe0,uVar2);
    }
  }
  return DAT_3570ebe0;
}



//==== FUN_356f0ce0 @ 356f0ce0 size=68

void FUN_356f0ce0(int param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = node_state_life_cycle_consumer_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = node_state_life_cycle_consumer_interface_info();
  g_dbus_proxy_set_interface_info(uVar1,uVar2);
  return;
}



//==== FUN_356f0d24 @ 356f0d24 size=324

void FUN_356f0d24(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_28;
  undefined4 local_24;
  
  uVar1 = node_state_life_cycle_consumer_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_24);
  while (iVar3 = g_variant_iter_next(local_24,"{&sv}",&local_28,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570e4b4,local_28);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_28);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_24);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570e4b4);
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



//==== FUN_356f0e78 @ 356f0e78 size=68

void FUN_356f0e78(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = node_state_life_cycle_consumer_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_3570ebd4,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== node_state_life_cycle_consumer_proxy_new @ 356f0ec0 size=156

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



//==== node_state_life_cycle_consumer_proxy_new_finish @ 356f0f74 size=96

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



//==== node_state_life_cycle_consumer_proxy_new_sync @ 356f0fd4 size=176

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



//==== node_state_life_cycle_consumer_proxy_new_for_bus @ 356f109c size=156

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



//==== node_state_life_cycle_consumer_proxy_new_for_bus_finish @ 356f1150 size=96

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



//==== node_state_life_cycle_consumer_proxy_new_for_bus_sync @ 356f11b0 size=176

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



//==== node_state_life_cycle_consumer_skeleton_get_type @ 356f1278 size=196

int node_state_life_cycle_consumer_skeleton_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_3570ebe4;
  if (DAT_3570ebe4 == 0) {
    iVar1 = g_once_init_enter(&DAT_3570ebe4);
    if (iVar1 != 0) {
      uVar2 = g_dbus_interface_skeleton_get_type();
      uVar3 = g_intern_static_string("NodeStateLifeCycleConsumerSkeleton");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0x98,FUN_356f07b8,0x14,FUN_356f1354,0);
      local_1c = &DAT_356f0678;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = node_state_life_cycle_consumer_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_3570ebe4,uVar2);
    }
  }
  return DAT_3570ebe4;
}



//==== FUN_356f1354 @ 356f1354 size=100

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356f1354(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = node_state_life_cycle_consumer_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*_DAT_6aa078f4)();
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



//==== FUN_356f13c0 @ 356f13c0 size=276

char * FUN_356f13c0(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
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
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570e4b4,in_stack_00000000);
  if (iVar3 == 0) {
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"generated/NodeStateLifecycleConsumer.c",0x395,
               "_node_state_life_cycle_consumer_skeleton_handle_set_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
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
      return (char *)0x1;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_356f14e8 @ 356f14e8 size=276

char * FUN_356f14e8(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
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
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_3570e4b4,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x10510;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"generated/NodeStateLifecycleConsumer.c",0x373,
               "_node_state_life_cycle_consumer_skeleton_handle_get_property","info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
    if (iVar4 != 0) {
      g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
      uVar1 = g_type_check_instance_cast(puVar2,0x50);
      g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
      uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
      pcVar5 = (char *)g_dbus_gvalue_to_gvariant(&local_30,uVar1);
      g_value_unset(&local_30);
      return pcVar5;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_356f1884 @ 356f1884 size=68

void FUN_356f1884(undefined4 param_1)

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



//==== FUN_356f18cc @ 356f18cc size=192

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356f18cc(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = node_state_life_cycle_consumer_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),&LAB_356f079c,0);
  g_list_free(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4));
  iVar3 = *(int *)(iVar2 + 0x10);
  if (*(int *)(iVar3 + 8) != 0) {
    g_source_destroy();
    iVar3 = *(int *)(iVar2 + 0x10);
  }
  if (*(int *)(iVar3 + 0xc) != 0) {
    g_main_context_unref();
  }
  if (_DAT_6aa07d3c != 0) {
    (*_DAT_6aa07904)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_3570ebd8,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== node_state_life_cycle_consumer_skeleton_new @ 356f19a0 size=40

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



//==== persComDbOpen @ 356f19c8 size=56

/* WARNING: Removing unreachable block (ram,0x356f5780) */
/* WARNING: Removing unreachable block (ram,0x356f54c0) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persComDbOpen(char *param_1,uint param_2)

{
  bool bVar1;
  bool bVar2;
  size_t sVar3;
  int iVar4;
  undefined1 *puVar5;
  int iVar6;
  char *pcVar7;
  size_t sVar8;
  uint uVar9;
  undefined1 *puVar10;
  FILE *__stream;
  int *piVar11;
  char *pcVar12;
  undefined4 uVar13;
  undefined1 *puVar14;
  char *__s;
  undefined *puVar15;
  char **ppcStack_a5c;
  char *pcStack_a50;
  char acStack_a4c [268];
  char cStack_940;
  char acStack_93f [7];
  char acStack_938 [4];
  char acStack_934 [4];
  char acStack_930 [4];
  undefined2 uStack_92c;
  undefined1 uStack_92a;
  undefined1 auStack_840 [2084];
  
  if ((param_1 == (char *)0x0) || (sVar3 = strlen(param_1), 0xfe < sVar3)) {
    return -0x140001;
  }
  iVar4 = FUN_356f1db0();
  if (iVar4 == 0) {
    bVar2 = false;
LAB_356f527c:
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
      iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"pers_lldb_open");
        dlt_user_log_write_string(auStack_840,":");
        dlt_user_log_write_string(auStack_840,"<<");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840,&DAT_35702324);
        dlt_user_log_write_string(auStack_840,&DAT_357025ac);
        if (param_2 == 1) {
          dlt_user_log_write_string(auStack_840,&DAT_357025b4);
        }
        else {
          dlt_user_log_write_string(auStack_840,&DAT_357025bc);
        }
        dlt_user_log_write_string(auStack_840," ... ");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    if (bVar2) goto LAB_356f558c;
LAB_356f529c:
    iVar4 = -0x14ffff;
LAB_356f52a8:
    if (_DAT_6ae1fdd8 == (char *)0x0) {
LAB_356f5518:
      if (!bVar2) {
        return iVar4;
      }
      if (iVar4 < 0) goto LAB_356f57c8;
    }
    else {
      if (iVar4 < 0) {
LAB_356f542c:
        if (*_DAT_6ae1fdd8 < '\x02') {
          if (!bVar2) {
            return iVar4;
          }
          goto LAB_356f57c8;
        }
        uVar13 = 2;
LAB_356f543c:
        iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,uVar13);
        if (0 < iVar6) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"pers_lldb_open");
          dlt_user_log_write_string(auStack_840,":");
          dlt_user_log_write_string(auStack_840,"<<");
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,&DAT_35702324);
          dlt_user_log_write_string(auStack_840,&DAT_357025ac);
          if (param_2 == 1) {
            dlt_user_log_write_string(auStack_840,&DAT_357025b4);
          }
          else {
            dlt_user_log_write_string(auStack_840,&DAT_357025bc);
          }
          dlt_user_log_write_string(auStack_840,"retval=<");
          dlt_user_log_write_int(auStack_840,iVar4);
          dlt_user_log_write_string(auStack_840,">");
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_356f5518;
      }
      if ('\x04' < *_DAT_6ae1fdd8) {
        uVar13 = 5;
        goto LAB_356f543c;
      }
      if (!bVar2) {
        return iVar4;
      }
    }
    DAT_3570fd44 = DAT_3570fd44 + 1;
  }
  else {
    if (DAT_3570fd44 != 0) {
      bVar2 = true;
      goto LAB_356f527c;
    }
    dlt_register_context((undefined *)0x6ae1fdd0,&DAT_3570255c,"PersCommonLLDB");
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x03' < *_DAT_6ae1fdd8)) {
      iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,4);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"pers_lldb_open");
        dlt_user_log_write_string(auStack_840,":");
        dlt_user_log_write_string(auStack_840,"register context PersCommonLLDB ContextID=lldb");
        dlt_user_log_write_finish(auStack_840);
      }
      bVar2 = true;
      goto LAB_356f527c;
    }
    bVar2 = true;
LAB_356f558c:
    pcVar7 = strrchr(param_1,0x2f);
    if (pcVar7 == (char *)0x0) {
      if (_DAT_6ae1fdd8 != (char *)0x0) {
        if ('\x01' < *_DAT_6ae1fdd8) {
          iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            dlt_user_log_write_string(auStack_840,"lldb_help_GetFolderPath");
            dlt_user_log_write_string(auStack_840," No occurence of \'/\' in <<");
            dlt_user_log_write_string(auStack_840,param_1);
            dlt_user_log_write_string(auStack_840,">>");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_356f5660;
      }
LAB_356f56ec:
      iVar4 = -0x14ffff;
      goto LAB_356f52a8;
    }
    sVar3 = strlen(param_1);
    sVar8 = strlen(pcVar7);
    sVar8 = (sVar3 + 1) - sVar8;
    if (0xfe < (int)sVar8) {
      if (_DAT_6ae1fdd8 == (char *)0x0) goto LAB_356f56ec;
      if ('\x01' < *_DAT_6ae1fdd8) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_help_GetFolderPath");
          dlt_user_log_write_string(auStack_840,": PERS_COM_ERR_BUFFER_TOO_SMALL: ");
          dlt_user_log_write_int(auStack_840,sVar8 + 1);
          dlt_user_log_write_string(auStack_840," vs available ");
          dlt_user_log_write_int(auStack_840,0xff);
          dlt_user_log_write_finish(auStack_840);
        }
      }
LAB_356f5660:
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"pers_lldb_open");
          dlt_user_log_write_string(auStack_840,":ERROR <");
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"> is invalid pathname");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356f56ec;
    }
    memcpy(&cStack_940,param_1,sVar8);
    acStack_93f[sVar8 - 1] = '\0';
    if ((int)sVar8 < -1) goto LAB_356f5660;
    iVar4 = FUN_356f1eb0(&cStack_940,1);
    if (iVar4 == 0) {
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"pers_lldb_open");
          dlt_user_log_write_string(auStack_840,":ERROR <");
          dlt_user_log_write_string(auStack_840,&cStack_940);
          dlt_user_log_write_string(auStack_840,"> not found");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356f56ec;
    }
    uVar9 = FUN_356f1eb0(param_1,0);
    if (((uVar9 | param_2) & 0xff) == 0) {
      iVar4 = -0x140003;
      goto LAB_356f52a8;
    }
    if (uVar9 != 0) {
      pcStack_a50 = (char *)0x694c5153;
      builtin_strncpy(acStack_a4c,"te format 3",0xc);
      __stream = fopen(param_1,"rb");
      if (__stream == (FILE *)0x0) {
        snprintf(&cStack_940,0x100,"fopen(<%s>, rb)",param_1);
      }
      else {
        pcVar7 = acStack_a4c + 0xc;
        sVar3 = fread(pcVar7,1,0x10,__stream);
        if ((int)sVar3 < 0) {
          snprintf(&cStack_940,0x100,"fread err=<%d>");
LAB_356f5b00:
          iVar4 = -0x14ffff;
          bVar1 = false;
        }
        else {
          if (sVar3 < 0x10) {
            if (sVar3 == 0) {
              pcVar7 = "null";
            }
            snprintf(&cStack_940,0x100,"unknown DB type iBytesRead=<%d> -> <%s>",sVar3,pcVar7);
            goto LAB_356f5b00;
          }
          iVar4 = strncmp(pcVar7,(char *)&pcStack_a50,0x10);
          if (iVar4 == 0) {
            iVar4 = 0;
            bVar1 = true;
          }
          else {
            snprintf(&cStack_940,0x100,"unknown DB type <%s> iBytesRead=<%d>",pcVar7,sVar3);
            iVar4 = -0x14ffff;
            bVar1 = false;
          }
        }
        fclose(__stream);
        if (iVar4 == 0) {
          if (!bVar1) goto LAB_356f529c;
          goto LAB_356f58dc;
        }
      }
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_help_GetDbTypeOfFile");
          dlt_user_log_write_string(auStack_840,":ERROR :");
          dlt_user_log_write_string(auStack_840,&cStack_940);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356f56ec;
    }
LAB_356f58dc:
    iVar4 = 0;
    iVar6 = 0;
    do {
      pcVar7 = &DAT_3570ebe8 + iVar4;
      iVar4 = iVar4 + 0x114;
      if (*pcVar7 == '\0') {
        puVar10 = &DAT_3570ebe8 + iVar6 * 0x114;
        *(int *)(iVar6 * 0x114 + 0x3570ebec) = iVar6;
        goto LAB_356f5b3c;
      }
      iVar6 = iVar6 + 1;
    } while (iVar6 != 0x10);
    puVar10 = malloc(0x118);
    pcVar7 = _DAT_6ae1fdd8;
    if (puVar10 == (undefined1 *)0x0) {
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_handles_FindAvailableHandle");
          dlt_user_log_write_string(auStack_840,":");
          dlt_user_log_write_string(auStack_840,"malloc failed");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      puVar10 = (undefined1 *)0x0;
      pcVar7 = _DAT_6ae1fdd8;
LAB_356f59a4:
      if (pcVar7 == (char *)0x0) goto LAB_356f5310;
      if (puVar10 == (undefined1 *)0x0) {
        if ('\x01' < *pcVar7) goto LAB_356f59c4;
        goto LAB_356f5f7c;
      }
LAB_356f59b4:
      if ('\x04' < *pcVar7) {
LAB_356f59c4:
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_handles_FindAvailableHandle");
          dlt_user_log_write_string(auStack_840,":");
          if (puVar10 == (undefined1 *)0x0) {
            dlt_user_log_write_string(auStack_840,"ERROR can\'t find available handler <");
            dlt_user_log_write_int(auStack_840,0xffffffff);
            dlt_user_log_write_string(auStack_840,">");
            pcVar7 = "";
          }
          else {
            dlt_user_log_write_string(auStack_840,"Found availble handler <");
            dlt_user_log_write_int(auStack_840,*(undefined4 *)(puVar10 + 4));
            dlt_user_log_write_string(auStack_840,">");
            pcVar7 = "in static area";
            if (0xf < *(int *)(puVar10 + 4)) {
              pcVar7 = "in dynamic list";
            }
          }
          dlt_user_log_write_string(auStack_840,pcVar7);
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_356f5310;
      }
    }
    else {
      if (DAT_3570fd28 == (undefined1 *)0x0) {
        DAT_3570fd28 = puVar10;
        *(undefined4 *)(puVar10 + 0x114) = 0;
        *(undefined4 *)(puVar10 + 4) = 0x10;
LAB_356f5b3c:
        pcVar7 = _DAT_6ae1fdd8;
        goto LAB_356f59a4;
      }
      iVar4 = *(int *)(DAT_3570fd28 + 4);
      if (iVar4 < 0x11) {
        puVar14 = *(undefined1 **)(DAT_3570fd28 + 0x114);
        puVar5 = DAT_3570fd28;
        if (puVar14 != (undefined1 *)0x0) {
          puVar5 = puVar14;
          iVar6 = *(int *)(puVar14 + 4);
          if (1 < *(int *)(puVar14 + 4) - iVar4) {
            puVar5 = DAT_3570fd28;
            iVar6 = iVar4;
LAB_356f5e08:
            *(undefined1 **)(puVar10 + 0x114) = puVar14;
            pcVar7 = _DAT_6ae1fdd8;
            *(int *)(puVar10 + 4) = iVar6 + 1;
            *(undefined1 **)(puVar5 + 0x114) = puVar10;
            goto LAB_356f59a4;
          }
          while (puVar14 = *(undefined1 **)(puVar5 + 0x114), iVar4 = iVar6,
                puVar14 != (undefined1 *)0x0) {
            if (1 < *(int *)(puVar14 + 4) - iVar6) goto LAB_356f5e08;
            puVar5 = puVar14;
            iVar6 = *(int *)(puVar14 + 4);
          }
        }
        *(undefined4 *)(puVar10 + 0x114) = 0;
        *(int *)(puVar10 + 4) = iVar4 + 1;
        pcVar7 = _DAT_6ae1fdd8;
        *(undefined1 **)(puVar5 + 0x114) = puVar10;
        goto LAB_356f59a4;
      }
      *(undefined1 **)(puVar10 + 0x114) = DAT_3570fd28;
      *(undefined4 *)(puVar10 + 4) = 0x10;
      DAT_3570fd28 = puVar10;
      if (pcVar7 != (char *)0x0) goto LAB_356f59b4;
LAB_356f5310:
      if (puVar10 == (undefined1 *)0x0) {
LAB_356f5f7c:
        iVar4 = -0x140008;
        goto LAB_356f52a8;
      }
    }
    iVar4 = 1 - param_2;
    puVar5 = puVar10 + 0x10;
    pcStack_a50 = (char *)0x0;
    if (1 < param_2) {
      iVar4 = 0;
    }
    if (iVar4 == 0) {
      iVar6 = sqlite3_open_v2(param_1,puVar5,6,0);
      if (iVar6 == 0) goto LAB_356f5bdc;
      puVar15 = &DAT_3570254c;
LAB_356f535c:
      pcVar7 = acStack_a4c + 0xc;
      uVar13 = sqlite3_errmsg(*(undefined4 *)(puVar10 + 0x10));
      snprintf(pcVar7,0x100,"sqlite3_open_v2(<%s>, %s) failed with  err=(%i): <<%s>>",param_1,
               puVar15,iVar6,uVar13);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_sql_open");
          dlt_user_log_write_string(auStack_840,pcVar7);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar4 = sqlite3_close(*(undefined4 *)(puVar10 + 0x10));
      if (((iVar4 != 0) &&
          (snprintf(pcVar7,0x100,"sqlite3_close failed with err=(%d)",iVar4,puVar15,iVar6,uVar13),
          _DAT_6ae1fdd8 != (char *)0x0)) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (iVar4 < 1) goto LAB_356f5410;
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        goto LAB_356f5dbc;
      }
      goto LAB_356f5410;
    }
    iVar6 = sqlite3_open_v2(param_1,puVar5,1);
    if (iVar6 != 0) {
      puVar15 = &UNK_35702548;
      goto LAB_356f535c;
    }
LAB_356f5bdc:
    sqlite3_busy_timeout(*(undefined4 *)(puVar10 + 0x10),5000);
    if (iVar4 == 0) {
      cStack_940 = 'P';
      register0x00000021 = 'R';
      register0x00000022 = 'A';
      register0x00000023 = 'G';
      acStack_93f[3] = 'M';
      acStack_93f[4] = 'A';
      acStack_93f[5] = ' ';
      acStack_93f[6] = 'i';
      acStack_938[0] = 'n';
      acStack_938[1] = 't';
      acStack_938[2] = 'e';
      acStack_938[3] = 'g';
      acStack_934[0] = 'r';
      acStack_934[1] = 'i';
      acStack_934[2] = 't';
      acStack_934[3] = 'y';
      acStack_930[0] = '_';
      acStack_930[1] = 'c';
      acStack_930[2] = 'h';
      acStack_930[3] = 'e';
      uStack_92c = 0x6b63;
      uStack_92a = 0;
      iVar4 = sqlite3_exec(*(undefined4 *)(puVar10 + 0x10),&cStack_940,0,0,&pcStack_a50);
      if (iVar4 != 0xb) goto LAB_356f5c50;
      pcVar7 = pcStack_a50;
      if (pcStack_a50 == (char *)0x0) {
        pcVar7 = "!! null !!";
      }
      pcVar12 = acStack_a4c + 0xc;
      uVar13 = 0xb;
      snprintf(pcVar12,0x100,"PRAGMA integrity_check for database %s failed with  err=(%i): <<%s>>",
               param_1,0xb,pcVar7);
      if (((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) &&
         (iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"lldb_sql_open");
        dlt_user_log_write_string(auStack_840,pcVar12);
        dlt_user_log_write_finish(auStack_840);
      }
      sqlite3_free(pcStack_a50);
      iVar4 = sqlite3_close(*(undefined4 *)(puVar10 + 0x10));
      if (((iVar4 != 0) &&
          (snprintf(pcVar12,0x100,"sqlite3_close failed with err=(%d)",iVar4,uVar13,pcVar7),
          _DAT_6ae1fdd8 != (char *)0x0)) &&
         (('\x01' < *_DAT_6ae1fdd8 &&
          (iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2), 0 < iVar4)))) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"lldb_sql_open");
        dlt_user_log_write_string(auStack_840,pcVar12);
        dlt_user_log_write_finish(auStack_840);
      }
      iVar4 = remove(param_1);
      if (iVar4 < 0) {
        piVar11 = __errno_location();
        pcVar7 = strerror(*piVar11);
        snprintf(pcVar12,0x100,"Failed to delete corrupted database %s . Error :(%s)",param_1,pcVar7
                );
        if ((_DAT_6ae1fdd8 == (char *)0x0) || (*_DAT_6ae1fdd8 < '\x02')) goto LAB_356f5410;
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (iVar4 < 1) goto LAB_356f5410;
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
LAB_356f5dbc:
        dlt_user_log_write_string(auStack_840,"lldb_sql_open");
        dlt_user_log_write_string(auStack_840,acStack_a4c + 0xc);
        dlt_user_log_write_finish(auStack_840);
      }
      else {
        iVar4 = sqlite3_open_v2(param_1,puVar5,6,0);
        if (iVar4 == 0) {
          sqlite3_busy_timeout(*(undefined4 *)(puVar10 + 0x10),5000);
          goto LAB_356f5c50;
        }
        uVar13 = sqlite3_errmsg();
        puVar15 = &DAT_3570254c;
        snprintf(pcVar12,0x100,"sqlite3_open_v2(<%s>, %s) failed with  err=(%i): <<%s>>",param_1,
                 &DAT_3570254c,iVar4,uVar13);
        if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
          iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
          if (0 < iVar6) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            dlt_user_log_write_string(auStack_840,"lldb_sql_open");
            dlt_user_log_write_string(auStack_840,pcVar12);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar6 = sqlite3_close(*(undefined4 *)(puVar10 + 0x10));
        if (((iVar6 != 0) &&
            (snprintf(pcVar12,0x100,"sqlite3_close failed with err=(%d)",iVar6,puVar15,iVar4,uVar13)
            , _DAT_6ae1fdd8 != (char *)0x0)) && ('\x01' < *_DAT_6ae1fdd8)) {
          iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            goto LAB_356f5dbc;
          }
        }
      }
    }
    else {
LAB_356f5c50:
      ppcStack_a5c = &pcStack_a50;
      pcVar7 = "DataSize";
      puVar15 = &DAT_35702214;
      snprintf(&cStack_940,0x100,
               "CREATE TABLE IF NOT EXISTS %s (%s TEXT PRIMARY KEY, %s INTEGER, %s BLOB)","LocalDB",
               "ResourceID","DataSize",&DAT_35702214);
      iVar4 = sqlite3_exec(*(undefined4 *)(puVar10 + 0x10),&cStack_940,0,0,ppcStack_a5c);
      if (iVar4 == 0) {
        *(undefined4 *)(puVar10 + 8) = 1;
        *puVar10 = 1;
        *(undefined4 *)(puVar10 + 0xc) = 1;
        strncpy(puVar10 + 0x14,param_1,0xff);
        iVar4 = *(int *)(puVar10 + 4);
        goto LAB_356f52a8;
      }
      pcVar12 = pcStack_a50;
      if (pcStack_a50 == (char *)0x0) {
        pcVar12 = "!! null !!";
      }
      __s = acStack_a4c + 0xc;
      snprintf(__s,0x100,"Can\'t create table err=(%i): <<%s>>",iVar4,pcVar12,pcVar7,puVar15);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_sql_open");
          dlt_user_log_write_string(auStack_840,__s);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      sqlite3_free(pcStack_a50);
      iVar4 = sqlite3_close(*(undefined4 *)(puVar10 + 0x10));
      if (((iVar4 != 0) &&
          (snprintf(__s,0x100,"sqlite3_close failed with err=(%d)",iVar4,pcVar12),
          _DAT_6ae1fdd8 != (char *)0x0)) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          goto LAB_356f5dbc;
        }
      }
    }
LAB_356f5410:
    FUN_356f2120(*(undefined4 *)(puVar10 + 4));
    iVar4 = -0x14ffff;
    if (_DAT_6ae1fdd8 != (char *)0x0) goto LAB_356f542c;
LAB_356f57c8:
    if (DAT_3570fd44 == 0) {
      dlt_unregister_context((undefined *)0x6ae1fdd0);
    }
  }
  FUN_356f2350();
  return iVar4;
}



//==== persComDbClose @ 356f1a00 size=20

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persComDbClose(int param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  char acStack_a38 [4];
  char acStack_a34 [4];
  char acStack_a30 [4];
  undefined1 uStack_a2c;
  undefined1 auStack_a2b [243];
  char acStack_938 [256];
  undefined1 auStack_838 [2076];
  
  if (param_1 < 0) {
    return -0x140001;
  }
  acStack_a38[0] = 'i';
  acStack_a38[1] = 'n';
  acStack_a38[2] = 'v';
  acStack_a38[3] = 'a';
  acStack_a34[0] = 'l';
  acStack_a34[1] = 'i';
  acStack_a34[2] = 'd';
  acStack_a34[3] = ' ';
  acStack_a30[0] = 'p';
  acStack_a30[1] = 'a';
  acStack_a30[2] = 't';
  acStack_a30[3] = 'h';
  uStack_a2c = 0;
  memset(auStack_a2b,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,5);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_838,"[persComLLDB]");
      dlt_user_log_write_string(auStack_838,"pers_lldb_close");
      dlt_user_log_write_string(auStack_838,":");
      dlt_user_log_write_string(auStack_838,"handlerDB=");
      dlt_user_log_write_int(auStack_838,param_1);
      dlt_user_log_write_string(auStack_838,&DAT_357024f4);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  if (param_1 < 0) {
    bVar1 = false;
    iVar2 = -0x140001;
joined_r0x356f67b8:
    if (_DAT_6ae1fdd8 != (char *)0x0) {
LAB_356f66bc:
      if ('\x01' < *_DAT_6ae1fdd8) {
        uVar4 = 2;
LAB_356f66cc:
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,uVar4);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_838,"[persComLLDB]");
          dlt_user_log_write_string(auStack_838,"pers_lldb_close");
          dlt_user_log_write_string(auStack_838,":");
          dlt_user_log_write_string(auStack_838,"handlerDB=");
          dlt_user_log_write_int(auStack_838,param_1);
          dlt_user_log_write_string(auStack_838,"<<");
          dlt_user_log_write_string(auStack_838,acStack_a38);
          dlt_user_log_write_string(auStack_838,&DAT_35702324);
          dlt_user_log_write_string(auStack_838,"retval=<");
          dlt_user_log_write_int(auStack_838,iVar2);
          dlt_user_log_write_string(auStack_838,">");
          dlt_user_log_write_finish(auStack_838);
        }
        if (!bVar1) {
          return iVar2;
        }
        if (iVar2 != 0) goto LAB_356f68d0;
        goto LAB_356f68ac;
      }
    }
    if (!bVar1) {
      return iVar2;
    }
  }
  else {
    iVar2 = FUN_356f1db0();
    if (iVar2 == 0) {
      bVar1 = false;
LAB_356f66b0:
      iVar2 = -0x14ffff;
      goto joined_r0x356f67b8;
    }
    iVar2 = FUN_356f1bd4(param_1);
    if (iVar2 == 0) {
      bVar1 = true;
      goto LAB_356f66b0;
    }
    strncpy(acStack_a38,(char *)(iVar2 + 0x14),0xff);
    iVar3 = sqlite3_close(*(undefined4 *)(iVar2 + 0x10));
    if (iVar3 != 0) {
      snprintf(acStack_938,0x100,"sqlite3_close failed with err=(%d)",iVar3);
      if (_DAT_6ae1fdd8 != (char *)0x0) {
        if ('\x01' < *_DAT_6ae1fdd8) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_838,"[persComLLDB]");
            dlt_user_log_write_string(auStack_838,"lldb_sql_close");
            dlt_user_log_write_string(auStack_838,acStack_938);
            dlt_user_log_write_finish(auStack_838);
          }
        }
        goto LAB_356f6918;
      }
LAB_356f69a8:
      iVar2 = -0x14ffff;
      goto LAB_356f68d0;
    }
    iVar2 = FUN_356f2120(*(undefined4 *)(iVar2 + 4));
    if (iVar2 == 0) {
LAB_356f6918:
      if (_DAT_6ae1fdd8 == (char *)0x0) goto LAB_356f69a8;
      bVar1 = true;
      iVar2 = -0x14ffff;
      goto LAB_356f66bc;
    }
    if (_DAT_6ae1fdd8 != (char *)0x0) {
      iVar2 = 0;
      if (*_DAT_6ae1fdd8 < '\x05') goto LAB_356f68ac;
      bVar1 = true;
      uVar4 = 5;
      goto LAB_356f66cc;
    }
    iVar2 = 0;
LAB_356f68ac:
    if ((DAT_3570fd44 != 0) && (DAT_3570fd44 = DAT_3570fd44 + -1, DAT_3570fd44 == 0)) {
      dlt_unregister_context((undefined *)0x6ae1fdd0);
    }
  }
LAB_356f68d0:
  FUN_356f2350();
  return iVar2;
}



//==== persComDbWriteKey @ 356f1a14 size=120

undefined4 persComDbWriteKey(int param_1,char *param_2,int param_3,int param_4)

{
  undefined4 uVar1;
  size_t sVar2;
  int iVar3;
  
  iVar3 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    iVar3 = 0;
  }
  if (((iVar3 == 0 && -1 < param_1) && (param_3 != 0 && param_4 - 1U < 0x4000)) &&
     (sVar2 = strlen(param_2), sVar2 < 0x80)) {
    uVar1 = pers_lldb_write_key(param_1,1,param_2,param_3,param_4);
  }
  else {
    uVar1 = 0xffebffff;
  }
  return uVar1;
}



//==== persComDbReadKey @ 356f1a8c size=112

undefined4 persComDbReadKey(int param_1,char *param_2,int param_3,int param_4)

{
  size_t sVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar3 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    iVar3 = 0;
  }
  if (iVar3 == 0 && -1 < param_1) {
    iVar3 = 0;
    if (param_3 != 0) {
      iVar3 = param_4;
    }
    if (((param_3 != 0 && param_4 != 0) && -1 < iVar3) && (sVar1 = strlen(param_2), sVar1 < 0x80)) {
      uVar2 = pers_lldb_read_key(param_1,1,param_2,param_3,param_4);
      return uVar2;
    }
  }
  return 0xffebffff;
}



//==== persComDbGetKeySize @ 356f1afc size=84

/* WARNING: Removing unreachable block (ram,0x356f6aa0) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint persComDbGetKeySize(uint param_1,char *param_2)

{
  size_t sVar1;
  uint uVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  uint uVar6;
  char acStack_938 [4];
  char acStack_934 [4];
  char acStack_930 [4];
  undefined1 uStack_92c;
  undefined1 auStack_92b [243];
  undefined1 auStack_838 [2084];
  
  iVar4 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    iVar4 = 0;
  }
  if ((iVar4 != 0 || (int)param_1 < 0) || (sVar1 = strlen(param_2), 0x7f < sVar1)) {
    return 0xffebffff;
  }
  acStack_938[0] = 'i';
  acStack_938[1] = 'n';
  acStack_938[2] = 'v';
  acStack_938[3] = 'a';
  acStack_934[0] = 'l';
  acStack_934[1] = 'i';
  acStack_934[2] = 'd';
  acStack_934[3] = ' ';
  acStack_930[0] = 'p';
  acStack_930[1] = 'a';
  acStack_930[2] = 't';
  acStack_930[3] = 'h';
  uStack_92c = 0;
  memset(auStack_92b,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,5);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_838,"[persComLLDB]");
      dlt_user_log_write_string(auStack_838,"lldb_gen_getKeySizeFromLocalDB");
      dlt_user_log_write_string(auStack_838,":");
      dlt_user_log_write_string(auStack_838,"dbHandler=");
      dlt_user_log_write_int(auStack_838,param_1);
      dlt_user_log_write_string(auStack_838,"key=<<");
      dlt_user_log_write_string(auStack_838,param_2);
      dlt_user_log_write_string(auStack_838,">> ...");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  uVar2 = ~param_1 >> 0x1f;
  if (param_2 == (char *)0x0) {
    uVar2 = 0;
  }
  if (uVar2 == 0) {
    uVar2 = 0xffebffff;
  }
  else {
    iVar4 = FUN_356f1db0();
    if (iVar4 == 0) {
      uVar2 = 0xffeb0001;
    }
    else {
      iVar4 = FUN_356f1bd4(param_1);
      if (iVar4 == 0) {
        uVar2 = 0xffebffff;
      }
      else {
        iVar5 = *(int *)(iVar4 + 8);
        strncpy(acStack_938,(char *)(iVar4 + 0x14),0xff);
        if (iVar5 == 1) {
          uVar2 = FUN_356f3160(*(undefined4 *)(iVar4 + 0x10),param_2);
        }
        else {
          uVar2 = 0xffeb0001;
        }
      }
      FUN_356f2350();
    }
  }
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    uVar6 = uVar2 >> 0x1f;
    if (uVar2 == 0xffebfffd) {
      uVar6 = 0;
    }
    if (uVar6 == 0) {
      if (*_DAT_6ae1fdd8 < '\x05') {
        return uVar2;
      }
      uVar3 = 5;
    }
    else {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return uVar2;
      }
      uVar3 = 2;
    }
    iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,uVar3);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_838,"[persComLLDB]");
      dlt_user_log_write_string(auStack_838,"lldb_gen_getKeySizeFromLocalDB");
      dlt_user_log_write_string(auStack_838,":");
      dlt_user_log_write_string(auStack_838,"dbHandler=");
      dlt_user_log_write_int(auStack_838,param_1);
      dlt_user_log_write_string(auStack_838,"<<");
      dlt_user_log_write_string(auStack_838,acStack_938);
      dlt_user_log_write_string(auStack_838,&DAT_35702324);
      dlt_user_log_write_string(auStack_838,"key=<<");
      dlt_user_log_write_string(auStack_838,param_2);
      dlt_user_log_write_string(auStack_838,&DAT_35702324);
      dlt_user_log_write_string(auStack_838,"retval=<");
      dlt_user_log_write_int(auStack_838,uVar2);
      dlt_user_log_write_string(auStack_838,">");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  return uVar2;
}



//==== persComDbDeleteKey @ 356f1b44 size=84

/* WARNING: Removing unreachable block (ram,0x356f6ab8) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint persComDbDeleteKey(uint param_1,char *param_2)

{
  size_t sVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  undefined4 uVar5;
  int iVar6;
  uint uVar7;
  char *pcVar8;
  undefined4 uStack_b44;
  char acStack_b40 [4];
  char acStack_b3c [4];
  char acStack_b38 [4];
  undefined1 uStack_b34;
  undefined1 auStack_b33 [243];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2084];
  
  iVar6 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    iVar6 = 0;
  }
  if ((iVar6 != 0 || (int)param_1 < 0) || (sVar1 = strlen(param_2), 0x7f < sVar1)) {
    return 0xffebffff;
  }
  acStack_b40[0] = 'i';
  acStack_b40[1] = 'n';
  acStack_b40[2] = 'v';
  acStack_b40[3] = 'a';
  acStack_b3c[0] = 'l';
  acStack_b3c[1] = 'i';
  acStack_b3c[2] = 'd';
  acStack_b3c[3] = ' ';
  acStack_b38[0] = 'p';
  acStack_b38[1] = 'a';
  acStack_b38[2] = 't';
  acStack_b38[3] = 'h';
  uStack_b34 = 0;
  memset(auStack_b33,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar6) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_deleteDataFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"handlerDB=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"key=<<");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,">>...");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  uVar4 = ~param_1 >> 0x1f;
  if (param_2 == (char *)0x0) {
    uVar4 = 0;
  }
  if ((uVar4 == 0) || (iVar6 = FUN_356f1db0(), iVar6 == 0)) {
    uVar4 = 0xffeb0001;
    goto LAB_356f3920;
  }
  iVar6 = FUN_356f1bd4(param_1);
  if (iVar6 == 0) {
    uVar4 = 0xffeb0001;
  }
  else {
    strncpy(acStack_b40,(char *)(iVar6 + 0x14),0xff);
    uVar5 = *(undefined4 *)(iVar6 + 0x10);
    uStack_b44 = 0;
    uVar4 = FUN_356f3160(uVar5,param_2);
    if ((int)uVar4 < 0) {
      snprintf(acStack_940,0x100,"lldb_sql_getKeySize(%s) failed",param_2);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_sql_deleteKey");
          dlt_user_log_write_string(auStack_840,acStack_940);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      pcVar8 = param_2;
      uVar7 = snprintf(acStack_a40,0x100,"DELETE FROM %s WHERE %s=\'%s\';","LocalDB","ResourceID",
                       param_2);
      if (uVar7 < 0x100) {
        iVar2 = sqlite3_prepare(uVar5,acStack_a40,uVar7 + 1,&uStack_b44,0);
        if (iVar2 == 0) {
          iVar2 = sqlite3_step(uStack_b44);
          if (iVar2 == 0x65) goto LAB_356f3af4;
          uVar3 = sqlite3_errmsg(uVar5);
          snprintf(acStack_940,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar2,uVar3,pcVar8)
          ;
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar2) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
              goto LAB_356f3d80;
            }
          }
        }
        else {
          uVar3 = sqlite3_errmsg(uVar5);
          snprintf(acStack_940,0x100,"sqlite3_prepare failed with err=(%i): <<%s>>",iVar2,uVar3,
                   pcVar8);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar2) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
LAB_356f3d80:
              dlt_user_log_write_string(auStack_840,"lldb_sql_deleteKey");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        uVar4 = 0xffeb0001;
      }
      else {
        uVar4 = 0xffebfffc;
      }
LAB_356f3af4:
      iVar2 = sqlite3_finalize(uStack_b44);
      if (iVar2 != 0) {
        uVar5 = sqlite3_errmsg(uVar5);
        snprintf(acStack_940,0x100,"WARNING!!! sqlite3_finalize failed with err=(%i): <<%s>>",iVar2,
                 uVar5,pcVar8);
        if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x02' < *_DAT_6ae1fdd8)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,3);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            dlt_user_log_write_string(auStack_840,"lldb_sql_deleteKey");
            dlt_user_log_write_string(auStack_840,acStack_940);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
    }
    FUN_356f28a4((char *)(iVar6 + 0x14));
  }
  FUN_356f2350();
LAB_356f3920:
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    uVar7 = uVar4 >> 0x1f;
    if (uVar4 == 0xffebfffd) {
      uVar7 = 0;
    }
    if (uVar7 == 0) {
      if (*_DAT_6ae1fdd8 < '\x05') {
        return uVar4;
      }
      uVar5 = 5;
    }
    else {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return uVar4;
      }
      uVar5 = 2;
    }
    iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,uVar5);
    if (0 < iVar6) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_deleteDataFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"handlerDB=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"key=<<");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,acStack_b40);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,uVar4);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return uVar4;
}



//==== persComDbGetSizeKeysList @ 356f1b8c size=24

/* WARNING: Removing unreachable block (ram,0x356f4f0c) */
/* WARNING: Removing unreachable block (ram,0x356f6ad4) */
/* WARNING: Removing unreachable block (ram,0x356f4f48) */
/* WARNING: Removing unreachable block (ram,0x356f5038) */
/* WARNING: Removing unreachable block (ram,0x356f5174) */
/* WARNING: Removing unreachable block (ram,0x356f5060) */
/* WARNING: Removing unreachable block (ram,0x356f50c4) */
/* WARNING: Removing unreachable block (ram,0x356f506c) */
/* WARNING: Removing unreachable block (ram,0x356f5088) */
/* WARNING: Removing unreachable block (ram,0x356f50b4) */
/* WARNING: Removing unreachable block (ram,0x356f4f54) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persComDbGetSizeKeysList(int param_1)

{
  int iVar1;
  uint uVar2;
  char *__s;
  size_t sVar3;
  undefined4 uVar4;
  bool bVar5;
  undefined4 uVar6;
  int iVar7;
  int iStack_b68;
  undefined4 uStack_b44;
  char acStack_b40 [4];
  char acStack_b3c [4];
  char acStack_b38 [4];
  undefined1 uStack_b34;
  undefined1 auStack_b33 [243];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  if (param_1 < 0) {
    return -0x140001;
  }
  acStack_b40[0] = 'i';
  acStack_b40[1] = 'n';
  acStack_b40[2] = 'v';
  acStack_b40[3] = 'a';
  acStack_b3c[0] = 'l';
  acStack_b3c[1] = 'i';
  acStack_b3c[2] = 'd';
  acStack_b3c[3] = ' ';
  acStack_b38[0] = 'p';
  acStack_b38[1] = 'a';
  acStack_b38[2] = 't';
  acStack_b38[3] = 'h';
  uStack_b34 = 0;
  memset(auStack_b33,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar7 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar7) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"DB");
      dlt_user_log_write_string(auStack_840,"buffer=");
      dlt_user_log_write_uint(auStack_840,0);
      dlt_user_log_write_string(auStack_840,"size=");
      dlt_user_log_write_int(auStack_840,0);
      dlt_user_log_write_string(auStack_840,&DAT_357024f4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (param_1 < 0) {
    iVar7 = -0x140001;
  }
  else {
    iVar7 = FUN_356f1db0();
    if (iVar7 == 0) {
      iVar7 = -0x14ffff;
    }
    else {
      iVar7 = FUN_356f1bd4(param_1);
      if (iVar7 == 0) {
        iVar7 = -0x140001;
      }
      else if (*(int *)(iVar7 + 8) == 1) {
        strncpy(acStack_b40,(char *)(iVar7 + 0x14),0xff);
        uVar6 = *(undefined4 *)(iVar7 + 0x10);
        uStack_b44 = 0;
        uVar2 = snprintf(acStack_a40,0x100,"SELECT * FROM %s ;","LocalDB");
        if (uVar2 < 0x100) {
          iVar7 = sqlite3_prepare(uVar6,acStack_a40,uVar2 + 1,&uStack_b44,0);
          if (iVar7 == 0) {
            bVar5 = true;
            iStack_b68 = 0;
            while (iVar7 = -0x14ffff, bVar5) {
              iVar7 = sqlite3_step(uStack_b44);
              if (iVar7 == 100) {
                __s = (char *)sqlite3_column_text(uStack_b44,0);
                sVar3 = strlen(__s);
                if ((int)sVar3 < 1) {
                  bVar5 = true;
                }
                else {
                  bVar5 = true;
                  iStack_b68 = iStack_b68 + 1 + sVar3;
                }
              }
              else {
                if (iVar7 == 0x65) {
                  iVar7 = iStack_b68;
                  break;
                }
                uVar4 = sqlite3_errmsg(uVar6);
                snprintf(acStack_940,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar7,uVar4);
                bVar5 = false;
                if (_DAT_6ae1fdd8 != (char *)0x0) {
                  if ('\x01' < *_DAT_6ae1fdd8) {
                    iVar7 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
                    if (0 < iVar7) {
                      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                      dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                      dlt_user_log_write_string(auStack_840,acStack_940);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  bVar5 = false;
                }
              }
            }
          }
          else {
            uVar4 = sqlite3_errmsg(uVar6);
            snprintf(acStack_940,0x100,"sqlite3_prepare failed with err=(%i): <<%s>>",iVar7,uVar4);
            if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
              iVar7 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
              if (0 < iVar7) {
                dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                dlt_user_log_write_string(auStack_840,acStack_940);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar7 = -0x14ffff;
          }
        }
        else {
          iVar7 = -0x140004;
        }
        iVar1 = sqlite3_finalize(uStack_b44);
        if (iVar1 != 0) {
          uVar6 = sqlite3_errmsg(uVar6);
          snprintf(acStack_940,0x100,"sqlite3_finalize failed with err=(%i): <<%s>>",iVar1,uVar6);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
              dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
      }
      else {
        strncpy(acStack_b40,(char *)(iVar7 + 0x14),0xff);
        iVar7 = -0x14ffff;
      }
      FUN_356f2350();
    }
  }
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    if (iVar7 < 0) {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return iVar7;
      }
    }
    else if (*_DAT_6ae1fdd8 < '\x05') {
      return iVar7;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"DB");
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,acStack_b40);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,iVar7);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return iVar7;
}



//==== persComDbGetKeysList @ 356f1ba4 size=48

/* WARNING: Removing unreachable block (ram,0x356f4f0c) */
/* WARNING: Removing unreachable block (ram,0x356f6ae8) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persComDbGetKeysList(int param_1,char *param_2,int param_3)

{
  int iVar1;
  uint uVar2;
  char *__s;
  size_t __n;
  undefined4 uVar3;
  bool bVar4;
  undefined4 uVar5;
  int iVar6;
  int iStack_b68;
  char *pcStack_b5c;
  undefined4 uStack_b44;
  char acStack_b40 [4];
  char acStack_b3c [4];
  char acStack_b38 [4];
  undefined1 uStack_b34;
  undefined1 auStack_b33 [243];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  iVar6 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    iVar6 = 0;
  }
  if ((iVar6 != 0 || param_1 < 0) || (param_3 < 1)) {
    return -0x140001;
  }
  acStack_b40[0] = 'i';
  acStack_b40[1] = 'n';
  acStack_b40[2] = 'v';
  acStack_b40[3] = 'a';
  acStack_b3c[0] = 'l';
  acStack_b3c[1] = 'i';
  acStack_b3c[2] = 'd';
  acStack_b3c[3] = ' ';
  acStack_b38[0] = 'p';
  acStack_b38[1] = 'a';
  acStack_b38[2] = 't';
  acStack_b38[3] = 'h';
  uStack_b34 = 0;
  memset(auStack_b33,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar6) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"DB");
      dlt_user_log_write_string(auStack_840,"buffer=");
      dlt_user_log_write_uint(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"size=");
      dlt_user_log_write_int(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,&DAT_357024f4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (param_1 < 0) {
    iVar6 = -0x140001;
  }
  else {
    iVar6 = FUN_356f1db0();
    if (iVar6 == 0) {
      iVar6 = -0x14ffff;
    }
    else {
      iVar6 = FUN_356f1bd4(param_1);
      if (iVar6 == 0) {
        iVar6 = -0x140001;
      }
      else if (*(int *)(iVar6 + 8) == 1) {
        strncpy(acStack_b40,(char *)(iVar6 + 0x14),0xff);
        uVar5 = *(undefined4 *)(iVar6 + 0x10);
        uStack_b44 = 0;
        uVar2 = snprintf(acStack_a40,0x100,"SELECT * FROM %s ;","LocalDB");
        if (uVar2 < 0x100) {
          iVar6 = sqlite3_prepare(uVar5,acStack_a40,uVar2 + 1,&uStack_b44,0);
          if (iVar6 == 0) {
            iVar6 = -0x14ffff;
            bVar4 = true;
            iStack_b68 = 0;
            pcStack_b5c = param_2;
            while (bVar4) {
              iVar1 = sqlite3_step(uStack_b44);
              if (iVar1 == 100) {
                __s = (char *)sqlite3_column_text(uStack_b44,0);
                __n = strlen(__s);
                if ((int)__n < 1) {
                  bVar4 = true;
                }
                else {
                  if (param_2 == (char *)0x0) {
                    bVar4 = true;
                  }
                  else if (param_3 < (int)(__n + 1)) {
                    snprintf(acStack_940,0x100,"ERORR buffer too small. Needed <%d> available <%d>",
                             __n,param_3);
                    if (_DAT_6ae1fdd8 == (char *)0x0) {
                      iVar6 = -0x140004;
                      bVar4 = false;
                    }
                    else if (*_DAT_6ae1fdd8 < '\x02') {
                      bVar4 = false;
                      iVar6 = -0x140004;
                    }
                    else {
                      iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
                      if (0 < iVar6) {
                        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                        dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                        dlt_user_log_write_string(auStack_840,acStack_940);
                        dlt_user_log_write_finish(auStack_840);
                      }
                      bVar4 = false;
                      iVar6 = -0x140004;
                    }
                  }
                  else {
                    strncpy(pcStack_b5c,__s,__n);
                    param_3 = param_3 + ~__n;
                    pcStack_b5c[__n] = '\0';
                    pcStack_b5c = pcStack_b5c + __n + 1;
                    bVar4 = true;
                  }
                  iStack_b68 = iStack_b68 + 1 + __n;
                }
              }
              else {
                if (iVar1 == 0x65) {
                  iVar6 = iStack_b68;
                  break;
                }
                uVar3 = sqlite3_errmsg(uVar5);
                snprintf(acStack_940,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar1,uVar3);
                bVar4 = false;
                if (_DAT_6ae1fdd8 != (char *)0x0) {
                  if ('\x01' < *_DAT_6ae1fdd8) {
                    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
                    if (0 < iVar1) {
                      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                      dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                      dlt_user_log_write_string(auStack_840,acStack_940);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  bVar4 = false;
                }
              }
            }
          }
          else {
            uVar3 = sqlite3_errmsg(uVar5);
            snprintf(acStack_940,0x100,"sqlite3_prepare failed with err=(%i): <<%s>>",iVar6,uVar3);
            if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
              iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
              if (0 < iVar6) {
                dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                dlt_user_log_write_string(auStack_840,acStack_940);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar6 = -0x14ffff;
          }
        }
        else {
          iVar6 = -0x140004;
        }
        iVar1 = sqlite3_finalize(uStack_b44);
        if (iVar1 != 0) {
          uVar5 = sqlite3_errmsg(uVar5);
          snprintf(acStack_940,0x100,"sqlite3_finalize failed with err=(%i): <<%s>>",iVar1,uVar5);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
              dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
      }
      else {
        strncpy(acStack_b40,(char *)(iVar6 + 0x14),0xff);
        iVar6 = -0x14ffff;
      }
      FUN_356f2350();
    }
  }
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    if (iVar6 < 0) {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return iVar6;
      }
    }
    else if (*_DAT_6ae1fdd8 < '\x05') {
      return iVar6;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"DB");
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,acStack_b40);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,iVar6);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return iVar6;
}



//==== FUN_356f1bd4 @ 356f1bd4 size=420

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined1 * FUN_356f1bd4(int param_1)

{
  int iVar1;
  char *pcVar2;
  undefined4 uVar3;
  undefined1 *puVar4;
  undefined1 auStack_828 [2072];
  
  if (param_1 < 0x10) {
    puVar4 = &DAT_3570ebe8 + param_1 * 0x114;
    if ((&DAT_3570ebe8)[param_1 * 0x114] != '\0') {
LAB_356f1c14:
      if (_DAT_6ae1fdd8 == (char *)0x0) {
        return puVar4;
      }
      if (*_DAT_6ae1fdd8 < '\x05') {
        return puVar4;
      }
      uVar3 = 5;
      goto LAB_356f1c38;
    }
  }
  else {
    for (puVar4 = DAT_3570fd28; puVar4 != (undefined1 *)0x0;
        puVar4 = *(undefined1 **)(puVar4 + 0x114)) {
      if (*(int *)(puVar4 + 4) == param_1) goto LAB_356f1c14;
    }
  }
  if (_DAT_6ae1fdd8 == (char *)0x0) {
    return (undefined1 *)0x0;
  }
  puVar4 = (undefined1 *)0x0;
  if (*_DAT_6ae1fdd8 < '\x02') {
    return (undefined1 *)0x0;
  }
  uVar3 = 2;
LAB_356f1c38:
  iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_828,uVar3);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_828,"[persComLLDB]");
    dlt_user_log_write_string(auStack_828,"lldb_handles_FindInUseHandle");
    dlt_user_log_write_string(auStack_828,":");
    if (puVar4 == (undefined1 *)0x0) {
      dlt_user_log_write_string(auStack_828,"ERROR can\'t find handler <");
      dlt_user_log_write_int(auStack_828,param_1);
      dlt_user_log_write_string(auStack_828,">");
      pcVar2 = "";
    }
    else {
      dlt_user_log_write_string(auStack_828,"Found handler <");
      dlt_user_log_write_int(auStack_828,param_1);
      dlt_user_log_write_string(auStack_828,">");
      pcVar2 = "in static area";
      if (0xf < param_1) {
        pcVar2 = "in dynamic list";
      }
    }
    dlt_user_log_write_string(auStack_828,pcVar2);
    dlt_user_log_write_finish(auStack_828);
  }
  return puVar4;
}



//==== FUN_356f1db0 @ 356f1db0 size=224

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356f1db0(void)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  undefined1 auStack_828 [2076];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd2c);
  if (iVar1 == 0) {
    uVar2 = 1;
  }
  else {
    if (((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) &&
       (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_828,2), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_828,"[persComLLDB]");
      dlt_user_log_write_string(auStack_828,"lldb_handles_Lock");
      dlt_user_log_write_string(auStack_828,":");
      dlt_user_log_write_string(auStack_828,"pthread_mutex_lock failed with error=<");
      dlt_user_log_write_int(auStack_828,iVar1);
      dlt_user_log_write_string(auStack_828,">");
      dlt_user_log_write_finish(auStack_828);
    }
    uVar2 = 0;
  }
  return uVar2;
}



//==== FUN_356f1eb0 @ 356f1eb0 size=576

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356f1eb0(char *param_1,int param_2)

{
  int iVar1;
  bool bVar2;
  char acStack_930 [256];
  stat asStack_830 [23];
  
  if (param_1 == (char *)0x0) {
    snprintf(acStack_930,0x100,"%s: NIL pathname","lldb_help_CheckIfFileExists");
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,asStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(asStack_830,"[persComLLDB]");
        dlt_user_log_write_string(asStack_830,acStack_930);
        dlt_user_log_write_finish(asStack_830);
      }
    }
  }
  else {
    if (*param_1 == '/') {
      iVar1 = __lxstat(3,param_1,asStack_830);
      if (iVar1 == 0) {
        if (param_2 == 0) {
          bVar2 = false;
          if ((asStack_830[0].st_mode & 0xf000) != 0x4000) {
            bVar2 = true;
          }
        }
        else {
          bVar2 = (asStack_830[0].st_mode & 0xf000) == 0x4000;
        }
        if (bVar2) {
          return 1;
        }
      }
      goto LAB_356f1f64;
    }
    snprintf(acStack_930,0x100,"%s: not an absolute path(%s)","lldb_help_CheckIfFileExists",param_1)
    ;
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,asStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(asStack_830,"[persComLLDB]");
        dlt_user_log_write_string(asStack_830,acStack_930);
        dlt_user_log_write_finish(asStack_830);
      }
      goto LAB_356f1f64;
    }
    if (param_1 != (char *)0x0) goto LAB_356f1f64;
  }
  param_1 = "null pathname";
LAB_356f1f64:
  snprintf(acStack_930,0x100,"%s: FAILED for <<%s>>)","lldb_help_CheckIfFileExists",param_1);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,asStack_830,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(asStack_830,"[persComLLDB]");
      dlt_user_log_write_string(asStack_830,acStack_930);
      dlt_user_log_write_finish(asStack_830);
    }
  }
  return 0;
}



//==== FUN_356f2120 @ 356f2120 size=512

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_356f2120(int param_1)

{
  char cVar1;
  int iVar2;
  char *pcVar3;
  undefined4 uVar4;
  void *__ptr;
  void *pvVar5;
  int iVar6;
  undefined1 auStack_828 [2072];
  
  pvVar5 = DAT_3570fd28;
  if (param_1 < 0x10) {
    (&DAT_3570ebe8)[param_1 * 0x114] = 0;
LAB_356f2158:
    if (_DAT_6ae1fdd8 == (char *)0x0) {
      return 1;
    }
    iVar6 = 1;
    if (*_DAT_6ae1fdd8 < '\x05') {
      return 1;
    }
    uVar4 = 5;
  }
  else {
    if (DAT_3570fd28 == (void *)0x0) {
      if (_DAT_6ae1fdd8 == (char *)0x0) {
        return 0;
      }
      cVar1 = *_DAT_6ae1fdd8;
    }
    else {
      __ptr = *(void **)((int)DAT_3570fd28 + 0x114);
      if (*(int *)((int)DAT_3570fd28 + 4) == param_1) {
        DAT_3570fd28 = __ptr;
        free(pvVar5);
        goto LAB_356f2158;
      }
      if (__ptr != (void *)0x0) {
        pvVar5 = __ptr;
        if (*(int *)((int)__ptr + 4) == param_1) {
          pvVar5 = DAT_3570fd28;
LAB_356f22d4:
          *(undefined4 *)((int)pvVar5 + 0x114) = *(undefined4 *)((int)__ptr + 0x114);
          free(__ptr);
          goto LAB_356f2158;
        }
        while (__ptr = *(void **)((int)pvVar5 + 0x114), __ptr != (void *)0x0) {
          if (*(int *)((int)__ptr + 4) == param_1) goto LAB_356f22d4;
          pvVar5 = __ptr;
        }
      }
      if (_DAT_6ae1fdd8 == (char *)0x0) {
        return 0;
      }
      cVar1 = *_DAT_6ae1fdd8;
    }
    if (cVar1 < '\x02') {
      return 0;
    }
    iVar6 = 0;
    uVar4 = 2;
  }
  iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_828,uVar4);
  if (iVar2 < 1) {
    return iVar6;
  }
  dlt_user_log_write_string(auStack_828,"[persComLLDB]");
  dlt_user_log_write_string(auStack_828,"lldb_handles_DeinitHandle");
  dlt_user_log_write_string(auStack_828,":");
  dlt_user_log_write_string(auStack_828,"dbHandler=<");
  dlt_user_log_write_int(auStack_828,param_1);
  dlt_user_log_write_string(auStack_828,&DAT_35702188);
  pcVar3 = "ERROR - handler not found";
  if ((iVar6 != 0) && (pcVar3 = "deinit handler in static area", 0xf < param_1)) {
    pcVar3 = "deinit handler in dynamic list";
  }
  dlt_user_log_write_string(auStack_828,pcVar3);
  dlt_user_log_write_finish(auStack_828);
  return iVar6;
}



//==== FUN_356f2350 @ 356f2350 size=224

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356f2350(void)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  undefined1 auStack_828 [2076];
  
  iVar1 = pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd2c);
  if (iVar1 == 0) {
    uVar2 = 1;
  }
  else {
    if (((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) &&
       (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_828,2), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_828,"[persComLLDB]");
      dlt_user_log_write_string(auStack_828,"lldb_handles_Unlock");
      dlt_user_log_write_string(auStack_828,":");
      dlt_user_log_write_string(auStack_828,"pthread_mutex_unlock failed with error=<");
      dlt_user_log_write_int(auStack_828,iVar1);
      dlt_user_log_write_string(auStack_828,">");
      dlt_user_log_write_finish(auStack_828);
    }
    uVar2 = 0;
  }
  return uVar2;
}



//==== FUN_356f2450 @ 356f2450 size=1020

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_356f2450(undefined4 param_1,char *param_2,undefined4 param_3,int param_4)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  char *pcVar4;
  undefined4 local_a3c;
  char acStack_a38 [256];
  char acStack_938 [256];
  undefined1 auStack_838 [2072];
  
  local_a3c = 0;
  uVar2 = snprintf(acStack_a38,0x100,"INSERT OR REPLACE INTO %s (%s, %s, %s) VALUES(\'%s\', %d, ?);"
                   ,"LocalDB","ResourceID","DataSize","Data",param_2,param_4);
  if (uVar2 < 0x100) {
    iVar3 = sqlite3_prepare(param_1,acStack_a38,uVar2 + 1,&local_a3c,0);
    if (iVar3 == 0) {
      iVar3 = sqlite3_bind_blob(local_a3c,1,param_3,param_4,0);
      if (iVar3 == 0) {
        iVar3 = sqlite3_step(local_a3c);
        if (iVar3 == 0x65) {
          bVar1 = true;
        }
        else {
          pcVar4 = (char *)sqlite3_errmsg(param_1);
          snprintf(acStack_938,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar3,pcVar4);
          if (_DAT_6ae1fdd8 == (char *)0x0) {
            param_4 = -0x14ffff;
            bVar1 = false;
          }
          else if (*_DAT_6ae1fdd8 < '\x02') {
            param_4 = -0x14ffff;
            bVar1 = false;
          }
          else {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_838,"[persComLLDB]");
              dlt_user_log_write_string(auStack_838,"lldb_sql_updateKey");
              dlt_user_log_write_string(auStack_838,acStack_938);
              dlt_user_log_write_finish(auStack_838);
            }
            bVar1 = false;
            param_4 = -0x14ffff;
          }
        }
        goto LAB_356f24dc;
      }
      pcVar4 = (char *)sqlite3_errmsg(param_1);
      snprintf(acStack_938,0x100,"sqlite3_bind_blob failed with err=(%i):<<%s>>",iVar3,pcVar4);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_838,"[persComLLDB]");
          goto LAB_356f26ac;
        }
      }
    }
    else {
      pcVar4 = (char *)sqlite3_errmsg(param_1);
      snprintf(acStack_938,0x100,"sqlite3_prepare failed with err=(%i):<<%s>>",iVar3,pcVar4);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_838,"[persComLLDB]");
LAB_356f26ac:
          dlt_user_log_write_string(auStack_838,"lldb_sql_updateKey");
          dlt_user_log_write_string(auStack_838,acStack_938);
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
    param_4 = -0x14ffff;
  }
  else {
    param_4 = -0x140004;
  }
  bVar1 = false;
LAB_356f24dc:
  iVar3 = sqlite3_finalize(local_a3c);
  if (iVar3 != 0) {
    pcVar4 = (char *)sqlite3_errmsg(param_1);
    snprintf(acStack_938,0x100,"sqlite3_finalize failed with err=(%i): <<%s>>",iVar3,pcVar4);
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_838,"[persComLLDB]");
        dlt_user_log_write_string(auStack_838,"lldb_sql_updateKey");
        dlt_user_log_write_string(auStack_838,acStack_938);
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  if (!bVar1) {
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_838,"[persComLLDB]");
        dlt_user_log_write_string(auStack_838,"lldb_sql_updateKey");
        dlt_user_log_write_string(auStack_838,":ERROR :");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  return param_4;
}



//==== FUN_356f28a4 @ 356f28a4 size=420

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356f28a4(char *param_1)

{
  char *pcVar1;
  int iVar2;
  int iVar3;
  char *param4;
  int *piVar4;
  char acStack_a28 [256];
  char acStack_928 [256];
  undefined1 auStack_828 [2072];
  
  snprintf(acStack_a28,0xff,"%s",param_1);
  pcVar1 = dirname(acStack_a28);
  iVar2 = open(pcVar1,0x4000);
  if (iVar2 < 0) {
    piVar4 = __errno_location();
    param4 = strerror(*piVar4);
    snprintf(acStack_928,0x100,":open(%s) errno=<%s>",pcVar1,param4);
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x02' < *_DAT_6ae1fdd8)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_828,3);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"[persComLLDB]");
        dlt_user_log_write_string(auStack_828,"lldb_help_SyncDirForFile");
        dlt_user_log_write_string(auStack_828,acStack_928);
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  else {
    iVar3 = fsync(iVar2);
    if (iVar3 != 0) {
      piVar4 = __errno_location();
      pcVar1 = strerror(*piVar4);
      snprintf(acStack_928,0x100,":fsync(%d) errno=<%s>",iVar2,pcVar1);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x02' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_828,3);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_828,"[persComLLDB]");
          dlt_user_log_write_string(auStack_828,"lldb_help_SyncDirForFile");
          dlt_user_log_write_string(auStack_828,acStack_928);
          dlt_user_log_write_finish(auStack_828);
        }
      }
    }
    close(iVar2);
  }
  return;
}



//==== FUN_356f3160 @ 356f3160 size=960

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_356f3160(undefined4 param_1,char *param_2)

{
  uint uVar1;
  int iVar2;
  char *pcVar3;
  int iVar4;
  undefined4 local_a3c;
  char acStack_a38 [256];
  char acStack_938 [256];
  undefined1 auStack_838 [2076];
  
  local_a3c = 0;
  uVar1 = snprintf(acStack_a38,0x100,"SELECT * FROM %s WHERE %s=\'%s\';","LocalDB","ResourceID",
                   param_2);
  if (0xff < uVar1) {
    iVar4 = -0x140004;
    goto LAB_356f31c8;
  }
  iVar4 = sqlite3_prepare(param_1,acStack_a38,uVar1 + 1,&local_a3c,0);
  if (iVar4 == 0) {
    iVar4 = sqlite3_step(local_a3c);
    if (iVar4 == 100) {
      iVar4 = sqlite3_column_bytes(local_a3c,2);
      iVar2 = sqlite3_column_int(local_a3c,1);
      if (iVar4 == iVar2) goto LAB_356f31c8;
      snprintf(acStack_938,0x100,"ERROR iSizeActual=<%d> iSizeRecorded=<%d>",iVar4,iVar2);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_838,"[persComLLDB]");
          goto LAB_356f33a8;
        }
      }
    }
    else {
      if (iVar4 == 0x65) {
        snprintf(acStack_938,0x100,"<<%s>> not found in DB",param_2);
        if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
          iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,5);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_838,"[persComLLDB]");
            dlt_user_log_write_string(auStack_838,"lldb_sql_getKeySize");
            dlt_user_log_write_string(auStack_838,acStack_938);
            dlt_user_log_write_finish(auStack_838);
          }
        }
        iVar4 = -0x140003;
        goto LAB_356f31c8;
      }
      pcVar3 = (char *)sqlite3_errmsg(param_1);
      snprintf(acStack_938,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar4,pcVar3);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_838,"[persComLLDB]");
          goto LAB_356f33a8;
        }
      }
    }
  }
  else {
    pcVar3 = (char *)sqlite3_errmsg(param_1);
    snprintf(acStack_938,0x100,"sqlite3_prepare failed with err=(%i): <<%s>>",iVar4,pcVar3);
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
      iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_838,"[persComLLDB]");
LAB_356f33a8:
        dlt_user_log_write_string(auStack_838,"lldb_sql_getKeySize");
        dlt_user_log_write_string(auStack_838,acStack_938);
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  iVar4 = -0x14ffff;
LAB_356f31c8:
  iVar2 = sqlite3_finalize(local_a3c);
  if (iVar2 != 0) {
    pcVar3 = (char *)sqlite3_errmsg(param_1);
    snprintf(acStack_938,0x100,"sqlite3_finalize failed with err=(%i): <<%s>>",iVar2,pcVar3);
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"[persComLLDB]");
        dlt_user_log_write_string(auStack_838,"lldb_sql_getKeySize");
        dlt_user_log_write_string(auStack_838,acStack_938);
        dlt_user_log_write_finish(auStack_838);
        return iVar4;
      }
    }
  }
  return iVar4;
}



//==== FUN_356f3ec4 @ 356f3ec4 size=1164

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

size_t FUN_356f3ec4(undefined4 param_1,char *param_2,void *param_3,int param_4)

{
  uint uVar1;
  int iVar2;
  char *pcVar3;
  size_t param4;
  void *__src;
  size_t __n;
  undefined4 local_a44;
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  local_a44 = 0;
  uVar1 = snprintf(acStack_a40,0x100,"SELECT * FROM %s WHERE %s=\'%s\';","LocalDB","ResourceID",
                   param_2);
  if (0xff < uVar1) {
    __n = 0xffebfffc;
    goto LAB_356f3f34;
  }
  iVar2 = sqlite3_prepare(param_1,acStack_a40,uVar1 + 1,&local_a44,0);
  if (iVar2 == 0) {
    iVar2 = sqlite3_step(local_a44);
    if (iVar2 == 100) {
      __n = sqlite3_column_bytes(local_a44,2);
      param4 = sqlite3_column_int(local_a44,1);
      if (__n == param4) {
        if (param_4 < (int)__n) {
          snprintf(acStack_940,0x100,"ERROR buffer too small <%d> expected <%d>",param_4,__n);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar2) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
              dlt_user_log_write_string(auStack_840,"lldb_sql_readKey");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          __n = 0xffebfffe;
        }
        else {
          __src = (void *)sqlite3_column_blob(local_a44,2);
          memcpy(param_3,__src,__n);
        }
        goto LAB_356f3f34;
      }
      snprintf(acStack_940,0x100,"ERROR iSizeActual=<%d> iSizeRecorded=<%d>",__n,param4);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          goto LAB_356f4114;
        }
      }
    }
    else {
      if (iVar2 == 0x65) {
        snprintf(acStack_940,0x100,"<<%s>> not found in DB",param_2);
        if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            dlt_user_log_write_string(auStack_840,"lldb_sql_readKey");
            dlt_user_log_write_string(auStack_840,acStack_940);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        __n = 0xffebfffd;
        goto LAB_356f3f34;
      }
      pcVar3 = (char *)sqlite3_errmsg(param_1);
      snprintf(acStack_940,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar2,pcVar3);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          goto LAB_356f4114;
        }
      }
    }
  }
  else {
    pcVar3 = (char *)sqlite3_errmsg(param_1);
    snprintf(acStack_940,0x100,"ERORR sqlite3_prepare failed with err=(%i): <<%s>>",iVar2,pcVar3);
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
LAB_356f4114:
        dlt_user_log_write_string(auStack_840,"lldb_sql_readKey");
        dlt_user_log_write_string(auStack_840,acStack_940);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  __n = 0xffeb0001;
LAB_356f3f34:
  iVar2 = sqlite3_finalize(local_a44);
  if (iVar2 != 0) {
    pcVar3 = (char *)sqlite3_errmsg(param_1);
    snprintf(acStack_940,0x100,"sqlite3_finalize failed with err=(%i): <<%s>>",iVar2,pcVar3);
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"lldb_sql_readKey");
        dlt_user_log_write_string(auStack_840,acStack_940);
        dlt_user_log_write_finish(auStack_840);
        return __n;
      }
    }
  }
  return __n;
}



//==== pers_lldb_open @ 356f5220 size=4688

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pers_lldb_open(char *param_1,int param_2,uint param_3)

{
  bool bVar1;
  bool bVar2;
  int iVar3;
  undefined1 *puVar4;
  char *pcVar5;
  int iVar6;
  char *pcVar7;
  size_t sVar8;
  size_t sVar9;
  uint uVar10;
  undefined1 *puVar11;
  FILE *__stream;
  int *piVar12;
  undefined4 uVar13;
  undefined1 *puVar14;
  char *param0;
  char **local_a5c;
  char *local_a50;
  char acStack_a4c [268];
  char local_940;
  char acStack_93f [7];
  char acStack_938 [4];
  char acStack_934 [4];
  char acStack_930 [4];
  undefined2 uStack_92c;
  undefined1 local_92a;
  undefined1 auStack_840 [2076];
  
  iVar3 = FUN_356f1db0();
  if (iVar3 == 0) {
    bVar2 = false;
LAB_356f527c:
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"pers_lldb_open");
        dlt_user_log_write_string(auStack_840,":");
        dlt_user_log_write_string(auStack_840,"<<");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840,&DAT_35702324);
        if (param_2 == 0) {
          dlt_user_log_write_string(auStack_840,"RCT, ");
        }
        else {
          dlt_user_log_write_string(auStack_840,&DAT_357025ac);
        }
        if (param_3 == 1) {
          dlt_user_log_write_string(auStack_840,&DAT_357025b4);
        }
        else {
          dlt_user_log_write_string(auStack_840,&DAT_357025bc);
        }
        dlt_user_log_write_string(auStack_840," ... ");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    if (bVar2) goto LAB_356f558c;
LAB_356f529c:
    iVar3 = -0x14ffff;
LAB_356f52a8:
    if (_DAT_6ae1fdd8 == (char *)0x0) {
LAB_356f5518:
      if (!bVar2) {
        return iVar3;
      }
      if (iVar3 < 0) goto LAB_356f57c8;
    }
    else {
      if (iVar3 < 0) {
LAB_356f542c:
        if (*_DAT_6ae1fdd8 < '\x02') {
          if (!bVar2) {
            return iVar3;
          }
          goto LAB_356f57c8;
        }
        uVar13 = 2;
LAB_356f543c:
        iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,uVar13);
        if (0 < iVar6) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"pers_lldb_open");
          dlt_user_log_write_string(auStack_840,":");
          dlt_user_log_write_string(auStack_840,"<<");
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,&DAT_35702324);
          if (param_2 == 0) {
            dlt_user_log_write_string(auStack_840,"RCT, ");
          }
          else {
            dlt_user_log_write_string(auStack_840,&DAT_357025ac);
          }
          if (param_3 == 1) {
            dlt_user_log_write_string(auStack_840,&DAT_357025b4);
          }
          else {
            dlt_user_log_write_string(auStack_840,&DAT_357025bc);
          }
          dlt_user_log_write_string(auStack_840,"retval=<");
          dlt_user_log_write_int(auStack_840,iVar3);
          dlt_user_log_write_string(auStack_840,">");
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_356f5518;
      }
      if ('\x04' < *_DAT_6ae1fdd8) {
        uVar13 = 5;
        goto LAB_356f543c;
      }
      if (!bVar2) {
        return iVar3;
      }
    }
    DAT_3570fd44 = DAT_3570fd44 + 1;
  }
  else {
    if (DAT_3570fd44 != 0) {
      bVar2 = true;
      goto LAB_356f527c;
    }
    dlt_register_context((undefined *)0x6ae1fdd0,&DAT_3570255c,"PersCommonLLDB");
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x03' < *_DAT_6ae1fdd8)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"pers_lldb_open");
        dlt_user_log_write_string(auStack_840,":");
        dlt_user_log_write_string(auStack_840,"register context PersCommonLLDB ContextID=lldb");
        dlt_user_log_write_finish(auStack_840);
      }
      bVar2 = true;
      goto LAB_356f527c;
    }
    bVar2 = true;
LAB_356f558c:
    pcVar7 = strrchr(param_1,0x2f);
    if (pcVar7 == (char *)0x0) {
      if (_DAT_6ae1fdd8 != (char *)0x0) {
        if ('\x01' < *_DAT_6ae1fdd8) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            dlt_user_log_write_string(auStack_840,"lldb_help_GetFolderPath");
            dlt_user_log_write_string(auStack_840," No occurence of \'/\' in <<");
            dlt_user_log_write_string(auStack_840,param_1);
            dlt_user_log_write_string(auStack_840,">>");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_356f5660;
      }
LAB_356f56ec:
      iVar3 = -0x14ffff;
      goto LAB_356f52a8;
    }
    sVar8 = strlen(param_1);
    sVar9 = strlen(pcVar7);
    sVar9 = (sVar8 + 1) - sVar9;
    if (0xfe < (int)sVar9) {
      if (_DAT_6ae1fdd8 == (char *)0x0) goto LAB_356f56ec;
      if ('\x01' < *_DAT_6ae1fdd8) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_help_GetFolderPath");
          dlt_user_log_write_string(auStack_840,": PERS_COM_ERR_BUFFER_TOO_SMALL: ");
          dlt_user_log_write_int(auStack_840,sVar9 + 1);
          dlt_user_log_write_string(auStack_840," vs available ");
          dlt_user_log_write_int(auStack_840,0xff);
          dlt_user_log_write_finish(auStack_840);
        }
      }
LAB_356f5660:
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"pers_lldb_open");
          dlt_user_log_write_string(auStack_840,":ERROR <");
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"> is invalid pathname");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356f56ec;
    }
    memcpy(&local_940,param_1,sVar9);
    acStack_93f[sVar9 - 1] = '\0';
    if ((int)sVar9 < -1) goto LAB_356f5660;
    iVar3 = FUN_356f1eb0(&local_940,1);
    if (iVar3 == 0) {
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"pers_lldb_open");
          dlt_user_log_write_string(auStack_840,":ERROR <");
          dlt_user_log_write_string(auStack_840,&local_940);
          dlt_user_log_write_string(auStack_840,"> not found");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356f56ec;
    }
    uVar10 = FUN_356f1eb0(param_1,0);
    if (((uVar10 | param_3) & 0xff) == 0) {
      iVar3 = -0x140003;
      goto LAB_356f52a8;
    }
    if (uVar10 != 0) {
      local_a50 = (char *)0x694c5153;
      builtin_strncpy(acStack_a4c,"te format 3",0xc);
      __stream = fopen(param_1,"rb");
      if (__stream == (FILE *)0x0) {
        snprintf(&local_940,0x100,"fopen(<%s>, rb)",param_1);
      }
      else {
        pcVar7 = acStack_a4c + 0xc;
        sVar8 = fread(pcVar7,1,0x10,__stream);
        if ((int)sVar8 < 0) {
          snprintf(&local_940,0x100,"fread err=<%d>",sVar8);
LAB_356f5b00:
          iVar3 = -0x14ffff;
          bVar1 = false;
        }
        else {
          if (sVar8 < 0x10) {
            if (sVar8 == 0) {
              pcVar7 = "null";
            }
            snprintf(&local_940,0x100,"unknown DB type iBytesRead=<%d> -> <%s>",sVar8,pcVar7);
            goto LAB_356f5b00;
          }
          iVar3 = strncmp(pcVar7,(char *)&local_a50,0x10);
          if (iVar3 == 0) {
            iVar3 = 0;
            bVar1 = true;
          }
          else {
            snprintf(&local_940,0x100,"unknown DB type <%s> iBytesRead=<%d>",pcVar7,sVar8);
            iVar3 = -0x14ffff;
            bVar1 = false;
          }
        }
        fclose(__stream);
        if (iVar3 == 0) {
          if (!bVar1) goto LAB_356f529c;
          goto LAB_356f58dc;
        }
      }
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_help_GetDbTypeOfFile");
          dlt_user_log_write_string(auStack_840,":ERROR :");
          dlt_user_log_write_string(auStack_840,&local_940);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356f56ec;
    }
LAB_356f58dc:
    iVar3 = 0;
    iVar6 = 0;
    do {
      pcVar7 = &DAT_3570ebe8 + iVar3;
      iVar3 = iVar3 + 0x114;
      if (*pcVar7 == '\0') {
        puVar11 = &DAT_3570ebe8 + iVar6 * 0x114;
        *(int *)(iVar6 * 0x114 + 0x3570ebec) = iVar6;
        goto LAB_356f5b3c;
      }
      iVar6 = iVar6 + 1;
    } while (iVar6 != 0x10);
    puVar11 = malloc(0x118);
    pcVar7 = _DAT_6ae1fdd8;
    if (puVar11 == (undefined1 *)0x0) {
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_handles_FindAvailableHandle");
          dlt_user_log_write_string(auStack_840,":");
          dlt_user_log_write_string(auStack_840,"malloc failed");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      puVar11 = (undefined1 *)0x0;
      pcVar7 = _DAT_6ae1fdd8;
LAB_356f59a4:
      if (pcVar7 == (char *)0x0) goto LAB_356f5310;
      if (puVar11 == (undefined1 *)0x0) {
        if ('\x01' < *pcVar7) goto LAB_356f59c4;
        goto LAB_356f5f7c;
      }
LAB_356f59b4:
      if ('\x04' < *pcVar7) {
LAB_356f59c4:
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_handles_FindAvailableHandle");
          dlt_user_log_write_string(auStack_840,":");
          if (puVar11 == (undefined1 *)0x0) {
            dlt_user_log_write_string(auStack_840,"ERROR can\'t find available handler <");
            dlt_user_log_write_int(auStack_840,0xffffffff);
            dlt_user_log_write_string(auStack_840,">");
            pcVar7 = "";
          }
          else {
            dlt_user_log_write_string(auStack_840,"Found availble handler <");
            dlt_user_log_write_int(auStack_840,*(undefined4 *)(puVar11 + 4));
            dlt_user_log_write_string(auStack_840,">");
            pcVar7 = "in static area";
            if (0xf < *(int *)(puVar11 + 4)) {
              pcVar7 = "in dynamic list";
            }
          }
          dlt_user_log_write_string(auStack_840,pcVar7);
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_356f5310;
      }
    }
    else {
      if (DAT_3570fd28 == (undefined1 *)0x0) {
        DAT_3570fd28 = puVar11;
        *(undefined4 *)(puVar11 + 0x114) = 0;
        *(undefined4 *)(puVar11 + 4) = 0x10;
LAB_356f5b3c:
        pcVar7 = _DAT_6ae1fdd8;
        goto LAB_356f59a4;
      }
      iVar3 = *(int *)(DAT_3570fd28 + 4);
      if (iVar3 < 0x11) {
        puVar14 = *(undefined1 **)(DAT_3570fd28 + 0x114);
        puVar4 = DAT_3570fd28;
        if (puVar14 != (undefined1 *)0x0) {
          puVar4 = puVar14;
          iVar6 = *(int *)(puVar14 + 4);
          if (1 < *(int *)(puVar14 + 4) - iVar3) {
            puVar4 = DAT_3570fd28;
            iVar6 = iVar3;
LAB_356f5e08:
            *(undefined1 **)(puVar11 + 0x114) = puVar14;
            pcVar7 = _DAT_6ae1fdd8;
            *(int *)(puVar11 + 4) = iVar6 + 1;
            *(undefined1 **)(puVar4 + 0x114) = puVar11;
            goto LAB_356f59a4;
          }
          while (puVar14 = *(undefined1 **)(puVar4 + 0x114), iVar3 = iVar6,
                puVar14 != (undefined1 *)0x0) {
            if (1 < *(int *)(puVar14 + 4) - iVar6) goto LAB_356f5e08;
            puVar4 = puVar14;
            iVar6 = *(int *)(puVar14 + 4);
          }
        }
        *(undefined4 *)(puVar11 + 0x114) = 0;
        *(int *)(puVar11 + 4) = iVar3 + 1;
        pcVar7 = _DAT_6ae1fdd8;
        *(undefined1 **)(puVar4 + 0x114) = puVar11;
        goto LAB_356f59a4;
      }
      *(undefined1 **)(puVar11 + 0x114) = DAT_3570fd28;
      *(undefined4 *)(puVar11 + 4) = 0x10;
      DAT_3570fd28 = puVar11;
      if (pcVar7 != (char *)0x0) goto LAB_356f59b4;
LAB_356f5310:
      if (puVar11 == (undefined1 *)0x0) {
LAB_356f5f7c:
        iVar3 = -0x140008;
        goto LAB_356f52a8;
      }
    }
    iVar3 = 1 - param_3;
    puVar4 = puVar11 + 0x10;
    local_a50 = (char *)0x0;
    if (1 < param_3) {
      iVar3 = 0;
    }
    if (iVar3 == 0) {
      iVar6 = sqlite3_open_v2(param_1,puVar4,6,0);
      if (iVar6 == 0) goto LAB_356f5bdc;
      pcVar7 = "RW";
LAB_356f535c:
      param0 = acStack_a4c + 0xc;
      pcVar5 = (char *)sqlite3_errmsg(*(undefined4 *)(puVar11 + 0x10));
      snprintf(param0,0x100,"sqlite3_open_v2(<%s>, %s) failed with  err=(%i): <<%s>>",param_1,pcVar7
               ,iVar6,pcVar5);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_sql_open");
          dlt_user_log_write_string(auStack_840,param0);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar3 = sqlite3_close(*(undefined4 *)(puVar11 + 0x10));
      if (((iVar3 != 0) &&
          (snprintf(param0,0x100,"sqlite3_close failed with err=(%d)",iVar3),
          _DAT_6ae1fdd8 != (char *)0x0)) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (iVar3 < 1) goto LAB_356f5410;
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        goto LAB_356f5dbc;
      }
      goto LAB_356f5410;
    }
    iVar6 = sqlite3_open_v2(param_1,puVar4,1);
    if (iVar6 != 0) {
      pcVar7 = "RO";
      goto LAB_356f535c;
    }
LAB_356f5bdc:
    sqlite3_busy_timeout(*(undefined4 *)(puVar11 + 0x10),5000);
    if (iVar3 == 0) {
      local_940 = 'P';
      register0x00000021 = 'R';
      register0x00000022 = 'A';
      register0x00000023 = 'G';
      acStack_93f[3] = 'M';
      acStack_93f[4] = 'A';
      acStack_93f[5] = ' ';
      acStack_93f[6] = 'i';
      acStack_938[0] = 'n';
      acStack_938[1] = 't';
      acStack_938[2] = 'e';
      acStack_938[3] = 'g';
      acStack_934[0] = 'r';
      acStack_934[1] = 'i';
      acStack_934[2] = 't';
      acStack_934[3] = 'y';
      acStack_930[0] = '_';
      acStack_930[1] = 'c';
      acStack_930[2] = 'h';
      acStack_930[3] = 'e';
      uStack_92c = 0x6b63;
      local_92a = 0;
      iVar3 = sqlite3_exec(*(undefined4 *)(puVar11 + 0x10),&local_940,0,0,&local_a50);
      if (iVar3 != 0xb) goto LAB_356f5c50;
      pcVar7 = local_a50;
      if (local_a50 == (char *)0x0) {
        pcVar7 = "!! null !!";
      }
      pcVar5 = acStack_a4c + 0xc;
      snprintf(pcVar5,0x100,"PRAGMA integrity_check for database %s failed with  err=(%i): <<%s>>",
               param_1,0xb,pcVar7);
      if (((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) &&
         (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"lldb_sql_open");
        dlt_user_log_write_string(auStack_840,pcVar5);
        dlt_user_log_write_finish(auStack_840);
      }
      sqlite3_free(local_a50);
      iVar3 = sqlite3_close(*(undefined4 *)(puVar11 + 0x10));
      if (((iVar3 != 0) &&
          (snprintf(pcVar5,0x100,"sqlite3_close failed with err=(%d)",iVar3),
          _DAT_6ae1fdd8 != (char *)0x0)) &&
         (('\x01' < *_DAT_6ae1fdd8 &&
          (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2), 0 < iVar3)))) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"lldb_sql_open");
        dlt_user_log_write_string(auStack_840,pcVar5);
        dlt_user_log_write_finish(auStack_840);
      }
      iVar3 = remove(param_1);
      if (iVar3 < 0) {
        piVar12 = __errno_location();
        pcVar7 = strerror(*piVar12);
        snprintf(pcVar5,0x100,"Failed to delete corrupted database %s . Error :(%s)",param_1,pcVar7)
        ;
        if ((_DAT_6ae1fdd8 == (char *)0x0) || (*_DAT_6ae1fdd8 < '\x02')) goto LAB_356f5410;
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (iVar3 < 1) goto LAB_356f5410;
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
LAB_356f5dbc:
        dlt_user_log_write_string(auStack_840,"lldb_sql_open");
        dlt_user_log_write_string(auStack_840,acStack_a4c + 0xc);
        dlt_user_log_write_finish(auStack_840);
      }
      else {
        iVar3 = sqlite3_open_v2(param_1,puVar4,6,0);
        if (iVar3 == 0) {
          sqlite3_busy_timeout(*(undefined4 *)(puVar11 + 0x10),5000);
          goto LAB_356f5c50;
        }
        pcVar7 = (char *)sqlite3_errmsg();
        snprintf(pcVar5,0x100,"sqlite3_open_v2(<%s>, %s) failed with  err=(%i): <<%s>>",param_1,"RW"
                 ,iVar3,pcVar7);
        if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            dlt_user_log_write_string(auStack_840,"lldb_sql_open");
            dlt_user_log_write_string(auStack_840,pcVar5);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar3 = sqlite3_close(*(undefined4 *)(puVar11 + 0x10));
        if (((iVar3 != 0) &&
            (snprintf(pcVar5,0x100,"sqlite3_close failed with err=(%d)",iVar3),
            _DAT_6ae1fdd8 != (char *)0x0)) && ('\x01' < *_DAT_6ae1fdd8)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            goto LAB_356f5dbc;
          }
        }
      }
    }
    else {
LAB_356f5c50:
      local_a5c = &local_a50;
      snprintf(&local_940,0x100,
               "CREATE TABLE IF NOT EXISTS %s (%s TEXT PRIMARY KEY, %s INTEGER, %s BLOB)","LocalDB",
               "ResourceID","DataSize","Data");
      iVar3 = sqlite3_exec(*(undefined4 *)(puVar11 + 0x10),&local_940,0,0,local_a5c);
      if (iVar3 == 0) {
        *(int *)(puVar11 + 8) = param_2;
        *puVar11 = 1;
        *(undefined4 *)(puVar11 + 0xc) = 1;
        strncpy(puVar11 + 0x14,param_1,0xff);
        iVar3 = *(int *)(puVar11 + 4);
        goto LAB_356f52a8;
      }
      pcVar7 = local_a50;
      if (local_a50 == (char *)0x0) {
        pcVar7 = "!! null !!";
      }
      pcVar5 = acStack_a4c + 0xc;
      snprintf(pcVar5,0x100,"Can\'t create table err=(%i): <<%s>>",iVar3,pcVar7);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_sql_open");
          dlt_user_log_write_string(auStack_840,pcVar5);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      sqlite3_free(local_a50);
      iVar3 = sqlite3_close(*(undefined4 *)(puVar11 + 0x10));
      if (((iVar3 != 0) &&
          (snprintf(pcVar5,0x100,"sqlite3_close failed with err=(%d)",iVar3),
          _DAT_6ae1fdd8 != (char *)0x0)) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          goto LAB_356f5dbc;
        }
      }
    }
LAB_356f5410:
    FUN_356f2120(*(undefined4 *)(puVar11 + 4));
    iVar3 = -0x14ffff;
    if (_DAT_6ae1fdd8 != (char *)0x0) goto LAB_356f542c;
LAB_356f57c8:
    if (DAT_3570fd44 == 0) {
      dlt_unregister_context((undefined *)0x6ae1fdd0);
    }
  }
  FUN_356f2350();
  return iVar3;
}



//==== pers_lldb_close @ 356f662c size=904

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pers_lldb_close(int param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  char local_a38 [4];
  char acStack_a34 [4];
  char acStack_a30 [4];
  undefined1 local_a2c;
  undefined1 auStack_a2b [243];
  char acStack_938 [256];
  undefined1 auStack_838 [2076];
  
  local_a38[0] = 'i';
  local_a38[1] = 'n';
  local_a38[2] = 'v';
  local_a38[3] = 'a';
  acStack_a34[0] = 'l';
  acStack_a34[1] = 'i';
  acStack_a34[2] = 'd';
  acStack_a34[3] = ' ';
  acStack_a30[0] = 'p';
  acStack_a30[1] = 'a';
  acStack_a30[2] = 't';
  acStack_a30[3] = 'h';
  local_a2c = 0;
  memset(auStack_a2b,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,5);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_838,"[persComLLDB]");
      dlt_user_log_write_string(auStack_838,"pers_lldb_close");
      dlt_user_log_write_string(auStack_838,":");
      dlt_user_log_write_string(auStack_838,"handlerDB=");
      dlt_user_log_write_int(auStack_838,param_1);
      dlt_user_log_write_string(auStack_838,&DAT_357024f4);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  if (param_1 < 0) {
    bVar1 = false;
    iVar2 = -0x140001;
joined_r0x356f67b8:
    if (_DAT_6ae1fdd8 != (char *)0x0) {
LAB_356f66bc:
      if ('\x01' < *_DAT_6ae1fdd8) {
        uVar4 = 2;
LAB_356f66cc:
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,uVar4);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_838,"[persComLLDB]");
          dlt_user_log_write_string(auStack_838,"pers_lldb_close");
          dlt_user_log_write_string(auStack_838,":");
          dlt_user_log_write_string(auStack_838,"handlerDB=");
          dlt_user_log_write_int(auStack_838,param_1);
          dlt_user_log_write_string(auStack_838,"<<");
          dlt_user_log_write_string(auStack_838,local_a38);
          dlt_user_log_write_string(auStack_838,&DAT_35702324);
          dlt_user_log_write_string(auStack_838,"retval=<");
          dlt_user_log_write_int(auStack_838,iVar2);
          dlt_user_log_write_string(auStack_838,">");
          dlt_user_log_write_finish(auStack_838);
        }
        if (!bVar1) {
          return iVar2;
        }
        if (iVar2 != 0) goto LAB_356f68d0;
        goto LAB_356f68ac;
      }
    }
    if (!bVar1) {
      return iVar2;
    }
  }
  else {
    iVar2 = FUN_356f1db0();
    if (iVar2 == 0) {
      bVar1 = false;
LAB_356f66b0:
      iVar2 = -0x14ffff;
      goto joined_r0x356f67b8;
    }
    iVar2 = FUN_356f1bd4(param_1);
    if (iVar2 == 0) {
      bVar1 = true;
      goto LAB_356f66b0;
    }
    strncpy(local_a38,(char *)(iVar2 + 0x14),0xff);
    iVar3 = sqlite3_close(*(undefined4 *)(iVar2 + 0x10));
    if (iVar3 != 0) {
      snprintf(acStack_938,0x100,"sqlite3_close failed with err=(%d)",iVar3);
      if (_DAT_6ae1fdd8 != (char *)0x0) {
        if ('\x01' < *_DAT_6ae1fdd8) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_838,"[persComLLDB]");
            dlt_user_log_write_string(auStack_838,"lldb_sql_close");
            dlt_user_log_write_string(auStack_838,acStack_938);
            dlt_user_log_write_finish(auStack_838);
          }
        }
        goto LAB_356f6918;
      }
LAB_356f69a8:
      iVar2 = -0x14ffff;
      goto LAB_356f68d0;
    }
    iVar2 = FUN_356f2120(*(undefined4 *)(iVar2 + 4));
    if (iVar2 == 0) {
LAB_356f6918:
      if (_DAT_6ae1fdd8 == (char *)0x0) goto LAB_356f69a8;
      bVar1 = true;
      iVar2 = -0x14ffff;
      goto LAB_356f66bc;
    }
    if (_DAT_6ae1fdd8 != (char *)0x0) {
      iVar2 = 0;
      if (*_DAT_6ae1fdd8 < '\x05') goto LAB_356f68ac;
      bVar1 = true;
      uVar4 = 5;
      goto LAB_356f66cc;
    }
    iVar2 = 0;
LAB_356f68ac:
    if ((DAT_3570fd44 != 0) && (DAT_3570fd44 = DAT_3570fd44 + -1, DAT_3570fd44 == 0)) {
      dlt_unregister_context((undefined *)0x6ae1fdd0);
    }
  }
LAB_356f68d0:
  FUN_356f2350();
  return iVar2;
}



//==== pers_lldb_write_key @ 356f6a00 size=1704

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pers_lldb_write_key(uint param_1,int param_2,int param_3,int param_4,int param_5)

{
  uint uVar1;
  int iVar2;
  int iVar3;
  char local_940 [4];
  char acStack_93c [4];
  char acStack_938 [4];
  undefined1 local_934;
  undefined1 auStack_933 [243];
  undefined1 auStack_840 [2080];
  
  if (param_2 != 0) {
    if (param_2 != 1) {
      return -0x140001;
    }
    local_940[0] = 'i';
    local_940[1] = 'n';
    local_940[2] = 'v';
    local_940[3] = 'a';
    acStack_93c[0] = 'l';
    acStack_93c[1] = 'i';
    acStack_93c[2] = 'd';
    acStack_93c[3] = ' ';
    acStack_938[0] = 'p';
    acStack_938[1] = 'a';
    acStack_938[2] = 't';
    acStack_938[3] = 'h';
    local_934 = 0;
    memset(auStack_933,0,0xf2);
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"lldb_gen_setDataInLocalDB");
        dlt_user_log_write_string(auStack_840,":");
        dlt_user_log_write_string(auStack_840,"dbHandler=");
        dlt_user_log_write_int(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840,"key=<<");
        dlt_user_log_write_string(auStack_840,param_3);
        dlt_user_log_write_string(auStack_840,&DAT_35702324);
        dlt_user_log_write_string(auStack_840,"size<<");
        dlt_user_log_write_int(auStack_840,param_5);
        dlt_user_log_write_string(auStack_840,">> ...");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    uVar1 = ~param_1 >> 0x1f;
    if (param_3 == 0) {
      uVar1 = 0;
    }
    if (uVar1 != 0) {
      iVar3 = 0;
      if (param_4 != 0) {
        iVar3 = param_5;
      }
      if ((param_4 != 0 && param_5 != 0) && -1 < iVar3) {
        iVar3 = FUN_356f1db0();
        if (iVar3 == 0) {
          iVar3 = -0x14ffff;
          goto LAB_356f2b08;
        }
        iVar3 = FUN_356f1bd4(param_1);
        if (iVar3 == 0) {
          iVar3 = -0x140001;
        }
        else {
          iVar2 = *(int *)(iVar3 + 8);
          strncpy(local_940,(char *)(iVar3 + 0x14),0xff);
          if (iVar2 == 1) {
            iVar2 = FUN_356f2450(*(undefined4 *)(iVar3 + 0x10),param_3,param_4,param_5);
            FUN_356f28a4((char *)(iVar3 + 0x14));
            iVar3 = param_5;
            if (-1 < iVar2) goto LAB_356f2d9c;
          }
          iVar3 = -0x14ffff;
        }
LAB_356f2d9c:
        FUN_356f2350();
        goto LAB_356f2b08;
      }
    }
    iVar3 = -0x140001;
LAB_356f2b08:
    if (_DAT_6ae1fdd8 != (char *)0x0) {
      if (iVar3 < 0) {
        if (*_DAT_6ae1fdd8 < '\x02') {
          return iVar3;
        }
      }
      else if (*_DAT_6ae1fdd8 < '\x05') {
        return iVar3;
      }
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"lldb_gen_setDataInLocalDB");
        dlt_user_log_write_string(auStack_840,":");
        dlt_user_log_write_string(auStack_840,"dbHandler=");
        dlt_user_log_write_int(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840,"<<");
        dlt_user_log_write_string(auStack_840,local_940);
        dlt_user_log_write_string(auStack_840,&DAT_35702324);
        dlt_user_log_write_string(auStack_840,"key=<<");
        dlt_user_log_write_string(auStack_840,param_3);
        dlt_user_log_write_string(auStack_840,&DAT_35702324);
        dlt_user_log_write_string(auStack_840,"size<<");
        dlt_user_log_write_int(auStack_840,param_5);
        dlt_user_log_write_string(auStack_840,&DAT_35702324);
        dlt_user_log_write_string(auStack_840,"retval=<");
        dlt_user_log_write_int(auStack_840,iVar3);
        dlt_user_log_write_string(auStack_840,">");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return iVar3;
  }
  local_940[0] = 'i';
  local_940[1] = 'n';
  local_940[2] = 'v';
  local_940[3] = 'a';
  acStack_93c[0] = 'l';
  acStack_93c[1] = 'i';
  acStack_93c[2] = 'd';
  acStack_93c[3] = ' ';
  acStack_938[0] = 'p';
  acStack_938[1] = 'a';
  acStack_938[2] = 't';
  acStack_938[3] = 'h';
  local_934 = 0;
  memset(auStack_933,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_setDataInRCT");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"key=<<");
      dlt_user_log_write_string(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,">>...");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  uVar1 = ~param_1 >> 0x1f;
  if (param_3 == 0) {
    uVar1 = 0;
  }
  if ((uVar1 == 0) || (param_4 == 0)) {
    iVar3 = -0x140001;
    goto joined_r0x356f2f40;
  }
  iVar3 = FUN_356f1db0();
  if (iVar3 == 0) {
    iVar3 = -0x14ffff;
    goto joined_r0x356f2f40;
  }
  iVar3 = FUN_356f1bd4(param_1);
  if (iVar3 == 0) {
    iVar3 = -0x140001;
  }
  else {
    iVar2 = *(int *)(iVar3 + 8);
    strncpy(local_940,(char *)(iVar3 + 0x14),0xff);
    if (iVar2 == 0) {
      iVar2 = FUN_356f2450(*(undefined4 *)(iVar3 + 0x10),param_3,param_4,0xd4);
      FUN_356f28a4((char *)(iVar3 + 0x14));
      if (-1 < iVar2) {
        iVar3 = 0xd4;
        goto LAB_356f2f14;
      }
    }
    iVar3 = -0x14ffff;
  }
LAB_356f2f14:
  FUN_356f2350();
joined_r0x356f2f40:
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    if (iVar3 < 0) {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return iVar3;
      }
    }
    else if (*_DAT_6ae1fdd8 < '\x05') {
      return iVar3;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_setDataInRCT");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,local_940);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"key=<<");
      dlt_user_log_write_string(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,iVar3);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
      return iVar3;
    }
  }
  return iVar3;
}



//==== pers_lldb_read_key @ 356f6a48 size=1692

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint pers_lldb_read_key(uint param_1,int param_2,int param_3,int param_4,int param_5)

{
  uint uVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  int iVar5;
  char local_940 [4];
  char acStack_93c [4];
  char local_938 [4];
  undefined4 local_934;
  char acStack_930 [4];
  undefined1 local_92c;
  undefined1 auStack_92b [235];
  undefined1 auStack_840 [8];
  undefined1 auStack_838 [2072];
  
  if (param_2 == 0) {
    local_938[0] = 'i';
    local_938[1] = 'n';
    local_938[2] = 'v';
    local_938[3] = 'a';
    local_934._0_1_ = 'l';
    local_934._1_1_ = 'i';
    local_934._2_1_ = 'd';
    local_934._3_1_ = ' ';
    acStack_930[0] = 'p';
    acStack_930[1] = 'a';
    acStack_930[2] = 't';
    acStack_930[3] = 'h';
    local_92c = 0;
    memset(auStack_92b,0,0xf2);
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,5);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"[persComLLDB]");
        dlt_user_log_write_string(auStack_838,"lldb_gen_getDataFromRCT");
        dlt_user_log_write_string(auStack_838,":");
        dlt_user_log_write_string(auStack_838,"dbHandler=");
        dlt_user_log_write_int(auStack_838,param_1);
        dlt_user_log_write_string(auStack_838,"key=<<");
        dlt_user_log_write_string(auStack_838,param_3);
        dlt_user_log_write_string(auStack_838,">> ...");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    uVar1 = ~param_1 >> 0x1f;
    if (param_3 == 0) {
      uVar1 = 0;
    }
    if ((uVar1 == 0) || (param_4 == 0)) {
      uVar1 = 0xffebffff;
    }
    else {
      iVar2 = FUN_356f1db0();
      if (iVar2 == 0) {
        uVar1 = 0xffeb0001;
      }
      else {
        iVar2 = FUN_356f1bd4(param_1);
        if (iVar2 == 0) {
          uVar1 = 0xffebffff;
        }
        else {
          iVar5 = *(int *)(iVar2 + 8);
          strncpy(local_938,(char *)(iVar2 + 0x14),0xff);
          if (iVar5 == 0) {
            uVar1 = FUN_356f3ec4(*(undefined4 *)(iVar2 + 0x10),param_3,param_4,0xd4);
          }
          else {
            uVar1 = 0xffeb0001;
          }
        }
        FUN_356f2350();
      }
    }
    if (_DAT_6ae1fdd8 != (char *)0x0) {
      uVar4 = uVar1 >> 0x1f;
      if (uVar1 == 0xffebfffd) {
        uVar4 = 0;
      }
      if (uVar4 == 0) {
        if (*_DAT_6ae1fdd8 < '\x05') {
          return uVar1;
        }
        uVar3 = 5;
      }
      else {
        if (*_DAT_6ae1fdd8 < '\x02') {
          return uVar1;
        }
        uVar3 = 2;
      }
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,uVar3);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"[persComLLDB]");
        dlt_user_log_write_string(auStack_838,"lldb_gen_getDataFromRCT");
        dlt_user_log_write_string(auStack_838,":");
        dlt_user_log_write_string(auStack_838,"dbHandler=");
        dlt_user_log_write_int(auStack_838,param_1);
        dlt_user_log_write_string(auStack_838,"<<");
        dlt_user_log_write_string(auStack_838,local_938);
        dlt_user_log_write_string(auStack_838,&DAT_35702324);
        dlt_user_log_write_string(auStack_838,"key=<<");
        dlt_user_log_write_string(auStack_838,param_3);
        dlt_user_log_write_string(auStack_838,&DAT_35702324);
        dlt_user_log_write_string(auStack_838,"retval=<");
        dlt_user_log_write_int(auStack_838,uVar1);
        dlt_user_log_write_string(auStack_838,">");
        dlt_user_log_write_finish(auStack_838);
        return uVar1;
      }
    }
    return uVar1;
  }
  if (param_2 != 1) {
    return 0xffebffff;
  }
  local_940[0] = 'i';
  local_940[1] = 'n';
  local_940[2] = 'v';
  local_940[3] = 'a';
  acStack_93c[0] = 'l';
  acStack_93c[1] = 'i';
  acStack_93c[2] = 'd';
  acStack_93c[3] = ' ';
  local_938[0] = 'p';
  local_938[1] = 'a';
  local_938[2] = 't';
  local_938[3] = 'h';
  local_934 = local_934 & 0xffffff00;
  memset((void *)((int)&local_934 + 1),0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getDataFromLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"key=<<");
      dlt_user_log_write_string(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"bufsize=<<");
      dlt_user_log_write_int(auStack_840,param_5);
      dlt_user_log_write_string(auStack_840,">> ... ");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  uVar1 = ~param_1 >> 0x1f;
  if (param_3 == 0) {
    uVar1 = 0;
  }
  if (uVar1 != 0) {
    iVar2 = 0;
    if (param_4 != 0) {
      iVar2 = param_5;
    }
    if ((param_4 != 0 && param_5 != 0) && -1 < iVar2) {
      iVar2 = FUN_356f1db0();
      if (iVar2 == 0) {
        uVar1 = 0xffeb0001;
      }
      else {
        iVar2 = FUN_356f1bd4(param_1);
        if (iVar2 == 0) {
          uVar1 = 0xffebffff;
        }
        else {
          iVar5 = *(int *)(iVar2 + 8);
          strncpy(local_940,(char *)(iVar2 + 0x14),0xff);
          if (iVar5 == 1) {
            uVar1 = FUN_356f3ec4(*(undefined4 *)(iVar2 + 0x10),param_3,param_4,param_5);
          }
          else {
            uVar1 = 0xffeb0001;
          }
        }
        FUN_356f2350();
      }
      goto LAB_356f4444;
    }
  }
  uVar1 = 0xffebffff;
LAB_356f4444:
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    uVar4 = uVar1 >> 0x1f;
    if (uVar1 == 0xffebfffd) {
      uVar4 = 0;
    }
    if (uVar4 == 0) {
      if (*_DAT_6ae1fdd8 < '\x05') {
        return uVar1;
      }
      uVar3 = 5;
    }
    else {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return uVar1;
      }
      uVar3 = 2;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,uVar3);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getDataFromLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,local_940);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"key=<<");
      dlt_user_log_write_string(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"bufsize=<<");
      dlt_user_log_write_int(auStack_840,param_5);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,uVar1);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return uVar1;
}



//==== pers_lldb_get_key_size @ 356f6a90 size=756

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint pers_lldb_get_key_size(uint param_1,int param_2,int param_3)

{
  uint uVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  uint uVar5;
  char local_938 [4];
  char acStack_934 [4];
  char acStack_930 [4];
  undefined1 local_92c;
  undefined1 auStack_92b [243];
  undefined1 auStack_838 [2076];
  
  if (param_2 != 1) {
    return 0xffebffff;
  }
  local_938[0] = 'i';
  local_938[1] = 'n';
  local_938[2] = 'v';
  local_938[3] = 'a';
  acStack_934[0] = 'l';
  acStack_934[1] = 'i';
  acStack_934[2] = 'd';
  acStack_934[3] = ' ';
  acStack_930[0] = 'p';
  acStack_930[1] = 'a';
  acStack_930[2] = 't';
  acStack_930[3] = 'h';
  local_92c = 0;
  memset(auStack_92b,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,5);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_838,"[persComLLDB]");
      dlt_user_log_write_string(auStack_838,"lldb_gen_getKeySizeFromLocalDB");
      dlt_user_log_write_string(auStack_838,":");
      dlt_user_log_write_string(auStack_838,"dbHandler=");
      dlt_user_log_write_int(auStack_838,param_1);
      dlt_user_log_write_string(auStack_838,"key=<<");
      dlt_user_log_write_string(auStack_838,param_3);
      dlt_user_log_write_string(auStack_838,">> ...");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  uVar1 = ~param_1 >> 0x1f;
  if (param_3 == 0) {
    uVar1 = 0;
  }
  if (uVar1 == 0) {
    uVar1 = 0xffebffff;
  }
  else {
    iVar2 = FUN_356f1db0();
    if (iVar2 == 0) {
      uVar1 = 0xffeb0001;
    }
    else {
      iVar2 = FUN_356f1bd4(param_1);
      if (iVar2 == 0) {
        uVar1 = 0xffebffff;
      }
      else {
        iVar4 = *(int *)(iVar2 + 8);
        strncpy(local_938,(char *)(iVar2 + 0x14),0xff);
        if (iVar4 == 1) {
          uVar1 = FUN_356f3160(*(undefined4 *)(iVar2 + 0x10),param_3);
        }
        else {
          uVar1 = 0xffeb0001;
        }
      }
      FUN_356f2350();
    }
  }
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    uVar5 = uVar1 >> 0x1f;
    if (uVar1 == 0xffebfffd) {
      uVar5 = 0;
    }
    if (uVar5 == 0) {
      if (*_DAT_6ae1fdd8 < '\x05') {
        return uVar1;
      }
      uVar3 = 5;
    }
    else {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return uVar1;
      }
      uVar3 = 2;
    }
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,uVar3);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_838,"[persComLLDB]");
      dlt_user_log_write_string(auStack_838,"lldb_gen_getKeySizeFromLocalDB");
      dlt_user_log_write_string(auStack_838,":");
      dlt_user_log_write_string(auStack_838,"dbHandler=");
      dlt_user_log_write_int(auStack_838,param_1);
      dlt_user_log_write_string(auStack_838,"<<");
      dlt_user_log_write_string(auStack_838,local_938);
      dlt_user_log_write_string(auStack_838,&DAT_35702324);
      dlt_user_log_write_string(auStack_838,"key=<<");
      dlt_user_log_write_string(auStack_838,param_3);
      dlt_user_log_write_string(auStack_838,&DAT_35702324);
      dlt_user_log_write_string(auStack_838,"retval=<");
      dlt_user_log_write_int(auStack_838,uVar1);
      dlt_user_log_write_string(auStack_838,">");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  return uVar1;
}



//==== pers_lldb_delete_key @ 356f6aa8 size=1484

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint pers_lldb_delete_key(uint param_1,uint param_2,char *param_3)

{
  int iVar1;
  int iVar2;
  char *pcVar3;
  uint uVar4;
  undefined4 uVar5;
  uint uVar6;
  undefined4 local_b44;
  char local_b40 [4];
  char acStack_b3c [4];
  char acStack_b38 [4];
  undefined1 local_b34;
  undefined1 auStack_b33 [243];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  if (1 < param_2) {
    return 0xffebffff;
  }
  local_b40[0] = 'i';
  local_b40[1] = 'n';
  local_b40[2] = 'v';
  local_b40[3] = 'a';
  acStack_b3c[0] = 'l';
  acStack_b3c[1] = 'i';
  acStack_b3c[2] = 'd';
  acStack_b3c[3] = ' ';
  acStack_b38[0] = 'p';
  acStack_b38[1] = 'a';
  acStack_b38[2] = 't';
  acStack_b38[3] = 'h';
  local_b34 = 0;
  memset(auStack_b33,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_deleteDataFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"handlerDB=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"key=<<");
      dlt_user_log_write_string(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,">>...");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  uVar4 = ~param_1 >> 0x1f;
  if (param_3 == (char *)0x0) {
    uVar4 = 0;
  }
  if ((uVar4 == 0) || (iVar1 = FUN_356f1db0(), iVar1 == 0)) {
    uVar4 = 0xffeb0001;
    goto LAB_356f3920;
  }
  iVar1 = FUN_356f1bd4(param_1);
  if (iVar1 == 0) {
    uVar4 = 0xffeb0001;
  }
  else {
    strncpy(local_b40,(char *)(iVar1 + 0x14),0xff);
    uVar5 = *(undefined4 *)(iVar1 + 0x10);
    local_b44 = 0;
    uVar4 = FUN_356f3160(uVar5,param_3);
    if ((int)uVar4 < 0) {
      snprintf(acStack_940,0x100,"lldb_sql_getKeySize(%s) failed",param_3);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_sql_deleteKey");
          dlt_user_log_write_string(auStack_840,acStack_940);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      uVar6 = snprintf(acStack_a40,0x100,"DELETE FROM %s WHERE %s=\'%s\';","LocalDB","ResourceID",
                       param_3);
      if (uVar6 < 0x100) {
        iVar2 = sqlite3_prepare(uVar5,acStack_a40,uVar6 + 1,&local_b44,0);
        if (iVar2 == 0) {
          iVar2 = sqlite3_step(local_b44);
          if (iVar2 == 0x65) goto LAB_356f3af4;
          pcVar3 = (char *)sqlite3_errmsg(uVar5);
          snprintf(acStack_940,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar2,pcVar3);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar2) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
              goto LAB_356f3d80;
            }
          }
        }
        else {
          pcVar3 = (char *)sqlite3_errmsg(uVar5);
          snprintf(acStack_940,0x100,"sqlite3_prepare failed with err=(%i): <<%s>>",iVar2,pcVar3);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar2) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
LAB_356f3d80:
              dlt_user_log_write_string(auStack_840,"lldb_sql_deleteKey");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        uVar4 = 0xffeb0001;
      }
      else {
        uVar4 = 0xffebfffc;
      }
LAB_356f3af4:
      iVar2 = sqlite3_finalize(local_b44);
      if (iVar2 != 0) {
        pcVar3 = (char *)sqlite3_errmsg(uVar5);
        snprintf(acStack_940,0x100,"WARNING!!! sqlite3_finalize failed with err=(%i): <<%s>>",iVar2,
                 pcVar3);
        if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x02' < *_DAT_6ae1fdd8)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,3);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            dlt_user_log_write_string(auStack_840,"lldb_sql_deleteKey");
            dlt_user_log_write_string(auStack_840,acStack_940);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
    }
    FUN_356f28a4((char *)(iVar1 + 0x14));
  }
  FUN_356f2350();
LAB_356f3920:
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    uVar6 = uVar4 >> 0x1f;
    if (uVar4 == 0xffebfffd) {
      uVar6 = 0;
    }
    if (uVar6 == 0) {
      if (*_DAT_6ae1fdd8 < '\x05') {
        return uVar4;
      }
      uVar5 = 5;
    }
    else {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return uVar4;
      }
      uVar5 = 2;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,uVar5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_deleteDataFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"handlerDB=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"key=<<");
      dlt_user_log_write_string(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,local_b40);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,uVar4);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return uVar4;
}



//==== pers_lldb_get_size_keys_list @ 356f6ac0 size=28

/* WARNING: Removing unreachable block (ram,0x356f4f0c) */
/* WARNING: Removing unreachable block (ram,0x356f4f48) */
/* WARNING: Removing unreachable block (ram,0x356f5038) */
/* WARNING: Removing unreachable block (ram,0x356f5174) */
/* WARNING: Removing unreachable block (ram,0x356f5060) */
/* WARNING: Removing unreachable block (ram,0x356f50c4) */
/* WARNING: Removing unreachable block (ram,0x356f506c) */
/* WARNING: Removing unreachable block (ram,0x356f5088) */
/* WARNING: Removing unreachable block (ram,0x356f50b4) */
/* WARNING: Removing unreachable block (ram,0x356f4f54) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pers_lldb_get_size_keys_list(int param_1,uint param_2)

{
  int iVar1;
  uint uVar2;
  size_t sVar3;
  undefined4 uVar4;
  char *pcVar5;
  bool bVar6;
  undefined4 uVar7;
  int iVar8;
  int iStack_b68;
  undefined4 uStack_b44;
  char acStack_b40 [4];
  char acStack_b3c [4];
  char acStack_b38 [4];
  undefined1 uStack_b34;
  undefined1 auStack_b33 [243];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  if (1 < param_2) {
    return -0x140001;
  }
  acStack_b40[0] = 'i';
  acStack_b40[1] = 'n';
  acStack_b40[2] = 'v';
  acStack_b40[3] = 'a';
  acStack_b3c[0] = 'l';
  acStack_b3c[1] = 'i';
  acStack_b3c[2] = 'd';
  acStack_b3c[3] = ' ';
  acStack_b38[0] = 'p';
  acStack_b38[1] = 'a';
  acStack_b38[2] = 't';
  acStack_b38[3] = 'h';
  uStack_b34 = 0;
  memset(auStack_b33,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar8 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar8) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      pcVar5 = "RCT";
      if (param_2 != 0) {
        pcVar5 = "DB";
      }
      dlt_user_log_write_string(auStack_840,pcVar5);
      dlt_user_log_write_string(auStack_840,"buffer=");
      dlt_user_log_write_uint(auStack_840,0);
      dlt_user_log_write_string(auStack_840,"size=");
      dlt_user_log_write_int(auStack_840,0);
      dlt_user_log_write_string(auStack_840,&DAT_357024f4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (param_1 < 0) {
    iVar8 = -0x140001;
  }
  else {
    iVar8 = FUN_356f1db0();
    if (iVar8 == 0) {
      iVar8 = -0x14ffff;
    }
    else {
      iVar8 = FUN_356f1bd4(param_1);
      if (iVar8 == 0) {
        iVar8 = -0x140001;
      }
      else if (*(uint *)(iVar8 + 8) == param_2) {
        strncpy(acStack_b40,(char *)(iVar8 + 0x14),0xff);
        uVar7 = *(undefined4 *)(iVar8 + 0x10);
        uStack_b44 = 0;
        uVar2 = snprintf(acStack_a40,0x100,"SELECT * FROM %s ;","LocalDB");
        if (uVar2 < 0x100) {
          iVar8 = sqlite3_prepare(uVar7,acStack_a40,uVar2 + 1,&uStack_b44,0);
          if (iVar8 == 0) {
            bVar6 = true;
            iStack_b68 = 0;
            while (iVar8 = -0x14ffff, bVar6) {
              iVar8 = sqlite3_step(uStack_b44);
              if (iVar8 == 100) {
                pcVar5 = (char *)sqlite3_column_text(uStack_b44,0);
                sVar3 = strlen(pcVar5);
                if ((int)sVar3 < 1) {
                  bVar6 = true;
                }
                else {
                  bVar6 = true;
                  iStack_b68 = iStack_b68 + 1 + sVar3;
                }
              }
              else {
                if (iVar8 == 0x65) {
                  iVar8 = iStack_b68;
                  break;
                }
                uVar4 = sqlite3_errmsg(uVar7);
                snprintf(acStack_940,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar8,uVar4);
                bVar6 = false;
                if (_DAT_6ae1fdd8 != (char *)0x0) {
                  if ('\x01' < *_DAT_6ae1fdd8) {
                    iVar8 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
                    if (0 < iVar8) {
                      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                      dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                      dlt_user_log_write_string(auStack_840,acStack_940);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  bVar6 = false;
                }
              }
            }
          }
          else {
            uVar4 = sqlite3_errmsg(uVar7);
            snprintf(acStack_940,0x100,"sqlite3_prepare failed with err=(%i): <<%s>>",iVar8,uVar4);
            if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
              iVar8 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
              if (0 < iVar8) {
                dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                dlt_user_log_write_string(auStack_840,acStack_940);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar8 = -0x14ffff;
          }
        }
        else {
          iVar8 = -0x140004;
        }
        iVar1 = sqlite3_finalize(uStack_b44);
        if (iVar1 != 0) {
          uVar7 = sqlite3_errmsg(uVar7);
          snprintf(acStack_940,0x100,"sqlite3_finalize failed with err=(%i): <<%s>>",iVar1,uVar7);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
              dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
      }
      else {
        strncpy(acStack_b40,(char *)(iVar8 + 0x14),0xff);
        iVar8 = -0x14ffff;
      }
      FUN_356f2350();
    }
  }
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    if (iVar8 < 0) {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return iVar8;
      }
    }
    else if (*_DAT_6ae1fdd8 < '\x05') {
      return iVar8;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      pcVar5 = "RCT";
      if (param_2 != 0) {
        pcVar5 = "DB";
      }
      dlt_user_log_write_string(auStack_840,pcVar5);
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,acStack_b40);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,iVar8);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return iVar8;
}



//==== pers_lldb_get_keys_list @ 356f6adc size=1812

/* WARNING: Removing unreachable block (ram,0x356f4f0c) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int pers_lldb_get_keys_list(int param_1,uint param_2,char *param_3,int param_4)

{
  int iVar1;
  uint uVar2;
  size_t __n;
  char *pcVar3;
  bool bVar4;
  undefined4 uVar5;
  int iVar6;
  int local_b68;
  char *local_b5c;
  undefined4 local_b44;
  char local_b40 [4];
  char acStack_b3c [4];
  char acStack_b38 [4];
  undefined1 local_b34;
  undefined1 auStack_b33 [243];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  if (1 < param_2) {
    return -0x140001;
  }
  local_b40[0] = 'i';
  local_b40[1] = 'n';
  local_b40[2] = 'v';
  local_b40[3] = 'a';
  acStack_b3c[0] = 'l';
  acStack_b3c[1] = 'i';
  acStack_b3c[2] = 'd';
  acStack_b3c[3] = ' ';
  acStack_b38[0] = 'p';
  acStack_b38[1] = 'a';
  acStack_b38[2] = 't';
  acStack_b38[3] = 'h';
  local_b34 = 0;
  memset(auStack_b33,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar6) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      pcVar3 = "RCT";
      if (param_2 != 0) {
        pcVar3 = "DB";
      }
      dlt_user_log_write_string(auStack_840,pcVar3);
      dlt_user_log_write_string(auStack_840,"buffer=");
      dlt_user_log_write_uint(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,"size=");
      dlt_user_log_write_int(auStack_840,param_4);
      dlt_user_log_write_string(auStack_840,&DAT_357024f4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (param_1 < 0) {
    iVar6 = -0x140001;
  }
  else {
    iVar6 = FUN_356f1db0();
    if (iVar6 == 0) {
      iVar6 = -0x14ffff;
    }
    else {
      iVar6 = FUN_356f1bd4(param_1);
      if (iVar6 == 0) {
        iVar6 = -0x140001;
      }
      else if (*(uint *)(iVar6 + 8) == param_2) {
        strncpy(local_b40,(char *)(iVar6 + 0x14),0xff);
        uVar5 = *(undefined4 *)(iVar6 + 0x10);
        local_b44 = 0;
        uVar2 = snprintf(acStack_a40,0x100,"SELECT * FROM %s ;","LocalDB");
        if (uVar2 < 0x100) {
          iVar6 = sqlite3_prepare(uVar5,acStack_a40,uVar2 + 1,&local_b44,0);
          if (iVar6 == 0) {
            iVar6 = -0x14ffff;
            bVar4 = true;
            local_b68 = 0;
            local_b5c = param_3;
            while (bVar4) {
              iVar1 = sqlite3_step(local_b44);
              if (iVar1 == 100) {
                pcVar3 = (char *)sqlite3_column_text(local_b44,0);
                __n = strlen(pcVar3);
                if ((int)__n < 1) {
                  bVar4 = true;
                }
                else {
                  if (param_3 == (char *)0x0) {
                    bVar4 = true;
                  }
                  else if (param_4 < (int)(__n + 1)) {
                    snprintf(acStack_940,0x100,"ERORR buffer too small. Needed <%d> available <%d>",
                             __n,param_4);
                    if (_DAT_6ae1fdd8 == (char *)0x0) {
                      iVar6 = -0x140004;
                      bVar4 = false;
                    }
                    else if (*_DAT_6ae1fdd8 < '\x02') {
                      bVar4 = false;
                      iVar6 = -0x140004;
                    }
                    else {
                      iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
                      if (0 < iVar6) {
                        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                        dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                        dlt_user_log_write_string(auStack_840,acStack_940);
                        dlt_user_log_write_finish(auStack_840);
                      }
                      bVar4 = false;
                      iVar6 = -0x140004;
                    }
                  }
                  else {
                    strncpy(local_b5c,pcVar3,__n);
                    param_4 = param_4 + ~__n;
                    local_b5c[__n] = '\0';
                    local_b5c = local_b5c + __n + 1;
                    bVar4 = true;
                  }
                  local_b68 = local_b68 + 1 + __n;
                }
              }
              else {
                if (iVar1 == 0x65) {
                  iVar6 = local_b68;
                  break;
                }
                pcVar3 = (char *)sqlite3_errmsg(uVar5);
                snprintf(acStack_940,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar1,pcVar3)
                ;
                bVar4 = false;
                if (_DAT_6ae1fdd8 != (char *)0x0) {
                  if ('\x01' < *_DAT_6ae1fdd8) {
                    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
                    if (0 < iVar1) {
                      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                      dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                      dlt_user_log_write_string(auStack_840,acStack_940);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  bVar4 = false;
                }
              }
            }
          }
          else {
            pcVar3 = (char *)sqlite3_errmsg(uVar5);
            snprintf(acStack_940,0x100,"sqlite3_prepare failed with err=(%i): <<%s>>",iVar6,pcVar3);
            if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
              iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
              if (0 < iVar6) {
                dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                dlt_user_log_write_string(auStack_840,acStack_940);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar6 = -0x14ffff;
          }
        }
        else {
          iVar6 = -0x140004;
        }
        iVar1 = sqlite3_finalize(local_b44);
        if (iVar1 != 0) {
          pcVar3 = (char *)sqlite3_errmsg(uVar5);
          snprintf(acStack_940,0x100,"sqlite3_finalize failed with err=(%i): <<%s>>",iVar1,pcVar3);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
              dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
      }
      else {
        strncpy(local_b40,(char *)(iVar6 + 0x14),0xff);
        iVar6 = -0x14ffff;
      }
      FUN_356f2350();
    }
  }
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    if (iVar6 < 0) {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return iVar6;
      }
    }
    else if (*_DAT_6ae1fdd8 < '\x05') {
      return iVar6;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      pcVar3 = "RCT";
      if (param_2 != 0) {
        pcVar3 = "DB";
      }
      dlt_user_log_write_string(auStack_840,pcVar3);
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,local_b40);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,iVar6);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return iVar6;
}



//==== persComRctOpen @ 356f6af0 size=68

/* WARNING: Removing unreachable block (ram,0x356f5e20) */
/* WARNING: Removing unreachable block (ram,0x356f5f4c) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persComRctOpen(char *param_1,uint param_2)

{
  bool bVar1;
  bool bVar2;
  int iVar3;
  undefined1 *puVar4;
  int iVar5;
  char *pcVar6;
  size_t sVar7;
  uint uVar8;
  undefined1 *puVar9;
  FILE *__stream;
  int *piVar10;
  size_t sVar11;
  char *pcVar12;
  undefined4 uVar13;
  undefined1 *puVar14;
  char *__s;
  undefined *puVar15;
  char **ppcStack_a5c;
  char *pcStack_a50;
  char acStack_a4c [268];
  char cStack_940;
  char acStack_93f [7];
  char acStack_938 [4];
  char acStack_934 [4];
  char acStack_930 [4];
  undefined2 uStack_92c;
  undefined1 uStack_92a;
  undefined1 auStack_840 [2084];
  
  if ((param_1 == (char *)0x0) || (sVar11 = strlen(param_1), 0xfe < sVar11)) {
    return -0x140001;
  }
  iVar3 = FUN_356f1db0();
  if (iVar3 == 0) {
    bVar2 = false;
LAB_356f527c:
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"pers_lldb_open");
        dlt_user_log_write_string(auStack_840,":");
        dlt_user_log_write_string(auStack_840,"<<");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840,&DAT_35702324);
        dlt_user_log_write_string(auStack_840,"RCT, ");
        if (param_2 == 1) {
          dlt_user_log_write_string(auStack_840,&DAT_357025b4);
        }
        else {
          dlt_user_log_write_string(auStack_840,&DAT_357025bc);
        }
        dlt_user_log_write_string(auStack_840," ... ");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    if (bVar2) goto LAB_356f558c;
LAB_356f529c:
    iVar3 = -0x14ffff;
LAB_356f52a8:
    if (_DAT_6ae1fdd8 == (char *)0x0) {
LAB_356f5518:
      if (!bVar2) {
        return iVar3;
      }
      if (iVar3 < 0) goto LAB_356f57c8;
    }
    else {
      if (iVar3 < 0) {
LAB_356f542c:
        if (*_DAT_6ae1fdd8 < '\x02') {
          if (!bVar2) {
            return iVar3;
          }
          goto LAB_356f57c8;
        }
        uVar13 = 2;
LAB_356f543c:
        iVar5 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,uVar13);
        if (0 < iVar5) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"pers_lldb_open");
          dlt_user_log_write_string(auStack_840,":");
          dlt_user_log_write_string(auStack_840,"<<");
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,&DAT_35702324);
          dlt_user_log_write_string(auStack_840,"RCT, ");
          if (param_2 == 1) {
            dlt_user_log_write_string(auStack_840,&DAT_357025b4);
          }
          else {
            dlt_user_log_write_string(auStack_840,&DAT_357025bc);
          }
          dlt_user_log_write_string(auStack_840,"retval=<");
          dlt_user_log_write_int(auStack_840,iVar3);
          dlt_user_log_write_string(auStack_840,">");
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_356f5518;
      }
      if ('\x04' < *_DAT_6ae1fdd8) {
        uVar13 = 5;
        goto LAB_356f543c;
      }
      if (!bVar2) {
        return iVar3;
      }
    }
    DAT_3570fd44 = DAT_3570fd44 + 1;
  }
  else {
    if (DAT_3570fd44 != 0) {
      bVar2 = true;
      goto LAB_356f527c;
    }
    dlt_register_context((undefined *)0x6ae1fdd0,&DAT_3570255c,"PersCommonLLDB");
    if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x03' < *_DAT_6ae1fdd8)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"pers_lldb_open");
        dlt_user_log_write_string(auStack_840,":");
        dlt_user_log_write_string(auStack_840,"register context PersCommonLLDB ContextID=lldb");
        dlt_user_log_write_finish(auStack_840);
      }
      bVar2 = true;
      goto LAB_356f527c;
    }
    bVar2 = true;
LAB_356f558c:
    pcVar6 = strrchr(param_1,0x2f);
    if (pcVar6 == (char *)0x0) {
      if (_DAT_6ae1fdd8 != (char *)0x0) {
        if ('\x01' < *_DAT_6ae1fdd8) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            dlt_user_log_write_string(auStack_840,"lldb_help_GetFolderPath");
            dlt_user_log_write_string(auStack_840," No occurence of \'/\' in <<");
            dlt_user_log_write_string(auStack_840,param_1);
            dlt_user_log_write_string(auStack_840,">>");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_356f5660;
      }
LAB_356f56ec:
      iVar3 = -0x14ffff;
      goto LAB_356f52a8;
    }
    sVar11 = strlen(param_1);
    sVar7 = strlen(pcVar6);
    sVar7 = (sVar11 + 1) - sVar7;
    if (0xfe < (int)sVar7) {
      if (_DAT_6ae1fdd8 == (char *)0x0) goto LAB_356f56ec;
      if ('\x01' < *_DAT_6ae1fdd8) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_help_GetFolderPath");
          dlt_user_log_write_string(auStack_840,": PERS_COM_ERR_BUFFER_TOO_SMALL: ");
          dlt_user_log_write_int(auStack_840,sVar7 + 1);
          dlt_user_log_write_string(auStack_840," vs available ");
          dlt_user_log_write_int(auStack_840,0xff);
          dlt_user_log_write_finish(auStack_840);
        }
      }
LAB_356f5660:
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"pers_lldb_open");
          dlt_user_log_write_string(auStack_840,":ERROR <");
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840,"> is invalid pathname");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356f56ec;
    }
    memcpy(&cStack_940,param_1,sVar7);
    acStack_93f[sVar7 - 1] = '\0';
    if ((int)sVar7 < -1) goto LAB_356f5660;
    iVar3 = FUN_356f1eb0(&cStack_940,1);
    if (iVar3 == 0) {
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"pers_lldb_open");
          dlt_user_log_write_string(auStack_840,":ERROR <");
          dlt_user_log_write_string(auStack_840,&cStack_940);
          dlt_user_log_write_string(auStack_840,"> not found");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356f56ec;
    }
    uVar8 = FUN_356f1eb0(param_1,0);
    if (((uVar8 | param_2) & 0xff) == 0) {
      iVar3 = -0x140003;
      goto LAB_356f52a8;
    }
    if (uVar8 != 0) {
      pcStack_a50 = (char *)0x694c5153;
      builtin_strncpy(acStack_a4c,"te format 3",0xc);
      __stream = fopen(param_1,"rb");
      if (__stream == (FILE *)0x0) {
        snprintf(&cStack_940,0x100,"fopen(<%s>, rb)",param_1);
      }
      else {
        pcVar6 = acStack_a4c + 0xc;
        sVar11 = fread(pcVar6,1,0x10,__stream);
        if ((int)sVar11 < 0) {
          snprintf(&cStack_940,0x100,"fread err=<%d>");
LAB_356f5b00:
          iVar3 = -0x14ffff;
          bVar1 = false;
        }
        else {
          if (sVar11 < 0x10) {
            if (sVar11 == 0) {
              pcVar6 = "null";
            }
            snprintf(&cStack_940,0x100,"unknown DB type iBytesRead=<%d> -> <%s>",sVar11,pcVar6);
            goto LAB_356f5b00;
          }
          iVar3 = strncmp(pcVar6,(char *)&pcStack_a50,0x10);
          if (iVar3 == 0) {
            iVar3 = 0;
            bVar1 = true;
          }
          else {
            snprintf(&cStack_940,0x100,"unknown DB type <%s> iBytesRead=<%d>",pcVar6,sVar11);
            iVar3 = -0x14ffff;
            bVar1 = false;
          }
        }
        fclose(__stream);
        if (iVar3 == 0) {
          if (!bVar1) goto LAB_356f529c;
          goto LAB_356f58dc;
        }
      }
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_help_GetDbTypeOfFile");
          dlt_user_log_write_string(auStack_840,":ERROR :");
          dlt_user_log_write_string(auStack_840,&cStack_940);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356f56ec;
    }
LAB_356f58dc:
    iVar3 = 0;
    iVar5 = 0;
    do {
      pcVar6 = &DAT_3570ebe8 + iVar3;
      iVar3 = iVar3 + 0x114;
      if (*pcVar6 == '\0') {
        puVar9 = &DAT_3570ebe8 + iVar5 * 0x114;
        *(int *)(iVar5 * 0x114 + 0x3570ebec) = iVar5;
        goto LAB_356f5b3c;
      }
      iVar5 = iVar5 + 1;
    } while (iVar5 != 0x10);
    puVar9 = malloc(0x118);
    pcVar6 = _DAT_6ae1fdd8;
    if (puVar9 == (undefined1 *)0x0) {
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_handles_FindAvailableHandle");
          dlt_user_log_write_string(auStack_840,":");
          dlt_user_log_write_string(auStack_840,"malloc failed");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      puVar9 = (undefined1 *)0x0;
      pcVar6 = _DAT_6ae1fdd8;
LAB_356f59a4:
      if (pcVar6 == (char *)0x0) goto LAB_356f5310;
      if (puVar9 == (undefined1 *)0x0) {
        if ('\x01' < *pcVar6) goto LAB_356f59c4;
        goto LAB_356f5f7c;
      }
LAB_356f59b4:
      if ('\x04' < *pcVar6) {
LAB_356f59c4:
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_handles_FindAvailableHandle");
          dlt_user_log_write_string(auStack_840,":");
          if (puVar9 == (undefined1 *)0x0) {
            dlt_user_log_write_string(auStack_840,"ERROR can\'t find available handler <");
            dlt_user_log_write_int(auStack_840,0xffffffff);
            dlt_user_log_write_string(auStack_840,">");
            pcVar6 = "";
          }
          else {
            dlt_user_log_write_string(auStack_840,"Found availble handler <");
            dlt_user_log_write_int(auStack_840,*(undefined4 *)(puVar9 + 4));
            dlt_user_log_write_string(auStack_840,">");
            pcVar6 = "in static area";
            if (0xf < *(int *)(puVar9 + 4)) {
              pcVar6 = "in dynamic list";
            }
          }
          dlt_user_log_write_string(auStack_840,pcVar6);
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_356f5310;
      }
    }
    else {
      if (DAT_3570fd28 == (undefined1 *)0x0) {
        DAT_3570fd28 = puVar9;
        *(undefined4 *)(puVar9 + 0x114) = 0;
        *(undefined4 *)(puVar9 + 4) = 0x10;
LAB_356f5b3c:
        pcVar6 = _DAT_6ae1fdd8;
        goto LAB_356f59a4;
      }
      iVar3 = *(int *)(DAT_3570fd28 + 4);
      if (iVar3 < 0x11) {
        puVar14 = *(undefined1 **)(DAT_3570fd28 + 0x114);
        puVar4 = DAT_3570fd28;
        if (puVar14 != (undefined1 *)0x0) {
          puVar4 = puVar14;
          iVar5 = *(int *)(puVar14 + 4);
          if (1 < *(int *)(puVar14 + 4) - iVar3) {
            puVar4 = DAT_3570fd28;
            iVar5 = iVar3;
LAB_356f5e08:
            *(undefined1 **)(puVar9 + 0x114) = puVar14;
            pcVar6 = _DAT_6ae1fdd8;
            *(int *)(puVar9 + 4) = iVar5 + 1;
            *(undefined1 **)(puVar4 + 0x114) = puVar9;
            goto LAB_356f59a4;
          }
          while (puVar14 = *(undefined1 **)(puVar4 + 0x114), iVar3 = iVar5,
                puVar14 != (undefined1 *)0x0) {
            if (1 < *(int *)(puVar14 + 4) - iVar5) goto LAB_356f5e08;
            puVar4 = puVar14;
            iVar5 = *(int *)(puVar14 + 4);
          }
        }
        *(undefined4 *)(puVar9 + 0x114) = 0;
        *(int *)(puVar9 + 4) = iVar3 + 1;
        pcVar6 = _DAT_6ae1fdd8;
        *(undefined1 **)(puVar4 + 0x114) = puVar9;
        goto LAB_356f59a4;
      }
      *(undefined1 **)(puVar9 + 0x114) = DAT_3570fd28;
      *(undefined4 *)(puVar9 + 4) = 0x10;
      DAT_3570fd28 = puVar9;
      if (pcVar6 != (char *)0x0) goto LAB_356f59b4;
LAB_356f5310:
      if (puVar9 == (undefined1 *)0x0) {
LAB_356f5f7c:
        iVar3 = -0x140008;
        goto LAB_356f52a8;
      }
    }
    iVar3 = 1 - param_2;
    puVar4 = puVar9 + 0x10;
    pcStack_a50 = (char *)0x0;
    if (1 < param_2) {
      iVar3 = 0;
    }
    if (iVar3 == 0) {
      iVar5 = sqlite3_open_v2(param_1,puVar4,6,0);
      if (iVar5 == 0) goto LAB_356f5bdc;
      puVar15 = &DAT_3570254c;
LAB_356f535c:
      pcVar6 = acStack_a4c + 0xc;
      uVar13 = sqlite3_errmsg(*(undefined4 *)(puVar9 + 0x10));
      snprintf(pcVar6,0x100,"sqlite3_open_v2(<%s>, %s) failed with  err=(%i): <<%s>>",param_1,
               puVar15,iVar5,uVar13);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_sql_open");
          dlt_user_log_write_string(auStack_840,pcVar6);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar3 = sqlite3_close(*(undefined4 *)(puVar9 + 0x10));
      if (((iVar3 != 0) &&
          (snprintf(pcVar6,0x100,"sqlite3_close failed with err=(%d)",iVar3,puVar15,iVar5,uVar13),
          _DAT_6ae1fdd8 != (char *)0x0)) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (iVar3 < 1) goto LAB_356f5410;
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        goto LAB_356f5dbc;
      }
      goto LAB_356f5410;
    }
    iVar5 = sqlite3_open_v2(param_1,puVar4,1);
    if (iVar5 != 0) {
      puVar15 = &UNK_35702548;
      goto LAB_356f535c;
    }
LAB_356f5bdc:
    sqlite3_busy_timeout(*(undefined4 *)(puVar9 + 0x10),5000);
    if (iVar3 == 0) {
      cStack_940 = 'P';
      register0x00000021 = 'R';
      register0x00000022 = 'A';
      register0x00000023 = 'G';
      acStack_93f[3] = 'M';
      acStack_93f[4] = 'A';
      acStack_93f[5] = ' ';
      acStack_93f[6] = 'i';
      acStack_938[0] = 'n';
      acStack_938[1] = 't';
      acStack_938[2] = 'e';
      acStack_938[3] = 'g';
      acStack_934[0] = 'r';
      acStack_934[1] = 'i';
      acStack_934[2] = 't';
      acStack_934[3] = 'y';
      acStack_930[0] = '_';
      acStack_930[1] = 'c';
      acStack_930[2] = 'h';
      acStack_930[3] = 'e';
      uStack_92c = 0x6b63;
      uStack_92a = 0;
      iVar3 = sqlite3_exec(*(undefined4 *)(puVar9 + 0x10),&cStack_940,0,0,&pcStack_a50);
      if (iVar3 != 0xb) goto LAB_356f5c50;
      pcVar6 = pcStack_a50;
      if (pcStack_a50 == (char *)0x0) {
        pcVar6 = "!! null !!";
      }
      pcVar12 = acStack_a4c + 0xc;
      uVar13 = 0xb;
      snprintf(pcVar12,0x100,"PRAGMA integrity_check for database %s failed with  err=(%i): <<%s>>",
               param_1,0xb,pcVar6);
      if (((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) &&
         (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"lldb_sql_open");
        dlt_user_log_write_string(auStack_840,pcVar12);
        dlt_user_log_write_finish(auStack_840);
      }
      sqlite3_free(pcStack_a50);
      iVar3 = sqlite3_close(*(undefined4 *)(puVar9 + 0x10));
      if (((iVar3 != 0) &&
          (snprintf(pcVar12,0x100,"sqlite3_close failed with err=(%d)",iVar3,uVar13,pcVar6),
          _DAT_6ae1fdd8 != (char *)0x0)) &&
         (('\x01' < *_DAT_6ae1fdd8 &&
          (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2), 0 < iVar3)))) {
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
        dlt_user_log_write_string(auStack_840,"lldb_sql_open");
        dlt_user_log_write_string(auStack_840,pcVar12);
        dlt_user_log_write_finish(auStack_840);
      }
      iVar3 = remove(param_1);
      if (iVar3 < 0) {
        piVar10 = __errno_location();
        pcVar6 = strerror(*piVar10);
        snprintf(pcVar12,0x100,"Failed to delete corrupted database %s . Error :(%s)",param_1,pcVar6
                );
        if ((_DAT_6ae1fdd8 == (char *)0x0) || (*_DAT_6ae1fdd8 < '\x02')) goto LAB_356f5410;
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (iVar3 < 1) goto LAB_356f5410;
        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
LAB_356f5dbc:
        dlt_user_log_write_string(auStack_840,"lldb_sql_open");
        dlt_user_log_write_string(auStack_840,acStack_a4c + 0xc);
        dlt_user_log_write_finish(auStack_840);
      }
      else {
        iVar3 = sqlite3_open_v2(param_1,puVar4,6,0);
        if (iVar3 == 0) {
          sqlite3_busy_timeout(*(undefined4 *)(puVar9 + 0x10),5000);
          goto LAB_356f5c50;
        }
        uVar13 = sqlite3_errmsg();
        puVar15 = &DAT_3570254c;
        snprintf(pcVar12,0x100,"sqlite3_open_v2(<%s>, %s) failed with  err=(%i): <<%s>>",param_1,
                 &DAT_3570254c,iVar3,uVar13);
        if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
          iVar5 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
          if (0 < iVar5) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            dlt_user_log_write_string(auStack_840,"lldb_sql_open");
            dlt_user_log_write_string(auStack_840,pcVar12);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar5 = sqlite3_close(*(undefined4 *)(puVar9 + 0x10));
        if (((iVar5 != 0) &&
            (snprintf(pcVar12,0x100,"sqlite3_close failed with err=(%d)",iVar5,puVar15,iVar3,uVar13)
            , _DAT_6ae1fdd8 != (char *)0x0)) && ('\x01' < *_DAT_6ae1fdd8)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            goto LAB_356f5dbc;
          }
        }
      }
    }
    else {
LAB_356f5c50:
      ppcStack_a5c = &pcStack_a50;
      pcVar6 = "DataSize";
      puVar15 = &DAT_35702214;
      snprintf(&cStack_940,0x100,
               "CREATE TABLE IF NOT EXISTS %s (%s TEXT PRIMARY KEY, %s INTEGER, %s BLOB)","LocalDB",
               "ResourceID","DataSize",&DAT_35702214);
      iVar3 = sqlite3_exec(*(undefined4 *)(puVar9 + 0x10),&cStack_940,0,0,ppcStack_a5c);
      if (iVar3 == 0) {
        *(undefined4 *)(puVar9 + 8) = 0;
        *puVar9 = 1;
        *(undefined4 *)(puVar9 + 0xc) = 1;
        strncpy(puVar9 + 0x14,param_1,0xff);
        iVar3 = *(int *)(puVar9 + 4);
        goto LAB_356f52a8;
      }
      pcVar12 = pcStack_a50;
      if (pcStack_a50 == (char *)0x0) {
        pcVar12 = "!! null !!";
      }
      __s = acStack_a4c + 0xc;
      snprintf(__s,0x100,"Can\'t create table err=(%i): <<%s>>",iVar3,pcVar12,pcVar6,puVar15);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_sql_open");
          dlt_user_log_write_string(auStack_840,__s);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      sqlite3_free(pcStack_a50);
      iVar3 = sqlite3_close(*(undefined4 *)(puVar9 + 0x10));
      if (((iVar3 != 0) &&
          (snprintf(__s,0x100,"sqlite3_close failed with err=(%d)",iVar3,pcVar12),
          _DAT_6ae1fdd8 != (char *)0x0)) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          goto LAB_356f5dbc;
        }
      }
    }
LAB_356f5410:
    FUN_356f2120(*(undefined4 *)(puVar9 + 4));
    iVar3 = -0x14ffff;
    if (_DAT_6ae1fdd8 != (char *)0x0) goto LAB_356f542c;
LAB_356f57c8:
    if (DAT_3570fd44 == 0) {
      dlt_unregister_context((undefined *)0x6ae1fdd0);
    }
  }
  FUN_356f2350();
  return iVar3;
}



//==== persComRctClose @ 356f6b28 size=32

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persComRctClose(int param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  char acStack_a38 [4];
  char acStack_a34 [4];
  char acStack_a30 [4];
  undefined1 uStack_a2c;
  undefined1 auStack_a2b [243];
  char acStack_938 [256];
  undefined1 auStack_838 [2076];
  
  if (param_1 < 0) {
    return -0x140001;
  }
  acStack_a38[0] = 'i';
  acStack_a38[1] = 'n';
  acStack_a38[2] = 'v';
  acStack_a38[3] = 'a';
  acStack_a34[0] = 'l';
  acStack_a34[1] = 'i';
  acStack_a34[2] = 'd';
  acStack_a34[3] = ' ';
  acStack_a30[0] = 'p';
  acStack_a30[1] = 'a';
  acStack_a30[2] = 't';
  acStack_a30[3] = 'h';
  uStack_a2c = 0;
  memset(auStack_a2b,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,5);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_838,"[persComLLDB]");
      dlt_user_log_write_string(auStack_838,"pers_lldb_close");
      dlt_user_log_write_string(auStack_838,":");
      dlt_user_log_write_string(auStack_838,"handlerDB=");
      dlt_user_log_write_int(auStack_838,param_1);
      dlt_user_log_write_string(auStack_838,&DAT_357024f4);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  if (param_1 < 0) {
    bVar1 = false;
    iVar2 = -0x140001;
joined_r0x356f67b8:
    if (_DAT_6ae1fdd8 != (char *)0x0) {
LAB_356f66bc:
      if ('\x01' < *_DAT_6ae1fdd8) {
        uVar4 = 2;
LAB_356f66cc:
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,uVar4);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_838,"[persComLLDB]");
          dlt_user_log_write_string(auStack_838,"pers_lldb_close");
          dlt_user_log_write_string(auStack_838,":");
          dlt_user_log_write_string(auStack_838,"handlerDB=");
          dlt_user_log_write_int(auStack_838,param_1);
          dlt_user_log_write_string(auStack_838,"<<");
          dlt_user_log_write_string(auStack_838,acStack_a38);
          dlt_user_log_write_string(auStack_838,&DAT_35702324);
          dlt_user_log_write_string(auStack_838,"retval=<");
          dlt_user_log_write_int(auStack_838,iVar2);
          dlt_user_log_write_string(auStack_838,">");
          dlt_user_log_write_finish(auStack_838);
        }
        if (!bVar1) {
          return iVar2;
        }
        if (iVar2 != 0) goto LAB_356f68d0;
        goto LAB_356f68ac;
      }
    }
    if (!bVar1) {
      return iVar2;
    }
  }
  else {
    iVar2 = FUN_356f1db0();
    if (iVar2 == 0) {
      bVar1 = false;
LAB_356f66b0:
      iVar2 = -0x14ffff;
      goto joined_r0x356f67b8;
    }
    iVar2 = FUN_356f1bd4(param_1);
    if (iVar2 == 0) {
      bVar1 = true;
      goto LAB_356f66b0;
    }
    strncpy(acStack_a38,(char *)(iVar2 + 0x14),0xff);
    iVar3 = sqlite3_close(*(undefined4 *)(iVar2 + 0x10));
    if (iVar3 != 0) {
      snprintf(acStack_938,0x100,"sqlite3_close failed with err=(%d)",iVar3);
      if (_DAT_6ae1fdd8 != (char *)0x0) {
        if ('\x01' < *_DAT_6ae1fdd8) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_838,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_838,"[persComLLDB]");
            dlt_user_log_write_string(auStack_838,"lldb_sql_close");
            dlt_user_log_write_string(auStack_838,acStack_938);
            dlt_user_log_write_finish(auStack_838);
          }
        }
        goto LAB_356f6918;
      }
LAB_356f69a8:
      iVar2 = -0x14ffff;
      goto LAB_356f68d0;
    }
    iVar2 = FUN_356f2120(*(undefined4 *)(iVar2 + 4));
    if (iVar2 == 0) {
LAB_356f6918:
      if (_DAT_6ae1fdd8 == (char *)0x0) goto LAB_356f69a8;
      bVar1 = true;
      iVar2 = -0x14ffff;
      goto LAB_356f66bc;
    }
    if (_DAT_6ae1fdd8 != (char *)0x0) {
      iVar2 = 0;
      if (*_DAT_6ae1fdd8 < '\x05') goto LAB_356f68ac;
      bVar1 = true;
      uVar4 = 5;
      goto LAB_356f66cc;
    }
    iVar2 = 0;
LAB_356f68ac:
    if ((DAT_3570fd44 != 0) && (DAT_3570fd44 = DAT_3570fd44 + -1, DAT_3570fd44 == 0)) {
      dlt_unregister_context((undefined *)0x6ae1fdd0);
    }
  }
LAB_356f68d0:
  FUN_356f2350();
  return iVar2;
}



//==== persComRctWrite @ 356f6b3c size=108

undefined4 persComRctWrite(int param_1,char *param_2,int param_3)

{
  size_t sVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar3 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    iVar3 = 0;
  }
  if (((iVar3 == 0 && -1 < param_1) && (param_3 != 0)) && (sVar1 = strlen(param_2), sVar1 < 0x40)) {
    uVar2 = pers_lldb_write_key(param_1,0,param_2,param_3,0xd4);
    return uVar2;
  }
  return 0xffebffff;
}



//==== persComRctRead @ 356f6ba8 size=108

undefined4 persComRctRead(int param_1,char *param_2,int param_3)

{
  size_t sVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar3 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    iVar3 = 0;
  }
  if (((iVar3 == 0 && -1 < param_1) && (param_3 != 0)) && (sVar1 = strlen(param_2), sVar1 < 0x40)) {
    uVar2 = pers_lldb_read_key(param_1,0,param_2,param_3,0xd4);
    return uVar2;
  }
  return 0xffebffff;
}



//==== persComRctDelete @ 356f6c14 size=72

/* WARNING: Removing unreachable block (ram,0x356f6ab8) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint persComRctDelete(uint param_1,char *param_2)

{
  int iVar1;
  undefined4 uVar2;
  size_t sVar3;
  uint uVar4;
  undefined4 uVar5;
  int iVar6;
  uint uVar7;
  char *pcVar8;
  undefined4 uStack_b44;
  char acStack_b40 [4];
  char acStack_b3c [4];
  char acStack_b38 [4];
  undefined1 uStack_b34;
  undefined1 auStack_b33 [243];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2088];
  
  iVar6 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    iVar6 = 0;
  }
  if ((iVar6 != 0 || (int)param_1 < 0) || (sVar3 = strlen(param_2), 0x3f < sVar3)) {
    return 0xffebffff;
  }
  acStack_b40[0] = 'i';
  acStack_b40[1] = 'n';
  acStack_b40[2] = 'v';
  acStack_b40[3] = 'a';
  acStack_b3c[0] = 'l';
  acStack_b3c[1] = 'i';
  acStack_b3c[2] = 'd';
  acStack_b3c[3] = ' ';
  acStack_b38[0] = 'p';
  acStack_b38[1] = 'a';
  acStack_b38[2] = 't';
  acStack_b38[3] = 'h';
  uStack_b34 = 0;
  memset(auStack_b33,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar6) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_deleteDataFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"handlerDB=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"key=<<");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,">>...");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  uVar4 = ~param_1 >> 0x1f;
  if (param_2 == (char *)0x0) {
    uVar4 = 0;
  }
  if ((uVar4 == 0) || (iVar6 = FUN_356f1db0(), iVar6 == 0)) {
    uVar4 = 0xffeb0001;
    goto LAB_356f3920;
  }
  iVar6 = FUN_356f1bd4(param_1);
  if (iVar6 == 0) {
    uVar4 = 0xffeb0001;
  }
  else {
    strncpy(acStack_b40,(char *)(iVar6 + 0x14),0xff);
    uVar5 = *(undefined4 *)(iVar6 + 0x10);
    uStack_b44 = 0;
    uVar4 = FUN_356f3160(uVar5,param_2);
    if ((int)uVar4 < 0) {
      snprintf(acStack_940,0x100,"lldb_sql_getKeySize(%s) failed",param_2);
      if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"[persComLLDB]");
          dlt_user_log_write_string(auStack_840,"lldb_sql_deleteKey");
          dlt_user_log_write_string(auStack_840,acStack_940);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      pcVar8 = param_2;
      uVar7 = snprintf(acStack_a40,0x100,"DELETE FROM %s WHERE %s=\'%s\';","LocalDB","ResourceID",
                       param_2);
      if (uVar7 < 0x100) {
        iVar1 = sqlite3_prepare(uVar5,acStack_a40,uVar7 + 1,&uStack_b44,0);
        if (iVar1 == 0) {
          iVar1 = sqlite3_step(uStack_b44);
          if (iVar1 == 0x65) goto LAB_356f3af4;
          uVar2 = sqlite3_errmsg(uVar5);
          snprintf(acStack_940,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar1,uVar2,pcVar8)
          ;
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
              goto LAB_356f3d80;
            }
          }
        }
        else {
          uVar2 = sqlite3_errmsg(uVar5);
          snprintf(acStack_940,0x100,"sqlite3_prepare failed with err=(%i): <<%s>>",iVar1,uVar2,
                   pcVar8);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
LAB_356f3d80:
              dlt_user_log_write_string(auStack_840,"lldb_sql_deleteKey");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        uVar4 = 0xffeb0001;
      }
      else {
        uVar4 = 0xffebfffc;
      }
LAB_356f3af4:
      iVar1 = sqlite3_finalize(uStack_b44);
      if (iVar1 != 0) {
        uVar5 = sqlite3_errmsg(uVar5);
        snprintf(acStack_940,0x100,"WARNING!!! sqlite3_finalize failed with err=(%i): <<%s>>",iVar1,
                 uVar5,pcVar8);
        if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x02' < *_DAT_6ae1fdd8)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,3);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"[persComLLDB]");
            dlt_user_log_write_string(auStack_840,"lldb_sql_deleteKey");
            dlt_user_log_write_string(auStack_840,acStack_940);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
    }
    FUN_356f28a4((char *)(iVar6 + 0x14));
  }
  FUN_356f2350();
LAB_356f3920:
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    uVar7 = uVar4 >> 0x1f;
    if (uVar4 == 0xffebfffd) {
      uVar7 = 0;
    }
    if (uVar7 == 0) {
      if (*_DAT_6ae1fdd8 < '\x05') {
        return uVar4;
      }
      uVar5 = 5;
    }
    else {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return uVar4;
      }
      uVar5 = 2;
    }
    iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,uVar5);
    if (0 < iVar6) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_deleteDataFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"handlerDB=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,"key=<<");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,acStack_b40);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,uVar4);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return uVar4;
}



//==== persComRctGetSizeResourcesList @ 356f6c5c size=36

/* WARNING: Removing unreachable block (ram,0x356f4f0c) */
/* WARNING: Removing unreachable block (ram,0x356f6ad4) */
/* WARNING: Removing unreachable block (ram,0x356f4f48) */
/* WARNING: Removing unreachable block (ram,0x356f5038) */
/* WARNING: Removing unreachable block (ram,0x356f5174) */
/* WARNING: Removing unreachable block (ram,0x356f5060) */
/* WARNING: Removing unreachable block (ram,0x356f50c4) */
/* WARNING: Removing unreachable block (ram,0x356f506c) */
/* WARNING: Removing unreachable block (ram,0x356f5088) */
/* WARNING: Removing unreachable block (ram,0x356f50b4) */
/* WARNING: Removing unreachable block (ram,0x356f4f54) */
/* WARNING: Removing unreachable block (ram,0x356f4cbc) */
/* WARNING: Removing unreachable block (ram,0x356f4bc8) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persComRctGetSizeResourcesList(int param_1)

{
  int iVar1;
  uint uVar2;
  char *__s;
  size_t sVar3;
  undefined4 uVar4;
  bool bVar5;
  undefined4 uVar6;
  int iVar7;
  int iStack_b68;
  undefined4 uStack_b44;
  char acStack_b40 [4];
  char acStack_b3c [4];
  char acStack_b38 [4];
  undefined1 uStack_b34;
  undefined1 auStack_b33 [243];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  if (param_1 < 0) {
    return -0x140001;
  }
  acStack_b40[0] = 'i';
  acStack_b40[1] = 'n';
  acStack_b40[2] = 'v';
  acStack_b40[3] = 'a';
  acStack_b3c[0] = 'l';
  acStack_b3c[1] = 'i';
  acStack_b3c[2] = 'd';
  acStack_b3c[3] = ' ';
  acStack_b38[0] = 'p';
  acStack_b38[1] = 'a';
  acStack_b38[2] = 't';
  acStack_b38[3] = 'h';
  uStack_b34 = 0;
  memset(auStack_b33,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar7 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar7) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,&DAT_357024e0);
      dlt_user_log_write_string(auStack_840,"buffer=");
      dlt_user_log_write_uint(auStack_840,0);
      dlt_user_log_write_string(auStack_840,"size=");
      dlt_user_log_write_int(auStack_840,0);
      dlt_user_log_write_string(auStack_840,&DAT_357024f4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (param_1 < 0) {
    iVar7 = -0x140001;
  }
  else {
    iVar7 = FUN_356f1db0();
    if (iVar7 == 0) {
      iVar7 = -0x14ffff;
    }
    else {
      iVar7 = FUN_356f1bd4(param_1);
      if (iVar7 == 0) {
        iVar7 = -0x140001;
      }
      else if (*(int *)(iVar7 + 8) == 0) {
        strncpy(acStack_b40,(char *)(iVar7 + 0x14),0xff);
        uVar6 = *(undefined4 *)(iVar7 + 0x10);
        uStack_b44 = 0;
        uVar2 = snprintf(acStack_a40,0x100,"SELECT * FROM %s ;","LocalDB");
        if (uVar2 < 0x100) {
          iVar7 = sqlite3_prepare(uVar6,acStack_a40,uVar2 + 1,&uStack_b44,0);
          if (iVar7 == 0) {
            bVar5 = true;
            iStack_b68 = 0;
            while (iVar7 = -0x14ffff, bVar5) {
              iVar7 = sqlite3_step(uStack_b44);
              if (iVar7 == 100) {
                __s = (char *)sqlite3_column_text(uStack_b44,0);
                sVar3 = strlen(__s);
                if ((int)sVar3 < 1) {
                  bVar5 = true;
                }
                else {
                  bVar5 = true;
                  iStack_b68 = iStack_b68 + 1 + sVar3;
                }
              }
              else {
                if (iVar7 == 0x65) {
                  iVar7 = iStack_b68;
                  break;
                }
                uVar4 = sqlite3_errmsg(uVar6);
                snprintf(acStack_940,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar7,uVar4);
                bVar5 = false;
                if (_DAT_6ae1fdd8 != (char *)0x0) {
                  if ('\x01' < *_DAT_6ae1fdd8) {
                    iVar7 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
                    if (0 < iVar7) {
                      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                      dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                      dlt_user_log_write_string(auStack_840,acStack_940);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  bVar5 = false;
                }
              }
            }
          }
          else {
            uVar4 = sqlite3_errmsg(uVar6);
            snprintf(acStack_940,0x100,"sqlite3_prepare failed with err=(%i): <<%s>>",iVar7,uVar4);
            if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
              iVar7 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
              if (0 < iVar7) {
                dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                dlt_user_log_write_string(auStack_840,acStack_940);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar7 = -0x14ffff;
          }
        }
        else {
          iVar7 = -0x140004;
        }
        iVar1 = sqlite3_finalize(uStack_b44);
        if (iVar1 != 0) {
          uVar6 = sqlite3_errmsg(uVar6);
          snprintf(acStack_940,0x100,"sqlite3_finalize failed with err=(%i): <<%s>>",iVar1,uVar6);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
              dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
      }
      else {
        strncpy(acStack_b40,(char *)(iVar7 + 0x14),0xff);
        iVar7 = -0x14ffff;
      }
      FUN_356f2350();
    }
  }
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    if (iVar7 < 0) {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return iVar7;
      }
    }
    else if (*_DAT_6ae1fdd8 < '\x05') {
      return iVar7;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,&DAT_357024e0);
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,acStack_b40);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,iVar7);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return iVar7;
}



//==== persComRctGetResourcesList @ 356f6c74 size=72

/* WARNING: Removing unreachable block (ram,0x356f4f0c) */
/* WARNING: Removing unreachable block (ram,0x356f6ae8) */
/* WARNING: Removing unreachable block (ram,0x356f4cbc) */
/* WARNING: Removing unreachable block (ram,0x356f4bc8) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persComRctGetResourcesList(int param_1,char *param_2,int param_3)

{
  int iVar1;
  uint uVar2;
  char *__s;
  size_t __n;
  undefined4 uVar3;
  bool bVar4;
  undefined4 uVar5;
  int iVar6;
  int iStack_b68;
  char *pcStack_b5c;
  undefined4 uStack_b44;
  char acStack_b40 [4];
  char acStack_b3c [4];
  char acStack_b38 [4];
  undefined1 uStack_b34;
  undefined1 auStack_b33 [243];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2080];
  
  iVar6 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    iVar6 = 0;
  }
  if ((iVar6 != 0 || param_1 < 0) || (param_3 < 1)) {
    return -0x140001;
  }
  acStack_b40[0] = 'i';
  acStack_b40[1] = 'n';
  acStack_b40[2] = 'v';
  acStack_b40[3] = 'a';
  acStack_b3c[0] = 'l';
  acStack_b3c[1] = 'i';
  acStack_b3c[2] = 'd';
  acStack_b3c[3] = ' ';
  acStack_b38[0] = 'p';
  acStack_b38[1] = 'a';
  acStack_b38[2] = 't';
  acStack_b38[3] = 'h';
  uStack_b34 = 0;
  memset(auStack_b33,0,0xf2);
  if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x04' < *_DAT_6ae1fdd8)) {
    iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,5);
    if (0 < iVar6) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,&DAT_357024e0);
      dlt_user_log_write_string(auStack_840,"buffer=");
      dlt_user_log_write_uint(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"size=");
      dlt_user_log_write_int(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,&DAT_357024f4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (param_1 < 0) {
    iVar6 = -0x140001;
  }
  else {
    iVar6 = FUN_356f1db0();
    if (iVar6 == 0) {
      iVar6 = -0x14ffff;
    }
    else {
      iVar6 = FUN_356f1bd4(param_1);
      if (iVar6 == 0) {
        iVar6 = -0x140001;
      }
      else if (*(int *)(iVar6 + 8) == 0) {
        strncpy(acStack_b40,(char *)(iVar6 + 0x14),0xff);
        uVar5 = *(undefined4 *)(iVar6 + 0x10);
        uStack_b44 = 0;
        uVar2 = snprintf(acStack_a40,0x100,"SELECT * FROM %s ;","LocalDB");
        if (uVar2 < 0x100) {
          iVar6 = sqlite3_prepare(uVar5,acStack_a40,uVar2 + 1,&uStack_b44,0);
          if (iVar6 == 0) {
            iVar6 = -0x14ffff;
            bVar4 = true;
            iStack_b68 = 0;
            pcStack_b5c = param_2;
            while (bVar4) {
              iVar1 = sqlite3_step(uStack_b44);
              if (iVar1 == 100) {
                __s = (char *)sqlite3_column_text(uStack_b44,0);
                __n = strlen(__s);
                if ((int)__n < 1) {
                  bVar4 = true;
                }
                else {
                  if (param_2 == (char *)0x0) {
                    bVar4 = true;
                  }
                  else if (param_3 < (int)(__n + 1)) {
                    snprintf(acStack_940,0x100,"ERORR buffer too small. Needed <%d> available <%d>",
                             __n,param_3);
                    if (_DAT_6ae1fdd8 == (char *)0x0) {
                      iVar6 = -0x140004;
                      bVar4 = false;
                    }
                    else if (*_DAT_6ae1fdd8 < '\x02') {
                      bVar4 = false;
                      iVar6 = -0x140004;
                    }
                    else {
                      iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
                      if (0 < iVar6) {
                        dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                        dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                        dlt_user_log_write_string(auStack_840,acStack_940);
                        dlt_user_log_write_finish(auStack_840);
                      }
                      bVar4 = false;
                      iVar6 = -0x140004;
                    }
                  }
                  else {
                    strncpy(pcStack_b5c,__s,__n);
                    param_3 = param_3 + ~__n;
                    pcStack_b5c[__n] = '\0';
                    pcStack_b5c = pcStack_b5c + __n + 1;
                    bVar4 = true;
                  }
                  iStack_b68 = iStack_b68 + 1 + __n;
                }
              }
              else {
                if (iVar1 == 0x65) {
                  iVar6 = iStack_b68;
                  break;
                }
                uVar3 = sqlite3_errmsg(uVar5);
                snprintf(acStack_940,0x100,"sqlite3_step failed with err=(%i): <<%s>>",iVar1,uVar3);
                bVar4 = false;
                if (_DAT_6ae1fdd8 != (char *)0x0) {
                  if ('\x01' < *_DAT_6ae1fdd8) {
                    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
                    if (0 < iVar1) {
                      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                      dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                      dlt_user_log_write_string(auStack_840,acStack_940);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  bVar4 = false;
                }
              }
            }
          }
          else {
            uVar3 = sqlite3_errmsg(uVar5);
            snprintf(acStack_940,0x100,"sqlite3_prepare failed with err=(%i): <<%s>>",iVar6,uVar3);
            if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
              iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
              if (0 < iVar6) {
                dlt_user_log_write_string(auStack_840,"[persComLLDB]");
                dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
                dlt_user_log_write_string(auStack_840,acStack_940);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar6 = -0x14ffff;
          }
        }
        else {
          iVar6 = -0x140004;
        }
        iVar1 = sqlite3_finalize(uStack_b44);
        if (iVar1 != 0) {
          uVar5 = sqlite3_errmsg(uVar5);
          snprintf(acStack_940,0x100,"sqlite3_finalize failed with err=(%i): <<%s>>",iVar1,uVar5);
          if ((_DAT_6ae1fdd8 != (char *)0x0) && ('\x01' < *_DAT_6ae1fdd8)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"[persComLLDB]");
              dlt_user_log_write_string(auStack_840,"lldb_sql_getKeysList");
              dlt_user_log_write_string(auStack_840,acStack_940);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
      }
      else {
        strncpy(acStack_b40,(char *)(iVar6 + 0x14),0xff);
        iVar6 = -0x14ffff;
      }
      FUN_356f2350();
    }
  }
  if (_DAT_6ae1fdd8 != (char *)0x0) {
    if (iVar6 < 0) {
      if (*_DAT_6ae1fdd8 < '\x02') {
        return iVar6;
      }
    }
    else if (*_DAT_6ae1fdd8 < '\x05') {
      return iVar6;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdd0,auStack_840);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"[persComLLDB]");
      dlt_user_log_write_string(auStack_840,"lldb_gen_getKeysListFromRCTorLocalDB");
      dlt_user_log_write_string(auStack_840,":");
      dlt_user_log_write_string(auStack_840,"dbHandler=");
      dlt_user_log_write_int(auStack_840,param_1);
      dlt_user_log_write_string(auStack_840,&DAT_357024e0);
      dlt_user_log_write_string(auStack_840,"<<");
      dlt_user_log_write_string(auStack_840,acStack_b40);
      dlt_user_log_write_string(auStack_840,&DAT_35702324);
      dlt_user_log_write_string(auStack_840,"retval=<");
      dlt_user_log_write_int(auStack_840,iVar6);
      dlt_user_log_write_string(auStack_840,">");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return iVar6;
}



//==== persIpcInitPAS @ 356f6cb0 size=272

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persIpcInitPAS(int param_1)

{
  int iVar1;
  undefined1 auStack_830 [2076];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 != 0) {
    return -0x14ffff;
  }
  if (DAT_3570fd60 == 0) {
    dlt_register_context((undefined *)0x6ae1fdf8,&DAT_357028c4,"PersistenceCommonIPC Context");
    if (param_1 == 0) {
      if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
         (iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"Invalid parameter in persIpcInitPAS call.");
        dlt_user_log_write_finish(auStack_830);
      }
      iVar1 = -0x140001;
    }
    else {
      iVar1 = persIpcInitPAS_DBus_high(param_1);
      if (iVar1 == 0) {
        DAT_3570fd60 = 1;
        goto LAB_356f6d3c;
      }
    }
    dlt_unregister_context((undefined *)0x6ae1fdf8);
  }
  else {
    iVar1 = -0x14ffff;
  }
LAB_356f6d3c:
  pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
  return iVar1;
}



//==== persIpcSendRequestToPCL @ 356f6de0 size=112

undefined4
persIpcSendRequestToPCL(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 == 0) {
    if (DAT_3570fd60 == 1) {
      uVar2 = persIpcSendRequestToPCL_DBus_high(param_1,param_2,param_3,1,param_4);
    }
    else {
      uVar2 = 0xffeb0001;
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
  }
  else {
    uVar2 = 0xffeb0001;
  }
  return uVar2;
}



//==== persIpcRegisterToPAS @ 356f6e58 size=304

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persIpcRegisterToPAS(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined1 auStack_838 [2072];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 != 0) {
    return -0x14ffff;
  }
  if (DAT_3570fd60 == 0) {
    dlt_register_context((undefined *)0x6ae1fdf8,&DAT_357028c4,"PersistenceCommonIPC Context");
    if (param_2 == 0 || param_1 == 0) {
      if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
         (iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_838,"Invalid parameter in persIpcRegisterToPAS call.");
        dlt_user_log_write_finish(auStack_838);
      }
      iVar1 = -0x140001;
    }
    else {
      iVar1 = persIpcRegisterToPAS_DBus_high(param_1,param_2,param_3,param_4);
      if (iVar1 == 0) {
        DAT_3570fd60 = 2;
        goto LAB_356f6eb0;
      }
    }
    dlt_unregister_context((undefined *)0x6ae1fdf8);
  }
  else {
    iVar1 = -0x14ffff;
  }
LAB_356f6eb0:
  pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
  return iVar1;
}



//==== persIpcUnRegisterFromPAS @ 356f6fa8 size=124

int persIpcUnRegisterFromPAS(undefined4 param_1)

{
  int iVar1;
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 == 0) {
    if (DAT_3570fd60 == 2) {
      iVar1 = persIpcUnRegisterFromPAS_DBus_high(param_1);
      if (iVar1 == 0) {
        DAT_3570fd60 = 0;
        dlt_unregister_context((undefined *)0x6ae1fdf8);
      }
    }
    else {
      iVar1 = -0x14ffff;
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
  }
  else {
    iVar1 = -0x14ffff;
  }
  return iVar1;
}



//==== persIpcSendConfirmationToPAS @ 356f7034 size=104

undefined4 persIpcSendConfirmationToPAS(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 == 0) {
    if (DAT_3570fd60 == 2) {
      uVar2 = persIpcSendConfirmationToPAS_DBus_high(param_1,param_2);
    }
    else {
      uVar2 = 0xffeb0001;
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
  }
  else {
    uVar2 = 0xffeb0001;
  }
  return uVar2;
}



//==== persIpcRegisterShutdownClient @ 356f70a4 size=280

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 persIpcRegisterShutdownClient(undefined4 param_1,undefined4 param_2,int param_3)

{
  int iVar1;
  undefined1 auStack_830 [2072];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 == 0) {
    if (DAT_3570fd60 - 1U < 2) {
      if (param_3 == 0) {
        if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
           (iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
          dlt_user_log_write_string
                    (auStack_830,"Invalid parameter in persIpcRegisterShutdownClient call.");
          dlt_user_log_write_finish(auStack_830);
        }
        iVar1 = -0x140001;
      }
      else {
        iVar1 = persIpcRegisterShutdownClient_DBus_high(param_1,param_2,param_3);
      }
    }
    else {
      iVar1 = -0x14ffff;
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
    if (iVar1 == -0x140001) {
      return 5;
    }
    if (iVar1 == 0) {
      return 1;
    }
  }
  return 2;
}



//==== persIpcUnRegisterShutdownClient @ 356f71d4 size=128

undefined4 persIpcUnRegisterShutdownClient(undefined4 param_1)

{
  int iVar1;
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 == 0) {
    if (DAT_3570fd60 - 1U < 2) {
      iVar1 = persIpcUnRegisterShutdownClient_DBus_high(param_1);
    }
    else {
      iVar1 = -0x14ffff;
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
    if (iVar1 == -0x140001) {
      return 5;
    }
    if (iVar1 == 0) {
      return 1;
    }
  }
  return 2;
}



//==== persIpcLifecycleRequestComplete @ 356f725c size=136

undefined4 persIpcLifecycleRequestComplete(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 == 0) {
    if (DAT_3570fd60 - 1U < 2) {
      iVar1 = persIpcLifecycleRequestComplete_DBus_high(param_1,param_2);
    }
    else {
      iVar1 = -0x14ffff;
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
    if (iVar1 == -0x140001) {
      return 5;
    }
    if (iVar1 == 0) {
      return 1;
    }
  }
  return 2;
}



//==== persIpcRegisterSpecificNotifyOnChange @ 356f72ec size=104

undefined4 persIpcRegisterSpecificNotifyOnChange(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 == 0) {
    if (DAT_3570fd60 == 2) {
      uVar2 = persIpcRegisterSpecificNotifyOnChange_DBus_high(param_1,param_2);
    }
    else {
      uVar2 = 0xffeb0001;
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
  }
  else {
    uVar2 = 0xffeb0001;
  }
  return uVar2;
}



//==== persIpcRegisterNotifyOnChange @ 356f735c size=20

void persIpcRegisterNotifyOnChange(undefined4 param_1)

{
  persIpcRegisterSpecificNotifyOnChange(param_1,0);
  return;
}



//==== persIpcUnRegisterSpecificNotifyOnChange @ 356f7364 size=96

undefined4 persIpcUnRegisterSpecificNotifyOnChange(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 == 0) {
    if (DAT_3570fd60 == 2) {
      uVar2 = persIpcUnRegisterSpecificNotifyOnChange_DBus_high(param_1);
    }
    else {
      uVar2 = 0xffeb0001;
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
  }
  else {
    uVar2 = 0xffeb0001;
  }
  return uVar2;
}



//==== persIpcUnRegisterNotifyOnChange @ 356f73cc size=20

void persIpcUnRegisterNotifyOnChange(void)

{
  persIpcUnRegisterSpecificNotifyOnChange(0);
  return;
}



//==== persIpcSendChangeNotification @ 356f73d4 size=136

undefined4
persIpcSendChangeNotification
          (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
          undefined4 param_5)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd48);
  if (iVar1 == 0) {
    if (DAT_3570fd60 == 2) {
      uVar2 = persIpcSendChangeNotification_DBus_high(param_1,param_2,param_3,param_4,param_5);
    }
    else {
      uVar2 = 0xffeb0001;
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd48);
  }
  else {
    uVar2 = 0xffeb0001;
  }
  return uVar2;
}



//==== FUN_356f776c @ 356f776c size=336

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356f776c(char *param_1,char *param_2,int *param_3)

{
  int iVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 *puVar5;
  undefined4 *puVar6;
  undefined1 auStack_838 [2072];
  
  if (param_3 == (int *)0x0 || param_1 == (char *)0x0) {
    uVar4 = 0xffebffff;
  }
  else {
    iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fdc4);
    iVar3 = DAT_3570fddc;
    if (iVar1 != 0) {
      if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
         (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_838,"Failed to lock DBus client info list mutex.");
        dlt_user_log_write_finish(auStack_838);
      }
      return 0xffeb0001;
    }
    if (DAT_3570fddc != 0) {
      puVar6 = (undefined4 *)(DAT_3570fdc0 + -4);
      iVar1 = 0;
      do {
        puVar6 = puVar6 + 1;
        puVar5 = (undefined4 *)*puVar6;
        if (((puVar5 != (undefined4 *)0x0) && (iVar2 = strcmp(param_1,(char *)*puVar5), iVar2 == 0))
           && ((param_2 == (char *)0x0 || (iVar2 = strcmp(param_2,(char *)puVar5[1]), iVar2 == 0))))
        {
          uVar4 = 0;
          *param_3 = iVar1;
          goto LAB_356f7810;
        }
        iVar1 = iVar1 + 1;
      } while (iVar1 != iVar3);
    }
    uVar4 = 0xffebfffd;
LAB_356f7810:
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fdc4);
  }
  return uVar4;
}



//==== FUN_356f78d4 @ 356f78d4 size=880

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356f78d4(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined4 local_844;
  undefined1 auStack_840 [2076];
  
  iVar1 = g_dbus_method_invocation_get_sender(param_2);
  if (iVar1 == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840,"g_dbus_method_invocation_get_sender call failed.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar1 = -0x14ffff;
  }
  else {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840,"PersistenceAdminRequestCompleted called by ");
        dlt_user_log_write_string(auStack_840,iVar1);
        dlt_user_log_write_string(auStack_840,"with params : RequestId=");
        dlt_user_log_write_uint32(auStack_840,param_3);
        dlt_user_log_write_string(auStack_840,"and StatusFlag=");
        dlt_user_log_write_int(auStack_840,param_4);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar2 = FUN_356f776c(iVar1,0,&local_844);
    if (iVar2 == 0) {
      iVar1 = (*DAT_3570fde8)(local_844,param_3,param_4);
      if (iVar1 != 0) {
        if ((_DAT_6ae1fe00 == (char *)0x0) || (*_DAT_6ae1fe00 < '\x02')) goto LAB_356f79d8;
        iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string
                    (auStack_840,
                     "PersistenceAdminRequestCompleted client callback failed with error code :");
          dlt_user_log_write_int(auStack_840,iVar1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      if (_DAT_6ae1fe00 == (char *)0x0) {
        iVar1 = -0x140003;
        goto LAB_356f79d8;
      }
      if (*_DAT_6ae1fe00 < '\x02') {
        iVar1 = -0x140003;
      }
      else {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_840,"DBus client not registered. BusName :");
          dlt_user_log_write_string(auStack_840,iVar1);
          dlt_user_log_write_finish(auStack_840);
        }
        iVar1 = -0x140003;
      }
    }
  }
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840,"Call PersistenceAdminRequestCompleted complete.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_356f79d8:
  oip_persistence_admin_complete_persistence_admin_request_completed(param_1,param_2,iVar1);
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840,"Called PersistenceAdminRequestCompleted complete.");
      dlt_user_log_write_finish(auStack_840);
      return 1;
    }
  }
  return 1;
}



//==== FUN_356f7c88 @ 356f7c88 size=584

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356f7c88(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  int local_834;
  undefined1 auStack_830 [2076];
  
  local_834 = 0;
  DAT_3570fdec = node_state_life_cycle_consumer_skeleton_new();
  if (DAT_3570fdec == 0) {
    if (_DAT_6ae1fe00 == (char *)0x0) {
      iVar1 = 0;
    }
    else if (*_DAT_6ae1fe00 < '\x02') {
      iVar1 = 0;
    }
    else {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_830,"Failed to create NodeStateLifeCycleConsumerSkeleton object.");
        dlt_user_log_write_finish(auStack_830);
      }
      iVar1 = DAT_3570fdec;
    }
  }
  else {
    DAT_3570fdf0 = g_signal_connect_data
                             (DAT_3570fdec,"handle-lifecycle-request",&LAB_356f85dc,0,0,0);
    if (DAT_3570fdf0 == 0) {
      if ((_DAT_6ae1fe00 == (char *)0x0) || (*_DAT_6ae1fe00 < '\x02')) {
        iVar1 = DAT_3570fdec;
        goto LAB_356f7e0c;
      }
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_830,"Failed to connect signal handler for LifecycleRequest.");
        dlt_user_log_write_finish(auStack_830);
      }
      iVar1 = DAT_3570fdec;
    }
    else {
      uVar2 = g_dbus_interface_skeleton_get_type();
      uVar2 = g_type_check_instance_cast(DAT_3570fdec,uVar2);
      iVar1 = g_dbus_interface_skeleton_export
                        (uVar2,param_1,"/org/genivi/persistence/LifecycleConsumer",&local_834);
      if (iVar1 != 0) {
        return 1;
      }
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_830,"Failed to export NodeStateLifeCycleConsumer interface. Error :");
          dlt_user_log_write_string(auStack_830,*(undefined4 *)(local_834 + 8));
          dlt_user_log_write_finish(auStack_830);
        }
      }
      g_error_free(local_834);
      iVar1 = DAT_3570fdec;
    }
  }
  if (DAT_3570fdf0 != 0) {
    g_signal_handler_disconnect();
    DAT_3570fdf0 = 0;
    iVar1 = DAT_3570fdec;
  }
LAB_356f7e0c:
  if (iVar1 != 0) {
    g_object_unref();
    DAT_3570fdec = 0;
  }
  return 0;
}



//==== FUN_356f8778 @ 356f8778 size=132

void FUN_356f8778(void)

{
  undefined4 uVar1;
  int iVar2;
  
  iVar2 = DAT_3570fdec;
  if (DAT_3570fdec == 0) {
    iVar2 = 0;
  }
  else {
    uVar1 = g_dbus_interface_skeleton_get_type();
    g_type_check_instance_cast(iVar2,uVar1);
    g_dbus_interface_skeleton_unexport();
    iVar2 = DAT_3570fdec;
  }
  if (DAT_3570fdf0 == 0) {
    if (iVar2 == 0) {
      return;
    }
  }
  else {
    g_signal_handler_disconnect();
    DAT_3570fdf0 = 0;
    if (DAT_3570fdec == 0) {
      return;
    }
  }
  g_object_unref();
  DAT_3570fdec = 0;
  return;
}



//==== FUN_356f8808 @ 356f8808 size=1036

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356f8808(void)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 *puVar3;
  uint uVar4;
  void *__ptr;
  undefined4 *puVar5;
  undefined1 auStack_838 [2072];
  
  prctl(0xf,"pcom_pas_loop",0,0,0);
  g_type_init();
  DAT_3570fe28 = g_main_context_new();
  g_main_context_push_thread_default();
  DAT_3570fd6c = g_main_loop_new(DAT_3570fe28,0);
  if (DAT_3570fd6c == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_838,"Failed to create DBus main loop.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    iVar2 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd70);
    if (iVar2 == 0) {
      DAT_3570fd88 = 1;
      pthread_cond_signal((pthread_cond_t *)&DAT_3570fd90);
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd70);
    }
    else if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_838,"Failed to lock mutex.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else {
    uVar1 = g_bus_own_name(1,"org.genivi.persistence.admin",0,&LAB_356f7f0c,&LAB_356f7620,
                           &LAB_356f7464,0,0);
    g_main_loop_run(DAT_3570fd6c);
    g_bus_unown_name(uVar1);
    g_main_loop_unref(DAT_3570fd6c);
    DAT_3570fd6c = 0;
  }
  FUN_356f8778();
  iVar2 = DAT_3570fdf8;
  if (DAT_3570fdf8 == 0) {
    iVar2 = 0;
  }
  else {
    uVar1 = g_dbus_interface_skeleton_get_type();
    g_type_check_instance_cast(iVar2,uVar1);
    g_dbus_interface_skeleton_unexport();
    iVar2 = DAT_3570fdf8;
  }
  if (DAT_3570fdfc != 0) {
    g_signal_handler_disconnect();
    DAT_3570fdfc = 0;
    iVar2 = DAT_3570fdf8;
  }
  if (DAT_3570fe00 != 0) {
    g_signal_handler_disconnect();
    DAT_3570fe00 = 0;
    iVar2 = DAT_3570fdf8;
  }
  if (DAT_3570fe04 != 0) {
    g_signal_handler_disconnect();
    DAT_3570fe04 = 0;
    iVar2 = DAT_3570fdf8;
  }
  if (iVar2 != 0) {
    g_object_unref();
    DAT_3570fdf8 = 0;
  }
  iVar2 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fdc4);
  if (iVar2 == 0) {
    __ptr = DAT_3570fdc0;
    if (DAT_3570fddc != 0) {
      uVar4 = 0;
      do {
        puVar3 = *(undefined4 **)((int)__ptr + uVar4 * 4);
        puVar5 = (undefined4 *)((int)__ptr + uVar4 * 4);
        if (puVar3 != (undefined4 *)0x0) {
          if ((void *)*puVar3 != (void *)0x0) {
            free((void *)*puVar3);
            puVar3 = (undefined4 *)*puVar5;
          }
          if ((void *)puVar3[1] != (void *)0x0) {
            free((void *)puVar3[1]);
            puVar3 = (undefined4 *)*puVar5;
          }
          if ((void *)puVar3[2] != (void *)0x0) {
            free((void *)puVar3[2]);
            puVar3 = (undefined4 *)*puVar5;
          }
          if (puVar3[4] != 0) {
            g_object_unref();
            puVar3 = *(undefined4 **)((int)DAT_3570fdc0 + uVar4 * 4);
            __ptr = DAT_3570fdc0;
          }
          if (puVar3[3] != 0) {
            g_object_unref();
            __ptr = DAT_3570fdc0;
          }
        }
        uVar4 = uVar4 + 1;
      } while (uVar4 < DAT_3570fddc);
    }
    free(__ptr);
    DAT_3570fdc0 = (void *)0x0;
    DAT_3570fddc = 0;
    DAT_3570fe2c = 0;
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fdc4);
  }
  else if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_838,"Failed to lock DBus client info list mutex.");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  pthread_mutex_destroy((pthread_mutex_t *)&DAT_3570fdc4);
  g_main_context_pop_thread_default(DAT_3570fe28);
  pthread_cond_destroy((pthread_cond_t *)&DAT_3570fe30);
  pthread_cond_destroy((pthread_cond_t *)&DAT_3570fd90);
  return 0;
}



//==== FUN_356f8c78 @ 356f8c78 size=460

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356f8c78(pthread_cond_t *param_1)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  pthread_condattr_t pStack_834;
  undefined1 auStack_830 [2072];
  
  iVar1 = pthread_condattr_init(&pStack_834);
  if (iVar1 != 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_830,"Failed to create default cond attributes object. Error :");
        dlt_user_log_write_int(auStack_830,iVar1);
        dlt_user_log_write_finish(auStack_830);
      }
    }
    return 0xffeb0001;
  }
  iVar1 = pthread_condattr_setclock(&pStack_834,1);
  if (iVar1 == 0) {
    iVar1 = pthread_cond_init(param_1,&pStack_834);
    uVar3 = 0;
    if (iVar1 == 0) goto LAB_356f8dc0;
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"Failed to create cond object. Error :");
        dlt_user_log_write_int(auStack_830,iVar1);
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
    iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_830,"Failed to set cond clock attribute. Error :");
      dlt_user_log_write_int(auStack_830,iVar1);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  uVar3 = 0xffeb0001;
LAB_356f8dc0:
  pthread_condattr_destroy(&pStack_834);
  return uVar3;
}



//==== FUN_356f8e64 @ 356f8e64 size=1108

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356f8e64(undefined4 param_1,undefined4 param_2,uint *param_3)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  int local_838;
  int local_834;
  undefined1 auStack_830 [2072];
  
  local_834 = 0;
  if (param_3 == (uint *)0x0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"Invalid parameter received in PersAdminRequestCB.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fdc4);
    if (iVar1 == 0) {
      if ((*param_3 < DAT_3570fddc) && (iVar1 = *(int *)(DAT_3570fdc0 + *param_3 * 4), iVar1 != 0))
      {
        if (param_3[1] == *(uint *)(iVar1 + 0x18)) {
          if (*(int *)(iVar1 + 0xc) != 0) {
            iVar2 = oip_persistence_adminconsumer_call_persistence_admin_request_finish
                              (*(int *)(iVar1 + 0xc),&local_838,param_2,&local_834);
            iVar1 = local_838;
            if (iVar2 == 0) {
              if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x02' < *_DAT_6ae1fe00)) {
                iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,3);
                if (0 < iVar1) {
                  dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
                  dlt_user_log_write_string
                            (auStack_830,
                             "DBus PersistenceAdminRequest call failed with DBus error :");
                  dlt_user_log_write_string(auStack_830,*(undefined4 *)(local_834 + 8));
                  dlt_user_log_write_finish(auStack_830);
                }
              }
              g_error_free(local_834);
            }
            else {
              if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
                iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,4);
                if (0 < iVar2) {
                  dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
                  dlt_user_log_write_string
                            (auStack_830,
                             "Notified client. DBus PersistenceAdminRequest call for application: ")
                  ;
                  dlt_user_log_write_string
                            (auStack_830,*(undefined4 *)(*(int *)(DAT_3570fdc0 + *param_3 * 4) + 8))
                  ;
                  dlt_user_log_write_string(auStack_830," returned output error code : ");
                  dlt_user_log_write_int(auStack_830,local_838);
                  dlt_user_log_write_finish(auStack_830);
                }
              }
              if ((param_3[2] == 1) && (iVar1 != 0x140001)) {
                if (iVar1 == 0) {
                  uVar3 = 1;
                }
                else {
                  uVar3 = 0x8000;
                }
                iVar1 = (*DAT_3570fde8)(*param_3,param_3[1],uVar3);
                if (((iVar1 != 0) && (_DAT_6ae1fe00 != (char *)0x0)) && ('\x01' < *_DAT_6ae1fe00)) {
                  iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
                  if (0 < iVar2) {
                    dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
                    dlt_user_log_write_string
                              (auStack_830,
                               "PersistenceAdminRequestCompleted client callback failed with error code :"
                              );
                    dlt_user_log_write_int(auStack_830,iVar1);
                    dlt_user_log_write_finish(auStack_830);
                  }
                }
              }
            }
            *(undefined1 *)(*(int *)(DAT_3570fdc0 + *param_3 * 4) + 0x14) = 0;
          }
        }
        else if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
            dlt_user_log_write_string(auStack_830,"Invalid request received :");
            dlt_user_log_write_int(auStack_830,param_3[1]);
            dlt_user_log_write_finish(auStack_830);
          }
        }
      }
      else if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_830,"Invalid client received :");
          dlt_user_log_write_int(auStack_830,*param_3);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fdc4);
    }
    else if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"Failed to lock DBus client info list mutex.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    if (param_3 != (uint *)0x0) {
      free(param_3);
      return;
    }
  }
  return;
}



//==== FUN_356f9494 @ 356f9494 size=2788

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356f9494(void)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  char *pcVar6;
  int local_840;
  int local_83c;
  undefined1 auStack_838 [2072];
  
  local_840 = 0;
  prctl(0xf,"pcom_pcl_loop",0,0,0);
  g_type_init();
  DAT_3570fe28 = g_main_context_new();
  g_main_context_push_thread_default();
  iVar2 = g_dbus_address_get_for_bus_sync(1,0,&local_840);
  if (iVar2 == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
        pcVar6 = "Failed to get bus address. Error :";
LAB_356f96f8:
        dlt_user_log_write_string(auStack_838,pcVar6);
        dlt_user_log_write_string(auStack_838,*(undefined4 *)(local_840 + 8));
        dlt_user_log_write_finish(auStack_838);
      }
    }
LAB_356f9714:
    g_error_free(local_840);
  }
  else {
    DAT_3570fdf4 = g_dbus_connection_new_for_address_sync(iVar2,9,0,0,&local_840);
    if (DAT_3570fdf4 == 0) {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
          pcVar6 = "Failed to obtain a DBus connection. Error :";
          goto LAB_356f96f8;
        }
      }
      goto LAB_356f9714;
    }
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_838,"Successfully connected to D-Bus.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    DAT_3570fd6c = g_main_loop_new(DAT_3570fe28,0);
    iVar3 = DAT_3570fdf4;
    if (DAT_3570fd6c == 0) {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_838,"Failed to create PCL DBus main loop.");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      goto LAB_356f971c;
    }
    local_83c = 0;
    DAT_3570fe64 = oip_persistence_adminconsumer_skeleton_new();
    if (DAT_3570fe64 == 0) {
      iVar3 = 0;
      if (_DAT_6ae1fe00 != (char *)0x0) {
        if (*_DAT_6ae1fe00 < '\x02') {
          iVar3 = 0;
        }
        else {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_838,"Failed to create PersistenceAdminconsumer skeleton.");
            dlt_user_log_write_finish(auStack_838);
          }
          iVar3 = DAT_3570fe64;
        }
      }
LAB_356f961c:
      if (DAT_3570fe68 != 0) {
        g_signal_handler_disconnect();
        iVar3 = DAT_3570fe64;
      }
LAB_356f9624:
      if (iVar3 != 0) {
        g_object_unref();
        DAT_3570fe64 = 0;
      }
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
          dlt_user_log_write_string
                    (auStack_838,"Failed to export object for org.genivi.persistence.adminconsumer")
          ;
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
    else {
      DAT_3570fe68 = g_signal_connect_data
                               (DAT_3570fe64,"handle-persistence-admin-request",&LAB_356f9310,0,0,0)
      ;
      if (DAT_3570fe68 == 0) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_838,"Failed to connect signal handler for PersAdminRequest.");
            dlt_user_log_write_finish(auStack_838);
          }
          iVar3 = DAT_3570fe64;
          goto LAB_356f961c;
        }
        iVar3 = DAT_3570fe64;
        goto LAB_356f9624;
      }
      uVar4 = g_dbus_interface_skeleton_get_type();
      uVar5 = g_type_check_instance_cast(DAT_3570fe64,uVar4);
      iVar3 = g_dbus_interface_skeleton_export
                        (uVar5,iVar3,"/org/genivi/persistence/adminconsumer",&local_83c);
      if (iVar3 == 0) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_838,"Failed to export PersistenceAdminconsumer interface. Error :");
            dlt_user_log_write_string(auStack_838,*(undefined4 *)(local_83c + 8));
            dlt_user_log_write_finish(auStack_838);
          }
        }
        g_error_free(local_83c);
        iVar3 = DAT_3570fe64;
        goto LAB_356f961c;
      }
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,4);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
          dlt_user_log_write_string
                    (auStack_838,
                     "Successfully exported object for org.genivi.persistence.adminconsumer");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      iVar3 = DAT_3570fdf4;
      local_83c = 0;
      DAT_3570fe6c = oip_persistence_pcl_skeleton_new();
      if (DAT_3570fe6c == 0) {
        if (_DAT_6ae1fe00 != (char *)0x0) {
          if ('\x01' < *_DAT_6ae1fe00) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
              dlt_user_log_write_string(auStack_838,"Failed to create PersistencePcl skeleton.");
              dlt_user_log_write_finish(auStack_838);
            }
          }
          goto LAB_356f9d24;
        }
      }
      else {
        uVar4 = g_type_check_instance_cast(DAT_3570fe6c,uVar4);
        iVar3 = g_dbus_interface_skeleton_export
                          (uVar4,iVar3,"/org/genivi/persistence/pcl",&local_83c);
        if (iVar3 == 0) {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_838,"Failed to export PersistencePcl interface. Error :");
              dlt_user_log_write_string(auStack_838,*(undefined4 *)(local_83c + 8));
              dlt_user_log_write_finish(auStack_838);
            }
          }
          g_error_free(local_83c);
          g_object_unref(DAT_3570fe6c);
          DAT_3570fe6c = 0;
LAB_356f9d24:
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_838,"Failed to export object for org.genivi.persistence.pcl");
              dlt_user_log_write_finish(auStack_838);
            }
          }
        }
        else {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,4);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_838,"Successfully exported object for org.genivi.persistence.pcl");
              dlt_user_log_write_finish(auStack_838);
            }
          }
          iVar3 = FUN_356f7c88(DAT_3570fdf4);
          if (iVar3 != 0) {
            if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
              iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,4);
              if (0 < iVar3) {
                dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
                dlt_user_log_write_string
                          (auStack_838,
                           "Successfully exported object for org.genivi.NodeStateManager.LifeCycleConsumer"
                          );
                dlt_user_log_write_finish(auStack_838);
              }
            }
            bVar1 = true;
            DAT_3570fd68 = 1;
            goto LAB_356f9720;
          }
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_838,
                         "Failed to export object for org.genivi.NodeStateManager.LifeCycleConsumer"
                        );
              dlt_user_log_write_finish(auStack_838);
            }
          }
        }
      }
    }
  }
LAB_356f971c:
  bVar1 = false;
LAB_356f9720:
  iVar3 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd70);
  if (iVar3 == 0) {
    DAT_3570fd88 = 1;
    pthread_cond_signal((pthread_cond_t *)&DAT_3570fd90);
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd70);
  }
  else if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_838,"Failed to lock main loop mutex (thread).");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  if (bVar1) {
    g_main_loop_run(DAT_3570fd6c);
    DAT_3570fd68 = 0;
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x04' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,5);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_838,"Exited from g_main_loop_run.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  if (DAT_3570fd6c != 0) {
    g_main_loop_unref();
    DAT_3570fd6c = 0;
  }
  iVar3 = DAT_3570fe64;
  if (DAT_3570fe64 == 0) {
    iVar3 = 0;
  }
  else {
    uVar4 = g_dbus_interface_skeleton_get_type();
    g_type_check_instance_cast(iVar3,uVar4);
    g_dbus_interface_skeleton_unexport();
    iVar3 = DAT_3570fe64;
  }
  if (DAT_3570fe68 != 0) {
    g_signal_handler_disconnect();
    DAT_3570fdfc = 0;
    iVar3 = DAT_3570fe64;
  }
  if (iVar3 != 0) {
    g_object_unref();
    DAT_3570fe64 = 0;
  }
  iVar3 = DAT_3570fe6c;
  if (DAT_3570fe6c != 0) {
    uVar4 = g_dbus_interface_skeleton_get_type();
    g_type_check_instance_cast(iVar3,uVar4);
    g_dbus_interface_skeleton_unexport();
    if (DAT_3570fe6c != 0) {
      g_object_unref();
      DAT_3570fe6c = 0;
    }
  }
  FUN_356f8778();
  if (DAT_3570fe70 != 0) {
    g_signal_handler_disconnect(DAT_3570fe74);
    DAT_3570fe70 = 0;
  }
  if (DAT_3570fe74 != 0) {
    g_object_unref();
    DAT_3570fe74 = 0;
  }
  if (DAT_3570fdf4 != 0) {
    g_object_unref();
  }
  if (iVar2 != 0) {
    g_free(iVar2);
  }
  if (DAT_3570fe78 != 0) {
    pthread_join(DAT_3570fe78,(void **)0x0);
    DAT_3570fe78 = 0;
  }
  g_main_context_pop_thread_default(DAT_3570fe28);
  pthread_cond_destroy((pthread_cond_t *)&DAT_3570fe30);
  pthread_cond_destroy((pthread_cond_t *)&DAT_3570fd90);
  return 0;
}



//==== FUN_356fa07c @ 356fa07c size=68

void FUN_356fa07c(void)

{
  if (DAT_3570eb74 != -1) {
    close(DAT_3570eb74);
  }
  if (DAT_3570fe7c == (void *)0xffffffff) {
    return;
  }
  munmap(DAT_3570fe7c,0xe008);
  return;
}



//==== FUN_356fa0bc @ 356fa0bc size=204

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356fa0bc(void)

{
  int iVar1;
  int *piVar2;
  int iVar3;
  char *pcVar4;
  undefined1 auStack_828 [2076];
  
  iVar1 = flock(DAT_3570eb74,8);
  if (-1 < iVar1) {
    return 1;
  }
  piVar2 = __errno_location();
  iVar1 = *piVar2;
  if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
     (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,2), 0 < iVar3)) {
    dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
    dlt_user_log_write_string
              (auStack_828," Failed to unlock SharedMemory synchronization file, errno:");
    pcVar4 = strerror(iVar1);
    dlt_user_log_write_string(auStack_828,pcVar4);
    dlt_user_log_write_finish(auStack_828);
  }
  return 0;
}



//==== FUN_356fa218 @ 356fa218 size=312

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356fa218(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_820 [2064];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fe80);
  if (iVar1 == 0) {
    while ((DAT_3570fe98 & 1) == 0) {
      pthread_cond_wait((pthread_cond_t *)&DAT_3570fe30,(pthread_mutex_t *)&DAT_3570fe80);
    }
    if ((DAT_3570fe98 & 1) == 0) {
      uVar2 = 0xffeb0001;
    }
    else {
      uVar2 = DAT_3570fe9c;
    }
    DAT_3570fe98 = 0;
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fe80);
    return uVar2;
  }
  if ((_DAT_6ae1fe00 == (char *)0x0) || (*_DAT_6ae1fe00 < '\x02')) {
    return 0xffeb0001;
  }
  iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_820,2);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"COMMON_IPC >>");
    dlt_user_log_write_string(auStack_820,"Failed to lock DBus async response mutex for wait.");
    dlt_user_log_write_finish(auStack_820);
  }
  return 0xffeb0001;
}



//==== FUN_356fa374 @ 356fa374 size=224

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356fa374(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (DAT_3570fd68 != '\0') {
    if (DAT_3570fd6c == 0) {
      return 0;
    }
    g_main_loop_quit();
    g_main_context_wakeup(DAT_3570fe28);
    return 0;
  }
  if ((_DAT_6ae1fe00 == (char *)0x0) || (*_DAT_6ae1fe00 < '\x02')) {
    return 0xffeb0001;
  }
  iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_820,2);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"COMMON_IPC >>");
    dlt_user_log_write_string(auStack_820,"PCL DBus connection not initialized.");
    dlt_user_log_write_finish(auStack_820);
  }
  return 0xffeb0001;
}



//==== FUN_356fa3f4 @ 356fa3f4 size=196

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356fa3f4(undefined4 param_1)

{
  int iVar1;
  undefined1 auStack_830 [2076];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fe80);
  if (iVar1 == 0) {
    DAT_3570fe98 = 1;
    DAT_3570fe9c = param_1;
    pthread_cond_signal((pthread_cond_t *)&DAT_3570fe30);
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fe80);
    return;
  }
  if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
     (iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
    dlt_user_log_write_string(auStack_830,"Failed to lock DBus async response flag mutex.");
    dlt_user_log_write_finish(auStack_830);
  }
  return;
}



//==== FUN_356fa4cc @ 356fa4cc size=1344

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356fa4cc(uint *param_1)

{
  int iVar1;
  undefined4 uVar2;
  uint uVar3;
  undefined4 *puVar4;
  uint uVar5;
  uint uVar6;
  int local_844;
  undefined1 auStack_840 [2076];
  
  local_844 = 0;
  if (param_1 == (uint *)0x0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840,"Invalid parameter received in PersAdminRequestCB.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    uVar2 = 0xffebffff;
    goto LAB_356fa584;
  }
  uVar3 = *param_1;
  uVar5 = param_1[1];
  uVar6 = param_1[2];
  if (DAT_3570fd68 == '\0') {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840,"DBus connection not initialized.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
LAB_356fa56c:
    uVar2 = 0xffeb0001;
  }
  else {
    iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fdc4);
    if (iVar1 != 0) {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_840,"Failed to lock DBus client info list mutex.");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_356fa56c;
    }
    if ((uVar3 < DAT_3570fddc) &&
       (puVar4 = *(undefined4 **)(DAT_3570fdc0 + uVar3 * 4), puVar4 != (undefined4 *)0x0)) {
      if (puVar4[3] == 0) {
        uVar2 = oip_persistence_adminconsumer_proxy_new_sync
                          (DAT_3570fdf4,3,*puVar4,puVar4[1],0,&local_844);
        iVar1 = DAT_3570fdc0;
        puVar4[3] = uVar2;
        puVar4 = *(undefined4 **)(iVar1 + uVar3 * 4);
        if (puVar4[3] == 0) {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840,"DBus PersAdminConsumer proxy creation failed with error:");
              dlt_user_log_write_string(auStack_840,*(undefined4 *)(local_844 + 8));
              dlt_user_log_write_finish(auStack_840);
            }
          }
          g_error_free(local_844);
          uVar2 = 0xffeb0001;
          goto LAB_356fa668;
        }
      }
      iVar1 = puVar4[4];
      if (iVar1 == 0) {
        uVar2 = g_cancellable_new();
        iVar1 = DAT_3570fdc0;
        puVar4[4] = uVar2;
        puVar4 = *(undefined4 **)(iVar1 + uVar3 * 4);
        iVar1 = puVar4[4];
        if (iVar1 == 0) {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840,"DBus async request cancellable object creation failed.");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          uVar2 = 0xffeb0001;
          goto LAB_356fa668;
        }
      }
      if (*(char *)(puVar4 + 5) == '\x01') {
        g_cancellable_cancel();
        iVar1 = *(int *)(*(int *)(DAT_3570fdc0 + uVar3 * 4) + 0x10);
      }
      g_cancellable_reset(iVar1);
      iVar1 = *(int *)(DAT_3570fdc0 + uVar3 * 4);
      oip_persistence_adminconsumer_call_persistence_admin_request
                (*(undefined4 *)(iVar1 + 0xc),uVar6,uVar5,*(undefined4 *)(iVar1 + 0x10),FUN_356f8e64
                 ,param_1);
      iVar1 = DAT_3570fdc0;
      *(undefined1 *)(*(int *)(DAT_3570fdc0 + uVar3 * 4) + 0x14) = 1;
      *(uint *)(*(int *)(iVar1 + uVar3 * 4) + 0x18) = uVar5;
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_840,"Sent async request to application : ");
          dlt_user_log_write_string
                    (auStack_840,*(undefined4 *)(*(int *)(DAT_3570fdc0 + uVar3 * 4) + 8));
          dlt_user_log_write_string(auStack_840,"with Bus Name : \"");
          dlt_user_log_write_string(auStack_840,**(undefined4 **)(DAT_3570fdc0 + uVar3 * 4));
          dlt_user_log_write_string(auStack_840,"\" and Object Path : \"");
          dlt_user_log_write_string
                    (auStack_840,*(undefined4 *)(*(int *)(DAT_3570fdc0 + uVar3 * 4) + 4));
          dlt_user_log_write_string(auStack_840,"\" Flags=");
          dlt_user_log_write_int(auStack_840,uVar6);
          dlt_user_log_write_string(auStack_840," RequestId=");
          dlt_user_log_write_int(auStack_840,uVar5);
          dlt_user_log_write_string(auStack_840,&DAT_357036c0);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      uVar2 = 0x140001;
      param_1 = (uint *)0x0;
    }
    else {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_840,"Invalid client specified :");
          dlt_user_log_write_int(auStack_840,uVar3);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      uVar2 = 0xffebffff;
    }
LAB_356fa668:
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fdc4);
  }
  if (param_1 != (uint *)0x0) {
    free(param_1);
  }
LAB_356fa584:
  FUN_356fa3f4(uVar2);
  return 0;
}



//==== FUN_356faa78 @ 356faa78 size=240

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356faa78(void)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 auStack_828 [2076];
  
  DAT_3570fea0 = g_dbus_connection_signal_subscribe
                           (DAT_3570fdf4,0,"org.genivi.persistence.pcl","PersistenceResChange",
                            "/org/genivi/persistence/pcl",0,0,FUN_356fc3a4,0,0);
  if (DAT_3570fea0 == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_828,"Failed to connect signal handler for PersistenceResChange.");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    uVar1 = 0xffeb0001;
  }
  else {
    uVar1 = 0;
  }
  FUN_356fa3f4(uVar1);
  return 0;
}



//==== FUN_356fab8c @ 356fab8c size=364

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356fab8c(int param_1)

{
  int iVar1;
  int iVar2;
  undefined4 *__ptr;
  undefined1 auStack_830 [2076];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fdc4);
  iVar2 = DAT_3570fdc0;
  if (iVar1 != 0) {
    if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
       (iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_830,"Failed to lock DBus client info list mutex.");
      dlt_user_log_write_finish(auStack_830);
    }
    return 0xffeb0001;
  }
  __ptr = *(undefined4 **)(DAT_3570fdc0 + param_1 * 4);
  if (__ptr != (undefined4 *)0x0) {
    if ((void *)*__ptr != (void *)0x0) {
      free((void *)*__ptr);
      __ptr = *(undefined4 **)(iVar2 + param_1 * 4);
    }
    if ((void *)__ptr[1] != (void *)0x0) {
      free((void *)__ptr[1]);
      __ptr = *(undefined4 **)(iVar2 + param_1 * 4);
    }
    if ((void *)__ptr[2] != (void *)0x0) {
      free((void *)__ptr[2]);
      __ptr = *(undefined4 **)(iVar2 + param_1 * 4);
    }
    if (__ptr[4] != 0) {
      g_object_unref();
      __ptr = *(undefined4 **)(DAT_3570fdc0 + param_1 * 4);
      iVar2 = DAT_3570fdc0;
    }
    if (__ptr[3] != 0) {
      g_object_unref();
      __ptr = *(undefined4 **)(DAT_3570fdc0 + param_1 * 4);
      iVar2 = DAT_3570fdc0;
    }
    free(__ptr);
    *(undefined4 *)(iVar2 + param_1 * 4) = 0;
  }
  pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fdc4);
  return 0;
}



//==== FUN_356fb0e0 @ 356fb0e0 size=4040

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4
FUN_356fb0e0(undefined4 param_1,undefined4 param_2,char *param_3,char *param_4,char *param_5,
            undefined4 param_6,undefined4 param_7)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  size_t sVar5;
  void *pvVar6;
  char *pcVar7;
  int *piVar8;
  uint uVar9;
  uint uVar10;
  uint uVar11;
  undefined4 *__ptr;
  int *piVar12;
  undefined1 auStack_840 [2076];
  
  if ((param_4 == (char *)0x0 || param_3 == (char *)0x0) || (param_5 == (char *)0x0)) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_840,"Invalid parameter in RegisterPersAdminNotification handler.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar3 = -0x140001;
    goto LAB_356fb324;
  }
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840,"RegisterPersAdminNotification called for BusName :");
      dlt_user_log_write_string(auStack_840,param_3);
      dlt_user_log_write_string(auStack_840,"ObjName :");
      dlt_user_log_write_string(auStack_840,param_4);
      dlt_user_log_write_string(auStack_840,"AppName :");
      dlt_user_log_write_string(auStack_840,param_5);
      dlt_user_log_write_string(auStack_840,"with params : NotificationFlag=");
      dlt_user_log_write_int(auStack_840,param_6);
      dlt_user_log_write_string(auStack_840," TimeoutMs=");
      dlt_user_log_write_int(auStack_840,param_7);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar3 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fdc4);
  uVar10 = DAT_3570fddc;
  if (iVar3 == 0) {
    if (DAT_3570fddc == 0) {
      iVar3 = -0x140003;
      uVar11 = 0;
    }
    else {
      piVar8 = DAT_3570fdc0 + -1;
      uVar11 = 0;
      do {
        piVar8 = piVar8 + 1;
        if ((*piVar8 != 0) && (iVar3 = strcmp(param_5,*(char **)(*piVar8 + 8)), iVar3 == 0)) {
          if (uVar11 < uVar10) {
            iVar3 = 0;
            if (_DAT_6ae1fe00 != (char *)0x0) {
              if (*_DAT_6ae1fe00 < '\x03') {
                iVar3 = 0;
              }
              else {
                iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,3);
                if (0 < iVar3) {
                  dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
                  dlt_user_log_write_string(auStack_840,"Application");
                  dlt_user_log_write_string(auStack_840,param_5);
                  dlt_user_log_write_string(auStack_840,"already registered. Updating DBus info...")
                  ;
                  dlt_user_log_write_finish(auStack_840);
                }
                iVar3 = 0;
              }
            }
          }
          else {
            iVar3 = -0x140003;
            uVar11 = 0;
          }
          goto LAB_356fb530;
        }
        uVar11 = uVar11 + 1;
      } while (uVar11 != uVar10);
      iVar3 = -0x140003;
      uVar11 = 0;
    }
LAB_356fb530:
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fdc4);
    if (iVar3 != 0) goto LAB_356fb1b4;
    iVar3 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fdc4);
    if (iVar3 == 0) {
      piVar12 = DAT_3570fdc0 + uVar11;
      piVar8 = (int *)DAT_3570fdc0[uVar11];
      if (piVar8 == (int *)0x0) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string(auStack_840,"Invalid client info for clientID =");
            dlt_user_log_write_uint(auStack_840,uVar11);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar3 = -0x140003;
      }
      else {
        pvVar6 = (void *)*piVar8;
        if (pvVar6 != (void *)0x0) {
          if (((piVar8[1] != 0) && (_DAT_6ae1fe00 != (char *)0x0)) && ('\x03' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string(auStack_840,"Updating bus name :");
              dlt_user_log_write_string(auStack_840,*(undefined4 *)DAT_3570fdc0[uVar11]);
              dlt_user_log_write_string(auStack_840,&DAT_35703960);
              dlt_user_log_write_string(auStack_840,param_3);
              dlt_user_log_write_string(auStack_840," object path :");
              dlt_user_log_write_string(auStack_840,*(undefined4 *)(DAT_3570fdc0[uVar11] + 4));
              dlt_user_log_write_string(auStack_840,&DAT_35703960);
              dlt_user_log_write_string(auStack_840,param_4);
              dlt_user_log_write_finish(auStack_840);
            }
            piVar12 = DAT_3570fdc0 + uVar11;
            piVar8 = (int *)DAT_3570fdc0[uVar11];
            pvVar6 = (void *)*piVar8;
            if (pvVar6 == (void *)0x0) goto LAB_356fb984;
          }
          free(pvVar6);
          piVar8 = (int *)*piVar12;
        }
LAB_356fb984:
        sVar5 = strlen(param_3);
        pvVar6 = malloc(sVar5 + 1);
        *piVar8 = (int)pvVar6;
        if (*(char **)*piVar12 == (char *)0x0) {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840,"Error allocating memory for client info data (busName).");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          iVar3 = -0x140006;
        }
        else {
          iVar3 = 0;
          snprintf(*(char **)*piVar12,sVar5 + 1,"%s",param_3);
        }
        piVar8 = DAT_3570fdc0;
        iVar4 = DAT_3570fdc0[uVar11];
        if (*(void **)(iVar4 + 4) != (void *)0x0) {
          free(*(void **)(iVar4 + 4));
          iVar4 = piVar8[uVar11];
        }
        sVar5 = strlen(param_4);
        pvVar6 = malloc(sVar5 + 1);
        *(void **)(iVar4 + 4) = pvVar6;
        iVar4 = piVar8[uVar11];
        if (*(char **)(iVar4 + 4) == (char *)0x0) {
          if ((_DAT_6ae1fe00 == (char *)0x0) || (*_DAT_6ae1fe00 < '\x02')) {
            iVar3 = -0x140006;
          }
          else {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840,"Error allocating memory for client info data (objPath).");
              dlt_user_log_write_finish(auStack_840);
            }
            iVar3 = -0x140006;
            iVar4 = DAT_3570fdc0[uVar11];
          }
        }
        else {
          snprintf(*(char **)(iVar4 + 4),sVar5 + 1,"%s",param_4);
          iVar4 = DAT_3570fdc0[uVar11];
        }
        if (*(int *)(iVar4 + 0xc) != 0) {
          g_object_unref();
          *(undefined4 *)(DAT_3570fdc0[uVar11] + 0xc) = 0;
        }
      }
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fdc4);
      if (iVar3 == 0) goto LAB_356fb324;
    }
    else {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_840,"Failed to lock DBus client info list mutex.");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar3 = -0x14ffff;
    }
    if (_DAT_6ae1fe00 == (char *)0x0) goto LAB_356fb338;
    if ('\x01' < *_DAT_6ae1fe00) {
      iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (iVar4 < 1) goto LAB_356fb324;
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      pcVar7 = "Failed to update DBus info. Error code:";
LAB_356fb298:
      dlt_user_log_write_string(auStack_840,pcVar7);
      dlt_user_log_write_int(auStack_840,iVar3);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840,"Failed to lock DBus client info list mutex.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    uVar11 = 0;
LAB_356fb1b4:
    iVar3 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fdc4);
    if (iVar3 == 0) {
      if (DAT_3570fddc == 0) {
        if (DAT_3570fe2c != 0) {
          uVar10 = 0;
          bVar1 = false;
          goto LAB_356fb674;
        }
        sVar5 = 0x60;
        DAT_3570fe2c = 0x18;
        uVar9 = 0;
        uVar10 = 0;
LAB_356fbfd0:
        uVar2 = DAT_3570fe2c;
        DAT_3570fdc0 = realloc(DAT_3570fdc0,sVar5);
        if (DAT_3570fdc0 != (int *)0x0) {
          bVar1 = false;
          memset(DAT_3570fdc0 + uVar9,0,(uVar2 - uVar9) * 4);
          goto LAB_356fb674;
        }
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_840,"Error re-allocating memory for client info mapping list.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        DAT_3570fe2c = uVar9;
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string(auStack_840,"Error reallocating DBus client list.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
LAB_356fbfb0:
        bVar1 = true;
        iVar3 = -0x140006;
        goto LAB_356fb234;
      }
      if (*DAT_3570fdc0 == 0) {
        uVar10 = 0;
      }
      else {
        uVar10 = 0;
        piVar8 = DAT_3570fdc0;
        do {
          uVar10 = uVar10 + 1;
          if (uVar10 == DAT_3570fddc) {
            if (DAT_3570fe2c <= uVar10) {
              sVar5 = DAT_3570fe2c << 3;
              uVar9 = DAT_3570fe2c;
              DAT_3570fe2c = DAT_3570fe2c << 1;
              goto LAB_356fbfd0;
            }
            bVar1 = false;
            goto LAB_356fb674;
          }
          piVar8 = piVar8 + 1;
        } while (*piVar8 != 0);
      }
      bVar1 = true;
LAB_356fb674:
      __ptr = malloc(0x1c);
      if (__ptr == (undefined4 *)0x0) {
        if (_DAT_6ae1fe00 != (char *)0x0) {
          if (*_DAT_6ae1fe00 < '\x02') {
            bVar1 = true;
            iVar3 = -0x140006;
            goto LAB_356fb234;
          }
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string(auStack_840,"Error allocating memory for client info.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_356fbfb0;
      }
      *__ptr = 0;
      __ptr[1] = 0;
      __ptr[2] = 0;
      __ptr[3] = 0;
      __ptr[4] = 0;
      __ptr[5] = 0;
      __ptr[6] = 0;
      sVar5 = strlen(param_3);
      pcVar7 = malloc(sVar5 + 1);
      *__ptr = pcVar7;
      if (pcVar7 == (char *)0x0) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_840,"Error allocating memory for client info data (busName).");
            dlt_user_log_write_finish(auStack_840);
          }
        }
LAB_356fbdf0:
        iVar3 = -0x140006;
      }
      else {
        snprintf(pcVar7,sVar5 + 1,"%s",param_3);
        sVar5 = strlen(param_4);
        pcVar7 = malloc(sVar5 + 1);
        __ptr[1] = pcVar7;
        if (pcVar7 == (char *)0x0) {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840,"Error allocating memory for client info data (objName).");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          goto LAB_356fbdf0;
        }
        snprintf(pcVar7,sVar5 + 1,"%s",param_4);
        sVar5 = strlen(param_5);
        pcVar7 = malloc(sVar5 + 1);
        __ptr[2] = pcVar7;
        if (pcVar7 == (char *)0x0) {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840,"Error allocating memory for client info data (appName).");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          goto LAB_356fbdf0;
        }
        snprintf(pcVar7,sVar5 + 1,"%s",param_5);
        if (bVar1) {
          uVar11 = uVar10;
        }
        else {
          uVar11 = DAT_3570fddc;
          DAT_3570fddc = DAT_3570fddc + 1;
        }
        DAT_3570fdc0[uVar11] = (int)__ptr;
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string(auStack_840,"ClientId :");
            dlt_user_log_write_uint32(auStack_840,uVar11);
            dlt_user_log_write_string(auStack_840,"for BusName :");
            dlt_user_log_write_string(auStack_840,param_3);
            dlt_user_log_write_string(auStack_840,"ObjName :");
            dlt_user_log_write_string(auStack_840,param_4);
            dlt_user_log_write_string(auStack_840,"AppName :");
            dlt_user_log_write_string(auStack_840,param_5);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar3 = 0;
        __ptr = (undefined4 *)0x0;
      }
LAB_356fb7b0:
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fdc4);
      if (__ptr != (undefined4 *)0x0) {
        if ((void *)*__ptr != (void *)0x0) {
          free((void *)*__ptr);
        }
        if ((void *)__ptr[1] != (void *)0x0) {
          free((void *)__ptr[1]);
        }
        if ((void *)__ptr[2] != (void *)0x0) {
          free((void *)__ptr[2]);
        }
        free(__ptr);
      }
    }
    else {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_840,"Failed to lock DBus client info list mutex.");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar3 = -0x14ffff;
      bVar1 = false;
LAB_356fb234:
      __ptr = (undefined4 *)0x0;
      if (bVar1) goto LAB_356fb7b0;
    }
    if (iVar3 == 0) {
      iVar3 = (*DAT_3570fde0)(param_5,uVar11,param_6,param_7);
      if (iVar3 != 0) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_840,
                       "RegisterPersAdminNotification client callback failed with error code :");
            dlt_user_log_write_int(auStack_840,iVar3);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        FUN_356fab8c(uVar11);
      }
    }
    else {
      if (_DAT_6ae1fe00 == (char *)0x0) goto LAB_356fb338;
      if ('\x01' < *_DAT_6ae1fe00) {
        iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          pcVar7 = "Failed to add the DBus client to the list. Error :";
          goto LAB_356fb298;
        }
      }
    }
  }
LAB_356fb324:
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
    iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840,"Call RegisterPersAdminNotification complete.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_356fb338:
  oip_persistence_admin_complete_register_pers_admin_notification(param_1,param_2,iVar3);
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840,"Called RegisterPersAdminNotification complete.");
      dlt_user_log_write_finish(auStack_840);
      return 1;
    }
  }
  return 1;
}



//==== FUN_356fc3a4 @ 356fc3a4 size=684

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_356fc3a4(void)

{
  int iVar1;
  int in_stack_00000004;
  undefined1 auStack_828 [2076];
  
  if (in_stack_00000004 == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_828,"NULL parameter received in PersistenceResChange.");
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  else {
    DAT_3570fea8 = 0;
    g_variant_get(in_stack_00000004,"(usuuu)",&DAT_3570feac,&DAT_3570fea8,&DAT_3570feb0,
                  &DAT_3570feb4,&DAT_3570feb8);
    if (DAT_3570fea8 == 0) {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
          dlt_user_log_write_string
                    (auStack_828,"Invalid parameter received in PersistenceResChange.");
          dlt_user_log_write_finish(auStack_828);
        }
      }
    }
    else {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_828,"Application ");
          dlt_user_log_write_string(auStack_828,DAT_3570febc);
          dlt_user_log_write_string(auStack_828,"received PersistenceResChange DBus notification :")
          ;
          dlt_user_log_write_string(auStack_828,"keyNotifStatus =");
          dlt_user_log_write_uint(auStack_828,DAT_3570feac);
          dlt_user_log_write_string(auStack_828,"ldbid =");
          dlt_user_log_write_uint(auStack_828,DAT_3570feb0);
          dlt_user_log_write_string(auStack_828,"resourceID =");
          dlt_user_log_write_string(auStack_828,DAT_3570fea8);
          dlt_user_log_write_string(auStack_828,"userNo =");
          dlt_user_log_write_uint(auStack_828,DAT_3570feb4);
          dlt_user_log_write_string(auStack_828,"seatNo =");
          dlt_user_log_write_uint(auStack_828,DAT_3570feb8);
          dlt_user_log_write_finish(auStack_828);
        }
      }
      DAT_3570fec0 = DAT_3570feac;
      DAT_3570fec4 = DAT_3570feb0;
      DAT_3570fecc = DAT_3570feb4;
      DAT_3570fed0 = DAT_3570feb8;
      DAT_3570fec8 = DAT_3570fea8;
      if (DAT_3570fed4 != (code *)0x0) {
        (*DAT_3570fed4)(&DAT_3570fec0);
      }
      g_free(DAT_3570fea8);
      DAT_3570fea8 = 0;
    }
  }
  return;
}



//==== FUN_356fc74c @ 356fc74c size=208

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356fc74c(void)

{
  int *piVar1;
  int iVar2;
  char *pcVar3;
  int iVar4;
  undefined1 auStack_828 [2076];
  
  iVar4 = flock(DAT_3570eb74,2);
  if (-1 < iVar4) {
    return 1;
  }
  piVar1 = __errno_location();
  iVar4 = *piVar1;
  if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
     (iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,2), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
    dlt_user_log_write_string
              (auStack_828," Failed to lock SharedMemory synchronization file, errno:");
    pcVar3 = strerror(iVar4);
    dlt_user_log_write_string(auStack_828,pcVar3);
    dlt_user_log_write_finish(auStack_828);
  }
  return 0;
}



//==== FUN_356fc780 @ 356fc780 size=2024

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_356fc780(char *param_1)

{
  __mode_t __mask;
  int *piVar1;
  int iVar2;
  int iVar3;
  char *pcVar4;
  char *__dest;
  int iVar5;
  char *__dest_00;
  int iVar6;
  char *pcVar7;
  int iVar8;
  undefined1 auStack_840 [2076];
  
  __mask = umask(0);
  piVar1 = __errno_location();
  *piVar1 = 0;
  DAT_3570eb74 = open("/tmp/.persIpcDBusNotificationListSync",0x42,0x1b6);
  iVar6 = *piVar1;
  if (DAT_3570eb74 == -1) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar8 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar8) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_840," Open of the shared memory synchronization file failed, errno:");
        pcVar4 = strerror(iVar6);
        dlt_user_log_write_string(auStack_840,pcVar4);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    umask(__mask);
    goto LAB_356fc87c;
  }
  iVar6 = FUN_356fc74c();
  if (iVar6 == 1) {
    *piVar1 = 0;
    iVar6 = shm_open("/persIpcDBusNotificationListSHM",0x2c2,0x1b6);
    iVar8 = *piVar1;
    umask(__mask);
    if (iVar6 == -1) {
      if (iVar8 == 0x11) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
          iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
          if (0 < iVar6) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_840,
                       " SharedMemory-area for resources notification list already created. Try to open it O_RDWR"
                      );
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar6 = shm_open("/persIpcDBusNotificationListSHM",2,0x1b6);
        if (iVar6 == -1) {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar6) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string(auStack_840," Open SHM-area for flash table failed, errno:")
              ;
              dlt_user_log_write_int(auStack_840,0x11);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        else {
          iVar8 = 0;
          DAT_3570fe7c = mmap((void *)0x0,0xe008,3,1,iVar6,0);
          close(iVar6);
          pcVar4 = DAT_3570fe7c;
          if (DAT_3570fe7c == (char *)0xffffffff) goto LAB_356fcf0c;
          iVar6 = strcmp("DIRTY",DAT_3570fe7c);
          if (iVar6 == 0) goto LAB_356fc93c;
          while( true ) {
            iVar6 = iVar8 * 0x1c0;
            iVar2 = strcmp("NO_RESOURCE_ID",pcVar4 + iVar6 + 8);
            if (iVar2 != 0) {
              iVar2 = 0;
              while( true ) {
                iVar5 = iVar6 + iVar2 * 0x30;
                pcVar7 = pcVar4 + iVar5 + 0x58;
                iVar3 = strcmp(param_1,pcVar7);
                if (iVar3 == 0) {
                  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x02' < *_DAT_6ae1fe00)) {
                    iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,3);
                    if (0 < iVar3) {
                      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
                      dlt_user_log_write_string(auStack_840," DBus unique name:");
                      dlt_user_log_write_string(auStack_840,DAT_3570fe7c + iVar5 + 0x48);
                      dlt_user_log_write_string(auStack_840," corresponding to application:");
                      dlt_user_log_write_string(auStack_840,param_1);
                      dlt_user_log_write_string(auStack_840," registered for resource:");
                      dlt_user_log_write_string(auStack_840,DAT_3570fe7c + iVar6 + 8);
                      dlt_user_log_write_string(auStack_840," it\'s obsolete!");
                      dlt_user_log_write_finish(auStack_840);
                    }
                    pcVar7 = DAT_3570fe7c + iVar6 + iVar2 * 0x30 + 0x58;
                    pcVar4 = DAT_3570fe7c;
                  }
                  memset(pcVar4 + iVar6 + iVar2 * 0x30 + 0x48,0,0x10);
                  strncpy(pcVar4 + iVar6 + iVar2 * 0x30 + 0x48,"NO_DBUS_NAME",0xf);
                  memset(pcVar7,0,0x20);
                  strncpy(pcVar7,"NO_APP_NAME",0x1f);
                }
                iVar2 = iVar2 + 1;
                if (iVar2 == 8) break;
                pcVar4 = DAT_3570fe7c;
              }
            }
            iVar8 = iVar8 + 1;
            if (iVar8 == 0x80) break;
            pcVar4 = DAT_3570fe7c;
          }
        }
      }
      else if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar6 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
        if (0 < iVar6) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string
                    (auStack_840," Create SharedMemory-area for flash table failed, errno:");
          dlt_user_log_write_int(auStack_840,iVar8);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
        iVar8 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
        if (0 < iVar8) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_840," Create SharedMemory-area new.");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      *piVar1 = 0;
      iVar8 = ftruncate(iVar6,0xe008);
      if (iVar8 == -1) {
        iVar6 = *piVar1;
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar8 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
          if (0 < iVar8) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string(auStack_840," Set size");
            dlt_user_log_write_uint(auStack_840,0xe008);
            pcVar4 = "of the SharedMemory-area for resources notification list failed, errno:";
LAB_356fcb50:
            dlt_user_log_write_string(auStack_840,pcVar4);
            dlt_user_log_write_int(auStack_840,iVar6);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      else {
        DAT_3570fe7c = mmap((void *)0x0,0xe008,3,1,iVar6,0);
        close(iVar6);
        pcVar4 = DAT_3570fe7c;
        if (DAT_3570fe7c == (char *)0xffffffff) {
LAB_356fcf0c:
          iVar6 = *piVar1;
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar8 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar8) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              pcVar4 = " Map SharedMemory-area for resources notification list failed, errno:";
              goto LAB_356fcb50;
            }
          }
        }
        else {
LAB_356fc93c:
          *pcVar4 = '\0';
          pcVar4[1] = '\0';
          pcVar4[2] = '\0';
          pcVar4[3] = '\0';
          pcVar4[4] = '\0';
          pcVar4[5] = '\0';
          pcVar4[6] = '\0';
          pcVar4[7] = '\0';
          strncpy(pcVar4,"DIRTY",7);
          pcVar7 = pcVar4 + 8;
          do {
            memset(pcVar7,0,0x40);
            __dest = pcVar7 + 0x40;
            strncpy(pcVar7,"NO_RESOURCE_ID",0x3f);
            do {
              __dest_00 = __dest + 0x10;
              memset(__dest,0,0x10);
              strncpy(__dest,"NO_DBUS_NAME",0xf);
              memset(__dest_00,0,0x20);
              __dest = __dest + 0x30;
              strncpy(__dest_00,"NO_APP_NAME",0x1f);
            } while (__dest != pcVar7 + 0x1c0);
            pcVar7 = __dest;
          } while (__dest != pcVar4 + 0xe008);
          *pcVar4 = '\0';
          pcVar4[1] = '\0';
          pcVar4[2] = '\0';
          pcVar4[3] = '\0';
          pcVar4[4] = '\0';
          pcVar4[5] = '\0';
          pcVar4[6] = '\0';
          pcVar4[7] = '\0';
          strncpy(pcVar4,"CLEAN",7);
        }
      }
    }
    iVar6 = FUN_356fa0bc();
  }
  if (iVar6 != 0) {
    return iVar6;
  }
LAB_356fc87c:
  FUN_356fa07c();
  return 0;
}



//==== persIpcInitPAS_DBus_high @ 356fd00c size=1492

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persIpcInitPAS_DBus_high(int *param_1)

{
  bool bVar1;
  bool bVar2;
  int iVar3;
  int iVar4;
  char cVar5;
  undefined1 auStack_830 [2076];
  
  if (DAT_3570fd68 == '\x01') {
    if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
       (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_830,"PAS DBus connection already initialized.");
      dlt_user_log_write_finish(auStack_830);
    }
    iVar3 = -0x14ffff;
LAB_356fd16c:
    bVar1 = false;
LAB_356fd170:
    if (DAT_3570fd68 != '\0') {
      if (iVar3 == 0) {
LAB_356fd21c:
        oip_persistence_admin_emit_service_restart(DAT_3570fdf8);
        return 0;
      }
      bVar2 = false;
      cVar5 = DAT_3570fd68;
      goto LAB_356fd1ec;
    }
    bVar2 = false;
  }
  else {
    if (param_1 == (int *)0x0) {
      if ((_DAT_6ae1fe00 == (char *)0x0) || (*_DAT_6ae1fe00 < '\x02')) {
LAB_356fd2e4:
        iVar3 = -0x140001;
      }
      else {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
          dlt_user_log_write_string
                    (auStack_830,"Invalid parameter in persIpcInitPAS_DBus_high call.");
          dlt_user_log_write_finish(auStack_830);
        }
        iVar3 = -0x140001;
      }
      goto LAB_356fd16c;
    }
    if (((*param_1 == 0) || (param_1[1] == 0)) || (param_1[2] == 0)) {
      if ((_DAT_6ae1fe00 == (char *)0x0) || (*_DAT_6ae1fe00 < '\x02')) goto LAB_356fd2e4;
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"Invalid parameter in persIpcInitPAS_DBus_high call.")
        ;
        dlt_user_log_write_finish(auStack_830);
      }
      iVar3 = -0x140001;
      goto LAB_356fd16c;
    }
    DAT_3570fde0 = *param_1;
    DAT_3570fde4 = param_1[1];
    DAT_3570fde8 = param_1[2];
    iVar3 = FUN_356f8c78(&DAT_3570fd90);
    if (iVar3 != 0) {
      if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
         (iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"Failed to init PAS main loop thread cond. Error :");
        dlt_user_log_write_int(auStack_830,iVar3);
        dlt_user_log_write_finish(auStack_830);
      }
      goto LAB_356fd16c;
    }
    iVar3 = FUN_356f8c78(&DAT_3570fe30);
    if (iVar3 != 0) {
      if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
         (iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"Failed to init async response cond. Error :");
        dlt_user_log_write_int(auStack_830,iVar3);
        dlt_user_log_write_finish(auStack_830);
      }
      pthread_cond_destroy((pthread_cond_t *)&DAT_3570fd90);
      goto LAB_356fd16c;
    }
    iVar3 = pthread_create((pthread_t *)&DAT_3570fed8,(pthread_attr_t *)0x0,FUN_356f8808,(void *)0x0
                          );
    if (iVar3 != 0) {
      if ((_DAT_6ae1fe00 == (char *)0x0) || (*_DAT_6ae1fe00 < '\x02')) {
        bVar1 = true;
        iVar3 = -0x14ffff;
      }
      else {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_830,"Failed to create PAS loop thread.");
          dlt_user_log_write_finish(auStack_830);
        }
        bVar1 = true;
        iVar3 = -0x14ffff;
      }
      goto LAB_356fd170;
    }
    iVar3 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd70);
    if (iVar3 == 0) {
      while ((DAT_3570fd88 & 1) == 0) {
        pthread_cond_wait((pthread_cond_t *)&DAT_3570fd90,(pthread_mutex_t *)&DAT_3570fd70);
      }
      DAT_3570fd88 = 0;
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd70);
      if (DAT_3570fd68 != '\0') goto LAB_356fd21c;
      bVar2 = true;
      bVar1 = true;
    }
    else {
      if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
         (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"Failed to lock main loop mutex for wait.");
        dlt_user_log_write_finish(auStack_830);
      }
      bVar2 = true;
      if (DAT_3570fd68 != '\0') {
        bVar1 = true;
        iVar3 = -0x14ffff;
        cVar5 = DAT_3570fd68;
        goto LAB_356fd1ec;
      }
      bVar1 = true;
    }
  }
  cVar5 = '\0';
  if (_DAT_6ae1fe00 != (char *)0x0) {
    if (*_DAT_6ae1fe00 < '\x02') {
      cVar5 = '\0';
    }
    else {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"PAS DBus connection setup failed.");
        dlt_user_log_write_finish(auStack_830);
      }
      cVar5 = DAT_3570fd68;
    }
  }
  iVar3 = -0x14ffff;
LAB_356fd1ec:
  if (cVar5 == '\x01') {
    g_main_loop_quit(DAT_3570fd6c);
    g_main_context_wakeup(DAT_3570fe28);
  }
  if ((!bVar2) && (bVar1)) {
    pthread_cond_destroy((pthread_cond_t *)&DAT_3570fe30);
    pthread_cond_destroy((pthread_cond_t *)&DAT_3570fd90);
  }
  return iVar3;
}



//==== persIpcSendRequestToPCL_DBus_high @ 356fd66c size=212

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4
persIpcSendRequestToPCL_DBus_high(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  int iVar3;
  undefined1 auStack_828 [2072];
  
  puVar1 = malloc(0xc);
  if (puVar1 != (undefined4 *)0x0) {
    *puVar1 = param_1;
    puVar1[1] = param_2;
    puVar1[2] = param_3;
    g_main_context_invoke(DAT_3570fe28,FUN_356fa4cc,puVar1);
    uVar2 = FUN_356fa218();
    return uVar2;
  }
  if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
     (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,2), 0 < iVar3)) {
    dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
    dlt_user_log_write_string(auStack_828,"Failed to allocate memory for request context.");
    dlt_user_log_write_finish(auStack_828);
  }
  return 0xffebfff8;
}



//==== persIpcRegisterToPAS_DBus_high @ 356fd758 size=2704

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persIpcRegisterToPAS_DBus_high(int *param_1,char *param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  bool bVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  size_t sVar6;
  char cVar7;
  bool bVar8;
  int *local_864;
  int local_84c;
  int local_848;
  int local_844;
  undefined1 auStack_840 [2076];
  
  local_84c = 0;
  if (param_2 == (char *)0x0 || param_1 == (int *)0x0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_840,"Invalid parameter in persIpcRegisterToPAS_DBus_high call.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else {
    iVar3 = *param_1;
    if (iVar3 != 0) {
      DAT_3570fe60 = iVar3;
      if (DAT_3570fd68 == '\0') {
        iVar3 = FUN_356f8c78(&DAT_3570fd90);
        if (iVar3 == 0) {
          iVar3 = FUN_356f8c78(&DAT_3570fe30);
          if (iVar3 != 0) {
            if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
              iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
              if (0 < iVar4) {
                dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
                dlt_user_log_write_string
                          (auStack_840,"Failed to init PCL async response cond. Error :");
                dlt_user_log_write_int(auStack_840,iVar3);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar3 = -0x14ffff;
            pthread_cond_destroy((pthread_cond_t *)&DAT_3570fd90);
            goto LAB_356fdcc0;
          }
          iVar3 = pthread_create((pthread_t *)&DAT_3570fed8,(pthread_attr_t *)0x0,FUN_356f9494,
                                 (void *)0x0);
          if (iVar3 != 0) {
            if (_DAT_6ae1fe00 == (char *)0x0) {
LAB_356fe0bc:
              bVar8 = true;
              iVar3 = -0x14ffff;
            }
            else {
              if ('\x01' < *_DAT_6ae1fe00) {
                iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
                if (0 < iVar3) {
                  dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
                  dlt_user_log_write_string(auStack_840,"Failed to create PCL DBus thread.");
                  dlt_user_log_write_finish(auStack_840);
                }
                goto LAB_356fe0bc;
              }
              bVar8 = true;
              iVar3 = -0x14ffff;
            }
            goto LAB_356fdcc4;
          }
          iVar3 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fd70);
          if (iVar3 != 0) {
            if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
              iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
              if (0 < iVar3) {
                dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
                dlt_user_log_write_string(auStack_840,"Failed to lock main loop thread mutex.");
                dlt_user_log_write_finish(auStack_840);
              }
            }
            bVar8 = true;
            if (DAT_3570fd68 == '\0') {
              bVar1 = true;
              iVar3 = -0x14ffff;
              goto LAB_356fdcdc;
            }
            bVar1 = true;
            iVar3 = -0x14ffff;
            cVar7 = DAT_3570fd68;
            goto LAB_356fdd5c;
          }
          while ((DAT_3570fd88 & 1) == 0) {
            pthread_cond_wait((pthread_cond_t *)&DAT_3570fd90,(pthread_mutex_t *)&DAT_3570fd70);
          }
          DAT_3570fd88 = 0;
          pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fd70);
          if (DAT_3570fd68 != '\0') {
            bVar8 = false;
            goto LAB_356fd848;
          }
          bVar1 = true;
          iVar3 = 0;
          bVar8 = bVar1;
LAB_356fdcdc:
          if (_DAT_6ae1fe00 == (char *)0x0) {
            cVar7 = '\0';
          }
          else if (*_DAT_6ae1fe00 < '\x02') {
            cVar7 = '\0';
          }
          else {
            iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar4) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string(auStack_840,"PCL DBus connection setup failed.");
              dlt_user_log_write_finish(auStack_840);
            }
            cVar7 = DAT_3570fd68;
          }
          if (iVar3 == 0) {
            iVar3 = -0x14ffff;
          }
        }
        else {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar4) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840,"Failed to init the PCL main loop thread cond. Error :");
              dlt_user_log_write_int(auStack_840,iVar3);
              dlt_user_log_write_finish(auStack_840);
            }
          }
LAB_356fdcc0:
          bVar8 = false;
LAB_356fdcc4:
          if (DAT_3570fd68 == '\0') {
            bVar1 = false;
            goto LAB_356fdcdc;
          }
          if (iVar3 == 0) {
            bVar8 = false;
            goto LAB_356fd848;
          }
          bVar1 = false;
          cVar7 = DAT_3570fd68;
        }
LAB_356fdd5c:
        if (cVar7 == '\x01') {
          FUN_356fa374();
        }
        if ((!bVar1) && (bVar8)) {
          pthread_cond_destroy((pthread_cond_t *)&DAT_3570fe30);
          pthread_cond_destroy((pthread_cond_t *)&DAT_3570fd90);
        }
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_840,"persIpcInitPCL_DBus_high call failed with error code :");
            dlt_user_log_write_int(auStack_840,iVar3);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_356fd7f0;
      }
      bVar8 = true;
LAB_356fd848:
      iVar4 = g_dbus_connection_get_unique_name(DAT_3570fdf4);
      if (iVar4 == 0) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string(auStack_840,"Failed to obtain the unique DBus name.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
LAB_356fda0c:
        iVar3 = -0x14ffff;
      }
      else {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
            dlt_user_log_write_string(auStack_840,"Successfully obtained unique bus name :");
            dlt_user_log_write_string(auStack_840,iVar4);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        if (DAT_3570fe74 != 0) {
LAB_356fd89c:
          local_864 = &local_848;
          local_848 = 0;
          bVar1 = false;
          do {
            iVar5 = oip_persistence_admin_call_register_pers_admin_notification_sync
                              (DAT_3570fe74,iVar4,"/org/genivi/persistence/adminconsumer",param_2,
                               param_3,param_4,&local_844,0,local_864);
            iVar3 = local_844;
            if (iVar5 != 0) {
              if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
                iVar4 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
                if (0 < iVar4) {
                  dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
                  dlt_user_log_write_string
                            (auStack_840,
                             "DBus RegisterPersAdminNotification sync call returned output error code :"
                            );
                  dlt_user_log_write_int(auStack_840,local_844);
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              if (iVar3 == 0) {
                sVar6 = strlen(param_2);
                if (DAT_3570febc != (void *)0x0) {
                  free(DAT_3570febc);
                }
                DAT_3570febc = malloc(sVar6 + 1);
                if (DAT_3570febc == (char *)0x0) {
                  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
                    iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
                    if (0 < iVar3) {
                      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
                      dlt_user_log_write_string
                                (auStack_840,"Failed to allocate memory for application name.");
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                }
                else {
                  snprintf(DAT_3570febc,sVar6 + 1,"%s",param_2);
                }
                DAT_3570fedc = param_3;
                DAT_3570fee0 = param_4;
                DAT_3570fea4 = 1;
                return 0;
              }
              goto LAB_356fda14;
            }
            if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
               (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2), 0 < iVar3))
            {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840,
                         "DBus RegisterPersAdminNotification sync call failed with DBus error :");
              dlt_user_log_write_string(auStack_840,*(undefined4 *)(local_848 + 8));
              dlt_user_log_write_finish(auStack_840);
            }
            iVar3 = *(int *)(local_848 + 4);
            g_error_free();
          } while ((iVar3 == 0x18) && (bVar2 = !bVar1, bVar1 = true, bVar2));
          goto LAB_356fda0c;
        }
        DAT_3570fe74 = oip_persistence_admin_proxy_new_sync
                                 (DAT_3570fdf4,3,"org.genivi.persistence.admin",
                                  "/org/genivi/persistence/admin",0,&local_84c);
        if (DAT_3570fe74 == 0) {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840,"DBus PersAdmin proxy creation failed with error: ");
              dlt_user_log_write_string(auStack_840,*(undefined4 *)(local_84c + 8));
              dlt_user_log_write_finish(auStack_840);
            }
          }
          g_error_free(local_84c);
          iVar3 = -0x14ffff;
        }
        else {
          g_dbus_proxy_set_default_timeout(DAT_3570fe74,2000);
          DAT_3570fe70 = g_signal_connect_data(DAT_3570fe74,"service-restart",&LAB_356fc1d4,0,0,0);
          if (DAT_3570fe70 != 0) goto LAB_356fd89c;
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840,"Failed to connect signal handler for ServiceRestart.");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          iVar3 = -0x14ffff;
          g_object_unref(DAT_3570fe74);
          DAT_3570fe74 = 0;
        }
      }
LAB_356fda14:
      if (bVar8) {
        return iVar3;
      }
      goto LAB_356fd7f0;
    }
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_840,"Invalid parameter in persIpcRegisterToPAS_DBus_high call.");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  iVar3 = -0x140001;
LAB_356fd7f0:
  if (DAT_3570fd68 == '\x01') {
    FUN_356fa374();
  }
  return iVar3;
}



//==== FUN_356fe2c0 @ 356fe2c0 size=228

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_356fe2c0(void)

{
  int iVar1;
  int iVar2;
  undefined4 local_82c;
  undefined1 auStack_828 [2072];
  
  prctl(0xf,"pcom_reconnect",0,0,0);
  if (DAT_3570febc != 0) {
    local_82c = DAT_3570fe60;
    iVar1 = persIpcRegisterToPAS_DBus_high(&local_82c,DAT_3570febc,DAT_3570fedc,DAT_3570fee0);
    if (iVar1 != 0) {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_828,"Failed to reconnect to PAS. Error :");
          dlt_user_log_write_int(auStack_828,iVar1);
          dlt_user_log_write_finish(auStack_828);
        }
      }
    }
  }
  return 0;
}



//==== persIpcUnRegisterFromPAS_DBus_high @ 356fe3bc size=928

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persIpcUnRegisterFromPAS_DBus_high(undefined4 param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int local_838;
  int local_834;
  undefined1 auStack_830 [2072];
  
  if (DAT_3570fd68 == '\0') {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"PCL DBus connection not initialized.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
LAB_356fe444:
    bVar1 = false;
  }
  else {
    if (DAT_3570fe74 == 0) {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_830,"DBus PersAdmin proxy not available.");
          dlt_user_log_write_finish(auStack_830);
        }
      }
      goto LAB_356fe444;
    }
    iVar2 = g_dbus_connection_get_unique_name(DAT_3570fdf4);
    if (iVar2 != 0) {
      local_838 = 0;
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x04' < *_DAT_6ae1fe00)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,5);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_830,"DBus UnRegisterPersAdminNotification sync called.")
          ;
          dlt_user_log_write_finish(auStack_830);
        }
      }
      iVar3 = oip_persistence_admin_call_un_register_pers_admin_notification_sync
                        (DAT_3570fe74,iVar2,"/org/genivi/persistence/adminconsumer",param_1,
                         &local_834,0,&local_838);
      iVar2 = local_834;
      if (iVar3 == 0) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_830,
                       "DBus UnRegisterPersAdminNotification sync call failed with DBus error :");
            dlt_user_log_write_string(auStack_830,*(undefined4 *)(local_838 + 8));
            dlt_user_log_write_finish(auStack_830);
          }
        }
        g_error_free(local_838);
        iVar2 = -0x14ffff;
        bVar1 = true;
      }
      else {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
          iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,4);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_830,
                       "DBus UnRegisterPersAdminNotification sync call returned output error code :"
                      );
            dlt_user_log_write_int(auStack_830,local_834);
            dlt_user_log_write_finish(auStack_830);
          }
        }
        if (iVar2 == 0) {
          bVar1 = true;
          DAT_3570fea4 = 0;
          if (DAT_3570febc != (void *)0x0) {
            free(DAT_3570febc);
            DAT_3570febc = (void *)0x0;
          }
        }
        else {
          bVar1 = true;
        }
      }
      goto LAB_356fe450;
    }
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"Failed to obtain the unique DBus name.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    bVar1 = true;
  }
  iVar2 = -0x14ffff;
LAB_356fe450:
  if (DAT_3570eb7c == '\x01') {
    FUN_356fa07c();
    DAT_3570eb7c = '\0';
  }
  if (bVar1) {
    FUN_356fa374();
    return 0;
  }
  return iVar2;
}



//==== persIpcSendConfirmationToPAS_DBus_high @ 356fe7a8 size=584

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 persIpcSendConfirmationToPAS_DBus_high(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  int iVar2;
  int local_830;
  undefined4 local_82c;
  undefined1 auStack_828 [2072];
  
  if (DAT_3570fd68 == '\0') {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_828,"PCL DBus connection not initialized.");
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  else {
    if (DAT_3570fe74 != 0) {
      local_830 = 0;
      iVar2 = oip_persistence_admin_call_persistence_admin_request_completed_sync
                        (DAT_3570fe74,param_1,param_2,&local_82c,0,&local_830);
      uVar1 = local_82c;
      if (iVar2 == 0) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_828,
                       "DBus PersistenceAdminRequestCompleted sync call failed with DBus error :");
            dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_830 + 8));
            dlt_user_log_write_finish(auStack_828);
          }
        }
        g_error_free(local_830);
        return 0xffeb0001;
      }
      if (_DAT_6ae1fe00 == (char *)0x0) {
        return local_82c;
      }
      if (*_DAT_6ae1fe00 < '\x04') {
        return local_82c;
      }
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,4);
      if (iVar2 < 1) {
        return uVar1;
      }
      dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
      dlt_user_log_write_string
                (auStack_828,
                 "DBus PersistenceAdminRequestCompleted sync call returned output error code :");
      dlt_user_log_write_int(auStack_828,local_82c);
      dlt_user_log_write_finish(auStack_828);
      return uVar1;
    }
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_828,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_828,"DBus PersAdmin proxy not available.");
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  return 0xffeb0001;
}



//==== persIpcRegisterShutdownClient_DBus_high @ 356fea1c size=1052

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4
persIpcRegisterShutdownClient_DBus_high(undefined4 param_1,undefined4 param_2,int param_3)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int local_840;
  int local_83c;
  undefined1 auStack_838 [2072];
  
  local_840 = 0;
  if (param_3 == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_838,"Invalid parameter in persIpcRegisterShutdownClient_DBus_high call.")
        ;
        dlt_user_log_write_finish(auStack_838);
      }
    }
    return 0xffebffff;
  }
  DAT_3570fe08 = param_3;
  iVar2 = g_dbus_connection_get_unique_name(DAT_3570fdf4);
  if (iVar2 == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_838,"Failed to obtain the unique DBus name.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_838,"DBus unique name :");
        dlt_user_log_write_string(auStack_838,iVar2);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    if (DAT_3570fee4 == 0) {
      DAT_3570fee4 = node_state_consumer_proxy_new_sync
                               (DAT_3570fdf4,3,"org.genivi.NodeStateManager",
                                "/org/genivi/NodeStateManager/Consumer",0,&local_840);
      if (DAT_3570fee4 == 0) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_838,"Failed to register to NSM as shutdown client.");
            dlt_user_log_write_string(auStack_838,"Failed to create proxy for NSC. Error :");
            dlt_user_log_write_string(auStack_838,*(undefined4 *)(local_840 + 8));
            dlt_user_log_write_finish(auStack_838);
          }
        }
        g_error_free(local_840);
        return 0xffeb0001;
      }
      bVar1 = true;
      g_dbus_proxy_set_default_timeout(DAT_3570fee4,2000);
    }
    else {
      bVar1 = false;
    }
    iVar2 = node_state_consumer_call_register_shutdown_client_sync
                      (DAT_3570fee4,iVar2,"/org/genivi/persistence/LifecycleConsumer",param_1,
                       param_2,&local_83c,0,&local_840);
    if (iVar2 == 0) {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
          dlt_user_log_write_string
                    (auStack_838,"DBus RegisterShutdownClient sync call failed with error :");
          dlt_user_log_write_string(auStack_838,*(undefined4 *)(local_840 + 8));
          dlt_user_log_write_finish(auStack_838);
        }
      }
      g_error_free(local_840);
    }
    else {
      if (local_83c == 1) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
          iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,4);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_838,"COMMON_IPC >>");
            dlt_user_log_write_string(auStack_838,"Registered to NSM as shutdown client.");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        return 0;
      }
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar2 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_838,2);
        if (0 < iVar2) {
          dlt_user_log_write_string
                    (auStack_838,"Failed to register to NSM as shutdown client. Error code :");
          dlt_user_log_write_int(auStack_838,local_83c);
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
    if (bVar1) {
      g_object_unref(DAT_3570fee4);
      DAT_3570fee4 = 0;
      return 0xffeb0001;
    }
  }
  return 0xffeb0001;
}



//==== persIpcUnRegisterShutdownClient_DBus_high @ 356fee8c size=792

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 persIpcUnRegisterShutdownClient_DBus_high(undefined4 param_1)

{
  int iVar1;
  int local_838;
  int local_834;
  undefined1 auStack_830 [2076];
  
  if (DAT_3570fd68 == '\0') {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"DBus connection not initialized.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else if (DAT_3570fee4 == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"DBus NSC proxy not available.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    iVar1 = g_dbus_connection_get_unique_name(DAT_3570fdf4);
    if (iVar1 == 0) {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_830,"Failed to obtain the unique DBus name.");
          dlt_user_log_write_finish(auStack_830);
        }
      }
    }
    else {
      local_838 = 0;
      iVar1 = node_state_consumer_call_un_register_shutdown_client_sync
                        (DAT_3570fee4,iVar1,"/org/genivi/persistence/LifecycleConsumer",param_1,
                         &local_834,0,&local_838);
      if (iVar1 == 0) {
        if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
          iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
            dlt_user_log_write_string
                      (auStack_830,"DBus UnRegisterShutdownClient sync call failed with error :");
            dlt_user_log_write_string(auStack_830,*(undefined4 *)(local_838 + 8));
            dlt_user_log_write_finish(auStack_830);
          }
        }
        g_error_free(local_838);
        return 0xffeb0001;
      }
      if (local_834 == 1) {
        if (_DAT_6ae1fe00 == (char *)0x0) {
          return 0;
        }
        if (*_DAT_6ae1fe00 < '\x04') {
          return 0;
        }
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_830,"Unregistered from NSM as shutdown client.");
          dlt_user_log_write_finish(auStack_830);
        }
        return 0;
      }
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_830,"Failed to unregister from NSM as shutdown client. Error code :");
          dlt_user_log_write_int32(auStack_830,local_834);
          dlt_user_log_write_finish(auStack_830);
        }
      }
    }
  }
  return 0xffeb0001;
}



//==== persIpcLifecycleRequestComplete_DBus_high @ 356ff1e0 size=728

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 persIpcLifecycleRequestComplete_DBus_high(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  undefined4 uVar2;
  int local_838;
  int local_834;
  undefined1 auStack_830 [2072];
  
  if (DAT_3570fee4 == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"DBus NSC proxy not available.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_3570fe0c);
    if (iVar1 == 0) {
      uVar2 = 0;
      if (DAT_3570fe25 == '\x01') {
        local_838 = iVar1;
        iVar1 = node_state_consumer_call_lifecycle_request_complete_sync
                          (DAT_3570fee4,param_1,param_2,&local_834,0,&local_838);
        if (iVar1 == 0) {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_830,"DBus LifecycleRequestComplete sync call failed with error :");
              dlt_user_log_write_string(auStack_830,*(undefined4 *)(local_838 + 8));
              dlt_user_log_write_finish(auStack_830);
            }
          }
          g_error_free(local_838);
          uVar2 = 0xffeb0001;
        }
        else if (local_834 == 1) {
          if (_DAT_6ae1fe00 == (char *)0x0) {
            uVar2 = 0;
          }
          else if ('\x03' < *_DAT_6ae1fe00) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,4);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
              dlt_user_log_write_string(auStack_830,"Confirmed shutdown action finished.");
              dlt_user_log_write_finish(auStack_830);
            }
            uVar2 = 0;
          }
        }
        else {
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
            iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
            if (0 < iVar1) {
              dlt_user_log_write_string
                        (auStack_830,
                         "DBus LifecycleRequestComplete sync call failed with error code :");
              dlt_user_log_write_int(auStack_830,local_834);
              dlt_user_log_write_finish(auStack_830);
            }
          }
          uVar2 = 0xffeb0001;
        }
      }
      else {
        DAT_3570fe24 = 1;
      }
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_3570fe0c);
      return uVar2;
    }
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_830,"Failed to lock g_NSMVariableMtx mutex.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  return 0xffeb0001;
}



//==== persIpcRegisterSpecificNotifyOnChange_DBus_high @ 356ff4ec size=2280

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int persIpcRegisterSpecificNotifyOnChange_DBus_high(int param_1,char *param_2)

{
  char *__src;
  int iVar1;
  char *pcVar2;
  size_t sVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  char *pcVar8;
  char *__dest;
  undefined1 auStack_840 [2076];
  
  if ((param_1 == 0) || (DAT_3570febc == (char *)0x0)) {
    if (_DAT_6ae1fe00 == (char *)0x0) {
      return -0x140001;
    }
    if (*_DAT_6ae1fe00 < '\x02') {
      return -0x140001;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
    if (iVar1 < 1) {
      return -0x140001;
    }
    dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
    dlt_user_log_write_string(auStack_840," NULL parameter passed for registration !");
    dlt_user_log_write_finish(auStack_840);
    return -0x140001;
  }
  if (DAT_3570fed4 == 0) {
    g_main_context_invoke(DAT_3570fe28,FUN_356faa78);
    iVar1 = FUN_356fa218();
    if (iVar1 != 0) {
      return iVar1;
    }
    DAT_3570fed4 = param_1;
  }
  else if (param_1 != DAT_3570fed4) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_840," Only one callback function supported in one context !");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return -0x140009;
  }
  if (param_2 == (char *)0x0) {
    return 0;
  }
  pcVar2 = (char *)g_dbus_connection_get_unique_name(DAT_3570fdf4);
  if (pcVar2 == (char *)0x0) {
    if (_DAT_6ae1fe00 == (char *)0x0) {
      return -0x14ffff;
    }
    if (*_DAT_6ae1fe00 < '\x02') {
      return -0x14ffff;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
    if (iVar1 < 1) {
      return -0x14ffff;
    }
    dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
    dlt_user_log_write_string(auStack_840," Message bus connection it\'s not valid !");
    dlt_user_log_write_finish(auStack_840);
    return -0x14ffff;
  }
  if (DAT_3570eb7c == '\0') {
    iVar1 = FUN_356fc780(DAT_3570febc);
    DAT_3570eb7c = (char)iVar1;
    if (iVar1 == 0) {
      if (_DAT_6ae1fe00 == (char *)0x0) {
        return -0x14ffff;
      }
      if (*_DAT_6ae1fe00 < '\x02') {
        return -0x14ffff;
      }
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (iVar1 < 1) {
        return -0x14ffff;
      }
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840," Notification SharedMemory-area not initialized !");
      dlt_user_log_write_finish(auStack_840);
      return -0x14ffff;
    }
  }
  sVar3 = strlen(param_2);
  if (((0x3f < sVar3) || (sVar3 = strlen(pcVar2), __src = DAT_3570febc, 0xf < sVar3)) ||
     (sVar3 = strlen(DAT_3570febc), 0x1f < sVar3)) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840," Invalid length for parameter!");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return -0x140001;
  }
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x04' < *_DAT_6ae1fe00)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840," Try to add DBus unique name: ");
      dlt_user_log_write_string(auStack_840,pcVar2);
      dlt_user_log_write_string(auStack_840," to notification list for resource:");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar4 = FUN_356fc74c();
  iVar1 = DAT_3570fe7c;
  if (iVar4 != 1) {
    if (_DAT_6ae1fe00 == (char *)0x0) {
      return -0x14ffff;
    }
    if (*_DAT_6ae1fe00 < '\x02') {
      return -0x14ffff;
    }
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
    if (iVar1 < 1) {
      return -0x14ffff;
    }
    dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
    dlt_user_log_write_string(auStack_840," Failed to lock the sync file!");
    dlt_user_log_write_finish(auStack_840);
    return -0x14ffff;
  }
  iVar4 = -1;
  iVar7 = 0;
  pcVar8 = (char *)(DAT_3570fe7c + 8);
  do {
    iVar5 = strcmp(param_2,pcVar8);
    if (iVar5 == 0) {
      iVar5 = -1;
      iVar4 = 0;
      pcVar8 = (char *)(iVar1 + iVar7 * 0x1c0 + 0x48);
      goto LAB_356ff914;
    }
    iVar5 = strcmp("NO_RESOURCE_ID",pcVar8);
    if ((iVar5 == 0) && (iVar4 == -1)) {
      iVar4 = iVar7;
    }
    iVar7 = iVar7 + 1;
    pcVar8 = pcVar8 + 0x1c0;
  } while (iVar7 != 0x80);
  if (iVar4 == -1) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_840,
                   " Not able to add a new resource ID in the list. Notification list is full !");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    goto LAB_356ffb9c;
  }
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x04' < *_DAT_6ae1fe00)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840," resourceID: ");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string
                (auStack_840," not found in the notification list. Add it on free slot: ");
      dlt_user_log_write_int(auStack_840,iVar4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar1 = DAT_3570fe7c;
  iVar4 = iVar4 * 0x1c0;
  pcVar8 = (char *)(DAT_3570fe7c + iVar4 + 8);
  memset(pcVar8,0,0x40);
  strncpy(pcVar8,param_2,0x3f);
  pcVar8 = (char *)(iVar1 + iVar4 + 0x48);
  memset(pcVar8,0,0x10);
  __dest = (char *)(iVar1 + iVar4 + 0x58);
  strncpy(pcVar8,pcVar2,0xf);
  memset(__dest,0,0x20);
  strncpy(__dest,__src,0x1f);
  goto LAB_356ff9dc;
  while( true ) {
    iVar6 = strcmp("NO_DBUS_NAME",pcVar8);
    if ((iVar6 == 0) && (iVar5 == -1)) {
      iVar5 = iVar4;
    }
    iVar4 = iVar4 + 1;
    pcVar8 = pcVar8 + 0x30;
    if (iVar4 == 8) break;
LAB_356ff914:
    iVar6 = strcmp(pcVar2,pcVar8);
    if (iVar6 == 0) {
      if ((_DAT_6ae1fe00 == (char *)0x0) || (*_DAT_6ae1fe00 < '\x03')) goto LAB_356ff9dc;
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,3);
      if (iVar1 < 1) goto LAB_356ff9dc;
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840," DBus unique name: ");
      dlt_user_log_write_string(auStack_840,pcVar2);
      pcVar2 = " already registered for resource:";
      goto LAB_356ffc20;
    }
  }
  if (iVar5 == -1) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840," DBus unique name list is full for resourceID: ");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_finish(auStack_840);
      }
    }
LAB_356ffb9c:
    iVar1 = FUN_356fa0bc();
    if (iVar1 != 0) {
      return -0x140008;
    }
    goto LAB_356ff9e8;
  }
  iVar4 = iVar5 * 0x30 + iVar7 * 0x1c0;
  pcVar8 = (char *)(iVar1 + iVar4 + 0x48);
  memset(pcVar8,0,0x10);
  strncpy(pcVar8,pcVar2,0xf);
  pcVar8 = (char *)(iVar1 + iVar4 + 0x58);
  memset(pcVar8,0,0x20);
  strncpy(pcVar8,__src,0x1f);
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x03' < *_DAT_6ae1fe00)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840," Added DBus unique name: ");
      dlt_user_log_write_string(auStack_840,pcVar2);
      dlt_user_log_write_string(auStack_840," corresponding to application:");
      dlt_user_log_write_string(auStack_840,__src);
      pcVar2 = " to notification list for resource:";
LAB_356ffc20:
      dlt_user_log_write_string(auStack_840,pcVar2);
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_356ff9dc:
  iVar1 = FUN_356fa0bc();
  if (iVar1 != 0) {
    DAT_3570eb78 = DAT_3570eb78 + 1;
    return 0;
  }
LAB_356ff9e8:
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
    iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840," Failed to unlock the sync file!");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return -0x14ffff;
}



//==== persIpcUnRegisterSpecificNotifyOnChange_DBus_high @ 356ffe80 size=2012

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 persIpcUnRegisterSpecificNotifyOnChange_DBus_high(char *param_1)

{
  bool bVar1;
  char *pcVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  undefined4 uVar8;
  int iVar9;
  char *__dest;
  char *pcVar10;
  undefined1 auStack_840 [2076];
  
  if (DAT_3570fed4 == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840," Not registered for change notifications!");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return 0xffebfffd;
  }
  if (param_1 == (char *)0x0) {
    uVar8 = 0;
    goto LAB_356fff58;
  }
  pcVar2 = (char *)g_dbus_connection_get_unique_name(DAT_3570fdf4);
  iVar3 = DAT_3570febc;
  if (pcVar2 == (char *)0x0) {
    if ((_DAT_6ae1fe00 == (char *)0x0) || (*_DAT_6ae1fe00 < '\x02')) {
      uVar8 = 0xffeb0001;
    }
    else {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840," Message bus connection not valid!");
        dlt_user_log_write_finish(auStack_840);
      }
      uVar8 = 0xffeb0001;
    }
  }
  else if (DAT_3570eb7c == '\x01') {
    if (DAT_3570febc != 0) {
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x04' < *_DAT_6ae1fe00)) {
        iVar7 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,5);
        if (0 < iVar7) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_840," Try to remove DBus unique name: ");
          dlt_user_log_write_string(auStack_840,pcVar2);
          dlt_user_log_write_string(auStack_840," from notification list for resource:");
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar4 = FUN_356fc74c();
      iVar7 = DAT_3570fe7c;
      if (iVar4 == 1) {
        iVar4 = 0;
        pcVar10 = (char *)(DAT_3570fe7c + 8);
LAB_35700230:
        iVar5 = strcmp(param_1,pcVar10);
        pcVar10 = pcVar10 + 0x1c0;
        if (iVar5 != 0) goto LAB_35700224;
        bVar1 = true;
        iVar5 = 0;
        do {
          iVar9 = iVar4 * 0x1c0 + iVar5 * 0x30;
          pcVar10 = (char *)(iVar7 + iVar9 + 0x48);
          iVar6 = strcmp(pcVar2,pcVar10);
          if (iVar6 == 0) {
            memset(pcVar10,0,0x10);
            strncpy(pcVar10,"NO_DBUS_NAME",0xf);
            __dest = (char *)(iVar7 + iVar9 + 0x58);
            memset(__dest,0,0x20);
            strncpy(__dest,"NO_APP_NAME",0x1f);
            if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x04' < *_DAT_6ae1fe00)) {
              iVar7 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,5);
              if (0 < iVar7) {
                dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
                dlt_user_log_write_string(auStack_840," Removed DBus unique name: ");
                dlt_user_log_write_string(auStack_840,pcVar2);
                dlt_user_log_write_string(auStack_840," corresponding to application: ");
                dlt_user_log_write_string(auStack_840,iVar3);
                dlt_user_log_write_string(auStack_840," from notification list for resource: ");
                dlt_user_log_write_string(auStack_840,param_1);
                dlt_user_log_write_finish(auStack_840);
              }
              pcVar10 = (char *)(DAT_3570fe7c + iVar4 * 0x1c0 + iVar5 * 0x30 + 0x48);
              iVar7 = DAT_3570fe7c;
            }
          }
          iVar5 = iVar5 + 1;
          iVar6 = strcmp("NO_DBUS_NAME",pcVar10);
          if (iVar6 != 0) {
            bVar1 = false;
          }
        } while (iVar5 != 8);
        if (bVar1) {
          pcVar2 = (char *)(iVar7 + iVar4 * 0x1c0 + 8);
          memset(pcVar2,0,0x40);
          strncpy(pcVar2,"NO_RESOURCE_ID",0x3f);
          if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x04' < *_DAT_6ae1fe00)) {
            iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,5);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string(auStack_840," Removed resourceId: ");
              dlt_user_log_write_string(auStack_840,param_1);
              dlt_user_log_write_string
                        (auStack_840,
                         " from notification list because there is no DBus unique name registered");
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        iVar3 = FUN_356fa0bc();
        if (iVar3 == 0) goto LAB_357004a0;
        uVar8 = 0;
        DAT_3570eb78 = DAT_3570eb78 + -1;
        goto LAB_356fff50;
      }
      if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
        iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
          dlt_user_log_write_string(auStack_840," Failed to lock the sync file!");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_35700040;
    }
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840," Application name is NULL !");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    uVar8 = 0xffebffff;
  }
  else {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840," Notification SharedMemory-area not initialized!");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    uVar8 = 0xffeb0001;
  }
LAB_356fff50:
  if (DAT_3570eb78 != 0) {
    return uVar8;
  }
LAB_356fff58:
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x04' < *_DAT_6ae1fe00)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,5);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string
                (auStack_840,
                 " Unsubscribe from DBus signal PersistenceResChange change notification");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  g_dbus_connection_signal_unsubscribe(DAT_3570fdf4,DAT_3570fea0);
  DAT_3570fed4 = 0;
  return uVar8;
LAB_35700224:
  iVar4 = iVar4 + 1;
  if (iVar4 == 0x80) goto LAB_3570051c;
  goto LAB_35700230;
LAB_3570051c:
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x02' < *_DAT_6ae1fe00)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,3);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840," Not found in the notification list resourceID: ");
      dlt_user_log_write_string(auStack_840,param_1);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar3 = FUN_356fa0bc();
  if (iVar3 == 0) {
LAB_357004a0:
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840," Failed to unlock the sync file!");
        dlt_user_log_write_finish(auStack_840);
      }
    }
LAB_35700040:
    uVar8 = 0xffeb0001;
  }
  else {
    uVar8 = 0xffebfffd;
  }
  goto LAB_356fff50;
}



//==== persIpcSendChangeNotification_DBus_high @ 35700708 size=1356

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4
persIpcSendChangeNotification_DBus_high
          (undefined4 param_1,char *param_2,undefined4 param_3,undefined4 param_4,undefined4 param_5
          )

{
  int iVar1;
  int *piVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  int iVar8;
  char *__s2;
  uint uVar9;
  int local_844;
  undefined1 auStack_840 [2076];
  
  iVar1 = shm_open("/persIpcDBusNotificationListSHM",0,0);
  piVar2 = __errno_location();
  if (iVar1 < 0) {
    if (*piVar2 == 2) {
      oip_persistence_pcl_emit_persistence_res_change
                (DAT_3570fe6c,param_1,param_2,param_3,param_4,param_5);
      return 0;
    }
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar1 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_840," Not able to get DBUS_NOTIFICATION_LIST_SHM status !");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return 0xffeb0001;
  }
  if (DAT_3570febc == 0) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840," Application name is NULL !");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    uVar7 = 0xffebffff;
    goto LAB_357007ec;
  }
  uVar9 = (uint)DAT_3570eb7c;
  if (uVar9 == 0) {
    uVar9 = FUN_356fc780();
    DAT_3570eb7c = (byte)uVar9;
  }
  if (uVar9 == 1) {
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x04' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,5);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string
                  (auStack_840," Get DBus unique names interested in change notifications for: ");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar4 = FUN_356fc74c();
    iVar3 = DAT_3570fe7c;
    if (iVar4 == 1) {
      iVar4 = 0;
      __s2 = (char *)(DAT_3570fe7c + 8);
LAB_357009e0:
      iVar5 = strcmp(param_2,__s2);
      __s2 = __s2 + 0x1c0;
      if (iVar5 != 0) goto LAB_357009d4;
      uVar7 = 0;
      iVar5 = 0;
      while( true ) {
        iVar8 = iVar4 * 0x1c0 + iVar5 * 0x30 + 0x48;
        iVar3 = strcmp("NO_DBUS_NAME",(char *)(iVar3 + iVar8));
        if (iVar3 != 0) {
          local_844 = 0;
          uVar6 = g_variant_new("(usuuu)",param_1,param_2,param_3,param_4,param_5);
          iVar3 = g_dbus_connection_emit_signal
                            (DAT_3570fdf4,DAT_3570fe7c + iVar8,"/org/genivi/persistence/pcl",
                             "org.genivi.persistence.pcl","PersistenceResChange",uVar6,&local_844);
          if (iVar3 == 0) {
            uVar7 = 0xffeb0001;
            if (((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) &&
               (iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2), 0 < iVar3))
            {
              dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
              dlt_user_log_write_string
                        (auStack_840," Failed to emit DBus signal PersistenceResChange. Error: ");
              dlt_user_log_write_string(auStack_840,*(undefined4 *)(local_844 + 8));
              dlt_user_log_write_finish(auStack_840);
            }
            g_error_free(local_844);
          }
        }
        if (iVar5 + 1 == 8) break;
        iVar5 = iVar5 + 1;
        iVar3 = DAT_3570fe7c;
      }
      goto LAB_35700bdc;
    }
    if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
      iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
        dlt_user_log_write_string(auStack_840," Failed to lock the sync file!");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840," Notification SharedMemory-area not initialized !");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  goto LAB_357007e4;
LAB_357009d4:
  iVar4 = iVar4 + 1;
  if (iVar4 == 0x80) goto LAB_35700c4c;
  goto LAB_357009e0;
LAB_35700c4c:
  uVar7 = 0;
LAB_35700bdc:
  iVar3 = FUN_356fa0bc();
  if (iVar3 != 0) goto LAB_357007ec;
  if ((_DAT_6ae1fe00 != (char *)0x0) && ('\x01' < *_DAT_6ae1fe00)) {
    iVar3 = dlt_user_log_write_start((undefined *)0x6ae1fdf8,auStack_840,2);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"COMMON_IPC >>");
      dlt_user_log_write_string(auStack_840," Failed to unlock the sync file!");
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_357007e4:
  uVar7 = 0xffeb0001;
LAB_357007ec:
  close(iVar1);
  return uVar7;
}



//==== _fini @ 35700cc4 size=8

void _fini(void)

{
  return;
}



