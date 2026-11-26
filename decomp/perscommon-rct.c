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



