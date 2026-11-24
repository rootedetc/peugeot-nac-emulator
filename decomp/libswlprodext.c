// decompiled from: libswlprodext.so arch=ARM/little/32/v8
//==== _init @ 00014ee4 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_00015e2c();
  return iVar1;
}



//==== entry @ 00015bc4 size=484

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int processEntry entry(char *param_1)

{
  int iVar1;
  char acStack_b3c [772];
  undefined1 auStack_838 [2104];
  
  memset(acStack_b3c,0,0x301);
  if ((_open != (char *)0x0) && ('\x04' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_838,"SwlProdProcessEncryptionKey");
      dlt_user_log_write_string(auStack_838,": ");
      dlt_user_log_write_string(auStack_838,"...called");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  iVar1 = dlsVerifyDecrypt(param_1,acStack_b3c,0x301,0);
  if (iVar1 == 0) {
    if ((_open != (char *)0x0) && ('\x04' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,5);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_838,"SwlProdProcessEncryptionKey");
        dlt_user_log_write_string(auStack_838,": ");
        dlt_user_log_write_string
                  (auStack_838,
                   " License key is not encrypted & signed -> Check if it is signd & encrypted !");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    iVar1 = dlsDecryptVerify(param_1,acStack_b3c,0x301,0);
  }
  SwlProdPrintOnUART("license validation=%d",iVar1);
  if (iVar1 == 1) {
    iVar1 = strcmp(param_1,acStack_b3c);
    if (iVar1 == 0) {
      iVar1 = 0;
    }
    else {
      iVar1 = SwlProdEncKeyStore();
      sfi_RemoveFile(acStack_b3c);
    }
  }
  return iVar1;
}



//==== FUN_00015dd8 @ 00015dd8 size=84

void FUN_00015dd8(int param_1,int param_2)

{
  __int32_t **pp_Var1;
  int iVar2;
  uint uVar3;
  
  iVar2 = 0;
  do {
    uVar3 = (uint)*(byte *)(param_2 + iVar2);
    if (uVar3 == 0) break;
    if (uVar3 - 0x61 < 0x1a) {
      pp_Var1 = __ctype_toupper_loc();
      *(char *)(param_1 + iVar2) = (char)(*pp_Var1)[uVar3];
    }
    else {
      *(byte *)(param_1 + iVar2) = *(byte *)(param_2 + iVar2);
    }
    iVar2 = iVar2 + 1;
  } while (iVar2 != 0x15);
  *(undefined1 *)(param_1 + iVar2) = 0;
  return;
}



//==== FUN_00015e2c @ 00015e2c size=40

/* WARNING: Removing unreachable block (ram,0x00015e40) */

void FUN_00015e2c(void)

{
  __gmon_start__();
  return;
}



//==== FUN_00015e50 @ 00015e50 size=68

/* WARNING: Removing unreachable block (ram,0x00015e7c) */
/* WARNING: Removing unreachable block (ram,0x00015e88) */
/* WARNING: Removing unreachable block (ram,0x00015e8c) */

void FUN_00015e50(void)

{
  return;
}



//==== _FINI_0 @ 00015f00 size=84

void _FINI_0(void)

{
  if (_edata == '\0') {
    __cxa_finalize(DAT_0003a758);
    FUN_00015e50();
    _edata = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 00015f68 size=136

/* WARNING: Removing unreachable block (ram,0x00015ed4) */
/* WARNING: Removing unreachable block (ram,0x00015ee0) */
/* WARNING: Removing unreachable block (ram,0x00015ee4) */

void _INIT_0(void)

{
  if (DAT_0003a008 != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



//==== FUN_00015fe4 @ 00015fe4 size=220

void FUN_00015fe4(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-delete-device-certificate",*param_1,2,8,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,1,uVar1);
  g_signal_new("handle-get-device-certificate-availability",*param_1,2,0xc,
               g_signal_accumulator_true_handled,0,g_cclosure_marshal_generic,0x14,1,uVar1);
  g_signal_new("device-cert-download-status",*param_1,2,0x10,0,0,g_cclosure_marshal_generic,4,1,0x18
              );
  return;
}



//==== FUN_000160d8 @ 000160d8 size=128

void FUN_000160d8(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_0003a77c = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_000169c4;
  *(undefined **)(iVar1 + 0x10) = &DAT_00015fb0;
  *(undefined **)(iVar1 + 0xc) = &DAT_00015fb4;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined **)(iVar1 + 0x48) = &DAT_000162e8;
  *(code **)(iVar1 + 0x44) = FUN_00016870;
  return;
}



//==== FUN_0001618c @ 0001618c size=128

void FUN_0001618c(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_0003a780 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_000174c0;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_00016238;
  *(code **)(iVar1 + 0x4c) = FUN_00017478;
  *(undefined **)(iVar1 + 0x50) = &DAT_00015fcc;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_00015fbc;
  return;
}



//==== device_certificate_control_interface_info @ 00016224 size=16

undefined * device_certificate_control_interface_info(void)

{
  return &DAT_0003a038;
}



//==== device_certificate_control_override_properties @ 0001623c size=8

int device_certificate_control_override_properties(undefined4 param_1,int param_2)

{
  return param_2 + -1;
}



//==== device_certificate_control_get_type @ 00016244 size=148

int device_certificate_control_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if (DAT_0003a784 == 0) {
    iVar1 = g_once_init_enter(&DAT_0003a784);
    if (iVar1 != 0) {
      uVar2 = g_intern_static_string("DeviceCertificateControl");
      uVar2 = g_type_register_static_simple(8,uVar2,0x14,FUN_00015fe4,0,0,0);
      g_type_interface_add_prerequisite(uVar2,0x50);
      g_once_init_leave(&DAT_0003a784,uVar2);
    }
  }
  return DAT_0003a784;
}



//==== device_certificate_control_emit_device_cert_download_status @ 0001641c size=28

void device_certificate_control_emit_device_cert_download_status
               (undefined4 param_1,undefined4 param_2)

{
  g_signal_emit_by_name(param_1,"device-cert-download-status",param_2);
  return;
}



//==== device_certificate_control_call_delete_device_certificate @ 00016430 size=108

void device_certificate_control_call_delete_device_certificate
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0002d0c8);
  g_dbus_proxy_call(uVar1,"deleteDeviceCertificate",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== device_certificate_control_call_delete_device_certificate_finish @ 000164a4 size=84

bool device_certificate_control_call_delete_device_certificate_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_2,param_3);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_0002d0c8);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== device_certificate_control_call_delete_device_certificate_sync @ 000164fc size=136

bool device_certificate_control_call_delete_device_certificate_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0002d0c8);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"deleteDeviceCertificate",uVar2,0,0xffffffff,param_2,param_3)
  ;
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_0002d0c8);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== device_certificate_control_call_get_device_certificate_availability @ 0001658c size=108

void device_certificate_control_call_get_device_certificate_availability
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0002d0c8);
  g_dbus_proxy_call(uVar1,"getDeviceCertificateAvailability",uVar2,0,0xffffffff,param_2,param_3,
                    param_4);
  return;
}



//==== device_certificate_control_call_get_device_certificate_availability_finish @ 00016600 size=92

bool device_certificate_control_call_get_device_certificate_availability_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_0002d108,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== device_certificate_control_call_get_device_certificate_availability_sync @ 00016660 size=144

bool device_certificate_control_call_get_device_certificate_availability_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0002d0c8);
  iVar3 = g_dbus_proxy_call_sync
                    (uVar1,"getDeviceCertificateAvailability",uVar2,0,0xffffffff,param_3,param_4);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_0002d108,param_2);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== device_certificate_control_complete_delete_device_certificate @ 000166fc size=36

void device_certificate_control_complete_delete_device_certificate
               (undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_0002d0c8);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== device_certificate_control_complete_get_device_certificate_availability @ 00016724 size=40

void device_certificate_control_complete_get_device_certificate_availability
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_0002d108,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== device_certificate_control_proxy_get_type @ 00016750 size=196

int device_certificate_control_proxy_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_0003a788;
  if (DAT_0003a788 == 0) {
    iVar1 = g_once_init_enter(&DAT_0003a788);
    if (iVar1 != 0) {
      uVar2 = g_dbus_proxy_get_type();
      uVar3 = g_intern_static_string("DeviceCertificateControlProxy");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_000160d8,0x14,FUN_0001682c,0);
      local_1c = &DAT_00015fb8;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = device_certificate_control_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_0003a788,uVar2);
    }
  }
  return DAT_0003a788;
}



//==== FUN_0001682c @ 0001682c size=80

void FUN_0001682c(int param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = device_certificate_control_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = device_certificate_control_interface_info();
  g_dbus_proxy_set_interface_info(uVar1,uVar2);
  return;
}



//==== FUN_00016870 @ 00016870 size=324

void FUN_00016870(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_28;
  undefined4 local_24;
  
  uVar1 = device_certificate_control_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_24);
  while (iVar3 = g_variant_iter_next(local_24,"{&sv}",&local_28,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003a038,local_28);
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
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003a038);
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



//==== FUN_000169c4 @ 000169c4 size=68

void FUN_000169c4(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = device_certificate_control_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_0003a77c,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== device_certificate_control_proxy_new @ 00016a0c size=156

void device_certificate_control_proxy_new
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = device_certificate_control_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name",
             "com.contiautomotive.security.deviceCertificateControl",0);
  return;
}



//==== device_certificate_control_proxy_new_finish @ 00016ac0 size=96

undefined4 device_certificate_control_proxy_new_finish(undefined4 param_1,undefined4 param_2)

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
  uVar1 = device_certificate_control_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== device_certificate_control_proxy_new_sync @ 00016b20 size=176

void device_certificate_control_proxy_new_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = device_certificate_control_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "com.contiautomotive.security.deviceCertificateControl",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = device_certificate_control_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== device_certificate_control_proxy_new_for_bus @ 00016be8 size=156

void device_certificate_control_proxy_new_for_bus
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = device_certificate_control_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name",
             "com.contiautomotive.security.deviceCertificateControl",0);
  return;
}



//==== device_certificate_control_proxy_new_for_bus_finish @ 00016c9c size=96

undefined4
device_certificate_control_proxy_new_for_bus_finish(undefined4 param_1,undefined4 param_2)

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
  uVar1 = device_certificate_control_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== device_certificate_control_proxy_new_for_bus_sync @ 00016cfc size=176

void device_certificate_control_proxy_new_for_bus_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = device_certificate_control_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "com.contiautomotive.security.deviceCertificateControl",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = device_certificate_control_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== device_certificate_control_skeleton_get_type @ 00016dc4 size=196

int device_certificate_control_skeleton_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined1 *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_0003a78c;
  if (DAT_0003a78c == 0) {
    iVar1 = g_once_init_enter(&DAT_0003a78c);
    if (iVar1 != 0) {
      uVar2 = g_dbus_interface_skeleton_get_type();
      uVar3 = g_intern_static_string("DeviceCertificateControlSkeleton");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0x98,FUN_0001618c,0x14,FUN_00016f48,0);
      local_1c = &LAB_00015fd0;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = device_certificate_control_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_0003a78c,uVar2);
    }
  }
  return DAT_0003a78c;
}



//==== FUN_00016ea0 @ 00016ea0 size=156

void FUN_00016ea0(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = device_certificate_control_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_dbus_interface_skeleton_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_dbus_interface_skeleton_get_connection();
  if (iVar3 != 0) {
    g_type_check_instance_cast(uVar1,uVar2);
    uVar1 = g_dbus_interface_skeleton_get_object_path();
    uVar2 = g_variant_new(&DAT_0002d1e8,param_2);
    g_dbus_connection_emit_signal
              (iVar3,0,uVar1,"com.contiautomotive.security.deviceCertificateControl",
               "deviceCertDownloadStatus",uVar2,0);
  }
  return;
}



//==== FUN_00016f48 @ 00016f48 size=100

void FUN_00016f48(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = device_certificate_control_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*g_thread_functions_for_glib_use)();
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



//==== FUN_00016fb4 @ 00016fb4 size=276

char * FUN_00016fb4(void)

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
  
  uVar1 = device_certificate_control_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003a038,in_stack_00000000);
  if (iVar3 == 0) {
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"../src/generated/DeviceCertificateCtrl.c",0x443,
               "_device_certificate_control_skeleton_handle_set_property","info != NULL");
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



//==== FUN_000170dc @ 000170dc size=276

char * FUN_000170dc(void)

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
  
  uVar1 = device_certificate_control_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003a038,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x16060;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"../src/generated/DeviceCertificateCtrl.c",0x421,
               "_device_certificate_control_skeleton_handle_get_property","info != NULL");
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



//==== FUN_00017478 @ 00017478 size=68

void FUN_00017478(undefined4 param_1)

{
  undefined4 uVar1;
  undefined1 auStack_48 [64];
  
  uVar1 = device_certificate_control_skeleton_get_type();
  g_type_check_instance_cast(param_1,uVar1);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_48,uVar1);
  g_variant_builder_end(auStack_48);
  return;
}



//==== FUN_000174c0 @ 000174c0 size=192

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_000174c0(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = device_certificate_control_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),&LAB_00016170,0);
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
    (*_g_list_foreach)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_0003a780,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== device_certificate_control_skeleton_new @ 00017594 size=40

void device_certificate_control_skeleton_new(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = device_certificate_control_skeleton_get_type();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = device_certificate_control_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== FUN_000175e0 @ 000175e0 size=108

void FUN_000175e0(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-get-sock-address",*param_1,2,8,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,1,uVar1);
  return;
}



//==== FUN_0001765c @ 0001765c size=128

void FUN_0001765c(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_0003a790 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_00017db0;
  *(undefined **)(iVar1 + 0x10) = &DAT_000175bc;
  *(undefined **)(iVar1 + 0xc) = &DAT_000175c0;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined **)(iVar1 + 0x48) = &DAT_0001786c;
  *(code **)(iVar1 + 0x44) = FUN_00017c5c;
  return;
}



//==== FUN_00017710 @ 00017710 size=128

void FUN_00017710(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_0003a794 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_00018804;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_000177bc;
  *(code **)(iVar1 + 0x4c) = FUN_000187bc;
  *(undefined **)(iVar1 + 0x50) = &DAT_000175d8;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_000175c8;
  return;
}



//==== sensor_isensor_connection_interface_info @ 000177a8 size=16

undefined * sensor_isensor_connection_interface_info(void)

{
  return &DAT_0003a118;
}



//==== sensor_isensor_connection_override_properties @ 000177c0 size=8

int sensor_isensor_connection_override_properties(undefined4 param_1,int param_2)

{
  return param_2 + -1;
}



//==== sensor_isensor_connection_get_type @ 000177c8 size=148

int sensor_isensor_connection_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if (DAT_0003a798 == 0) {
    iVar1 = g_once_init_enter(&DAT_0003a798);
    if (iVar1 != 0) {
      uVar2 = g_intern_static_string("sensorISensorConnection");
      uVar2 = g_type_register_static_simple(8,uVar2,0xc,FUN_000175e0,0,0,0);
      g_type_interface_add_prerequisite(uVar2,0x50);
      g_once_init_leave(&DAT_0003a798,uVar2);
    }
  }
  return DAT_0003a798;
}



//==== sensor_isensor_connection_call_get_sock_address @ 000179a0 size=108

void sensor_isensor_connection_call_get_sock_address
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0002d0c8);
  g_dbus_proxy_call(uVar1,"getSockAddress",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== sensor_isensor_connection_call_get_sock_address_finish @ 00017a14 size=92

bool sensor_isensor_connection_call_get_sock_address_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_3,param_4);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_0002d3c0,param_2);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== sensor_isensor_connection_call_get_sock_address_sync @ 00017a74 size=144

bool sensor_isensor_connection_call_get_sock_address_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0002d0c8);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"getSockAddress",uVar2,0,0xffffffff,param_3,param_4);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_0002d3c0,param_2);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== sensor_isensor_connection_complete_get_sock_address @ 00017b10 size=52

void sensor_isensor_connection_complete_get_sock_address
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_0002d3c0,param_3);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== sensor_isensor_connection_proxy_get_type @ 00017b3c size=196

int sensor_isensor_connection_proxy_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_0003a79c;
  if (DAT_0003a79c == 0) {
    iVar1 = g_once_init_enter(&DAT_0003a79c);
    if (iVar1 != 0) {
      uVar2 = g_dbus_proxy_get_type();
      uVar3 = g_intern_static_string("sensorISensorConnectionProxy");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_0001765c,0x14,FUN_00017c18,0);
      local_1c = &DAT_000175c4;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = sensor_isensor_connection_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_0003a79c,uVar2);
    }
  }
  return DAT_0003a79c;
}



//==== FUN_00017c18 @ 00017c18 size=68

void FUN_00017c18(int param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = sensor_isensor_connection_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = sensor_isensor_connection_interface_info();
  g_dbus_proxy_set_interface_info(uVar1,uVar2);
  return;
}



//==== FUN_00017c5c @ 00017c5c size=324

void FUN_00017c5c(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_28;
  undefined4 local_24;
  
  uVar1 = sensor_isensor_connection_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_24);
  while (iVar3 = g_variant_iter_next(local_24,"{&sv}",&local_28,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003a118,local_28);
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
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003a118);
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



//==== FUN_00017db0 @ 00017db0 size=68

void FUN_00017db0(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = sensor_isensor_connection_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_0003a790,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== sensor_isensor_connection_proxy_new @ 00017df8 size=156

void sensor_isensor_connection_proxy_new
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = sensor_isensor_connection_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name",
             "com.contiautomotive.sensor.ISensorConnection",0);
  return;
}



//==== sensor_isensor_connection_proxy_new_finish @ 00017eac size=96

undefined4 sensor_isensor_connection_proxy_new_finish(undefined4 param_1,undefined4 param_2)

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
  uVar1 = sensor_isensor_connection_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== sensor_isensor_connection_proxy_new_sync @ 00017f0c size=176

void sensor_isensor_connection_proxy_new_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = sensor_isensor_connection_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "com.contiautomotive.sensor.ISensorConnection",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = sensor_isensor_connection_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== sensor_isensor_connection_proxy_new_for_bus @ 00017fd4 size=156

void sensor_isensor_connection_proxy_new_for_bus
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = sensor_isensor_connection_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name",
             "com.contiautomotive.sensor.ISensorConnection",0);
  return;
}



//==== sensor_isensor_connection_proxy_new_for_bus_finish @ 00018088 size=96

undefined4 sensor_isensor_connection_proxy_new_for_bus_finish(undefined4 param_1,undefined4 param_2)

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
  uVar1 = sensor_isensor_connection_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== sensor_isensor_connection_proxy_new_for_bus_sync @ 000180e8 size=176

void sensor_isensor_connection_proxy_new_for_bus_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = sensor_isensor_connection_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "com.contiautomotive.sensor.ISensorConnection",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = sensor_isensor_connection_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== sensor_isensor_connection_skeleton_get_type @ 000181b0 size=196

int sensor_isensor_connection_skeleton_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_0003a7a0;
  if (DAT_0003a7a0 == 0) {
    iVar1 = g_once_init_enter(&DAT_0003a7a0);
    if (iVar1 != 0) {
      uVar2 = g_dbus_interface_skeleton_get_type();
      uVar3 = g_intern_static_string("sensorISensorConnectionSkeleton");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0x98,FUN_00017710,0x14,FUN_0001828c,0);
      local_1c = &DAT_000175dc;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = sensor_isensor_connection_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_0003a7a0,uVar2);
    }
  }
  return DAT_0003a7a0;
}



//==== FUN_0001828c @ 0001828c size=100

void FUN_0001828c(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = sensor_isensor_connection_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*g_thread_functions_for_glib_use)();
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



//==== FUN_000182f8 @ 000182f8 size=276

char * FUN_000182f8(void)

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
  
  uVar1 = sensor_isensor_connection_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003a118,in_stack_00000000);
  if (iVar3 == 0) {
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"../src/generated/SensorDbusAutoGenerated.c",0x36a,
               "_sensor_isensor_connection_skeleton_handle_set_property","info != NULL");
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



//==== FUN_00018420 @ 00018420 size=276

char * FUN_00018420(void)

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
  
  uVar1 = sensor_isensor_connection_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003a118,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x14f2c;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"../src/generated/SensorDbusAutoGenerated.c",0x348,
               "_sensor_isensor_connection_skeleton_handle_get_property","info != NULL");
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



//==== FUN_000187bc @ 000187bc size=68

void FUN_000187bc(undefined4 param_1)

{
  undefined4 uVar1;
  undefined1 auStack_48 [64];
  
  uVar1 = sensor_isensor_connection_skeleton_get_type();
  g_type_check_instance_cast(param_1,uVar1);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_48,uVar1);
  g_variant_builder_end(auStack_48);
  return;
}



//==== FUN_00018804 @ 00018804 size=192

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00018804(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = sensor_isensor_connection_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),&LAB_000176f4,0);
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
    (*_g_list_foreach)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_0003a794,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== sensor_isensor_connection_skeleton_new @ 000188d8 size=40

void sensor_isensor_connection_skeleton_new(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = sensor_isensor_connection_skeleton_get_type();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = sensor_isensor_connection_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== FUN_00018c34 @ 00018c34 size=356

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00018c34(void)

{
  int iVar1;
  undefined1 auStack_828 [2076];
  
  if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
     (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"[swl][DCC Client]");
    dlt_user_log_write_string(auStack_828,"swl_dcExitMainLoop");
    dlt_user_log_write_string(auStack_828,&DAT_0002d5a4);
    dlt_user_log_write_string(auStack_828,"..called");
    dlt_user_log_write_finish(auStack_828);
  }
  if ((DAT_0003a800 == 0) || (DAT_0003a804 == 0)) {
    if (((_open != (char *)0x0) && ('\x01' < *_open)) &&
       (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"[swl][DCC Client]");
      dlt_user_log_write_string(auStack_828,"swl_dcExitMainLoop");
      dlt_user_log_write_string(auStack_828,&DAT_0002d5a4);
      dlt_user_log_write_string
                (auStack_828," swl_dcOnDownloadStatus callback signal cannot disconnect! ");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    g_signal_handler_disconnect();
  }
  if (DAT_0003a808 != 0) {
    g_main_loop_quit();
  }
  return;
}



//==== FUN_00019248 @ 00019248 size=556

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00019248(undefined4 param_1,int param_2)

{
  int iVar1;
  int local_82c;
  undefined1 auStack_828 [2076];
  
  if (param_2 == 0) {
    return;
  }
  if (DAT_0003a800 == 0) {
    return;
  }
  local_82c = 0;
  iVar1 = device_certificate_control_call_delete_device_certificate_finish
                    (DAT_0003a800,param_2,&local_82c);
  if (iVar1 == 1) {
    if (local_82c == 0) {
      if (_open == (char *)0x0) {
        return;
      }
      if (*_open < '\x04') {
        return;
      }
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"[swl][DCC Client]");
        dlt_user_log_write_string(auStack_828,"swl_dcDelCertCompleteCb");
        dlt_user_log_write_string(auStack_828,&DAT_0002d5a4);
        dlt_user_log_write_string(auStack_828,"Received delete connection cb");
        dlt_user_log_write_finish(auStack_828);
      }
      goto LAB_00019334;
    }
  }
  else if (local_82c == 0) {
    if (_open == (char *)0x0) {
      return;
    }
    if (*_open < '\x02') {
      return;
    }
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"[swl][DCC Client]");
      dlt_user_log_write_string(auStack_828,"swl_dcDelCertCompleteCb");
      dlt_user_log_write_string(auStack_828,&DAT_0002d5a4);
      dlt_user_log_write_string(auStack_828,"Failed to allocate pError ! ");
      dlt_user_log_write_finish(auStack_828);
    }
    goto LAB_00019334;
  }
  if ((_open == (char *)0x0) || (*_open < '\x02')) {
    g_error_free(local_82c);
    return;
  }
  iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,2);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_828,"[swl][DCC Client]");
    dlt_user_log_write_string(auStack_828,"swl_dcDelCertCompleteCb");
    dlt_user_log_write_string(auStack_828,&DAT_0002d5a4);
    dlt_user_log_write_string(auStack_828,"Failed to connect to D-BUS! ");
    dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_82c + 8));
    dlt_user_log_write_finish(auStack_828);
  }
LAB_00019334:
  if (local_82c != 0) {
    g_error_free();
  }
  return;
}



//==== FUN_00019aec @ 00019aec size=728

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00019aec(undefined4 param_1,int param_2)

{
  int iVar1;
  int iVar2;
  int local_82c;
  undefined1 auStack_828 [2072];
  
  if (param_2 == 0) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"[swl][DCC Client]");
        dlt_user_log_write_string(auStack_828,"swl_dcBusAcquired");
        dlt_user_log_write_string(auStack_828,&DAT_0002d5a4);
        dlt_user_log_write_string(auStack_828,": error connecting to system bus. pRes is NULL.");
        dlt_user_log_write_finish(auStack_828);
        return;
      }
    }
  }
  else {
    local_82c = 0;
    iVar1 = g_bus_get_finish(param_2,&local_82c);
    if (iVar1 == 0) {
      if (local_82c == 0) {
        if ((_open != (char *)0x0) && ('\x01' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_828,"[swl][DCC Client]");
            dlt_user_log_write_string(auStack_828,"swl_dcBusAcquired");
            dlt_user_log_write_string(auStack_828,&DAT_0002d5a4);
            dlt_user_log_write_string(auStack_828,"Failed to connect to D-BUS! ");
            dlt_user_log_write_finish(auStack_828);
          }
        }
      }
      else {
        if ((_open != (char *)0x0) && ('\x01' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_828,"[swl][DCC Client]");
            dlt_user_log_write_string(auStack_828,"swl_dcBusAcquired");
            dlt_user_log_write_string(auStack_828,&DAT_0002d5a4);
            dlt_user_log_write_string(auStack_828,"Failed to connect to D-BUS! ");
            dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_82c + 8));
            dlt_user_log_write_finish(auStack_828);
          }
          if (local_82c == 0) goto LAB_00019d34;
        }
        g_error_free();
        local_82c = 0;
      }
LAB_00019d34:
      FUN_00018c34();
      return;
    }
    DAT_0003a86c = iVar1;
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_828,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"[swl][DCC Client]");
        dlt_user_log_write_string(auStack_828,"swl_dcBusAcquired");
        dlt_user_log_write_string(auStack_828,&DAT_0002d5a4);
        dlt_user_log_write_string(auStack_828,"Connected to D-BUS!");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    device_certificate_control_proxy_new
              (iVar1,0,"com.contiautomotive.security.deviceCertificateControl",
               "/com/contiautomotive/security",0,&LAB_00018dc8,0);
  }
  return;
}



//==== swl_dcRenewOvipCert @ 00019e1c size=2344

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 swl_dcRenewOvipCert(undefined4 *param_1)

{
  char cVar1;
  int iVar2;
  int iVar3;
  char *pcVar4;
  undefined4 uVar5;
  undefined1 auStack_830 [2076];
  
  DAT_0003a75c = 3;
  DAT_0003a804 = 0;
  if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
     (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
    dlt_user_log_write_string(auStack_830,"swl_dcRenewOvipCert");
    dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
    dlt_user_log_write_string(auStack_830,"...called");
    dlt_user_log_write_finish(auStack_830);
  }
  iVar2 = secOsal_SemaphoreInit(&DAT_0003a810);
  if (iVar2 == 0) {
    iVar2 = secOsal_SemaphoreInit(&DAT_0003a7a8);
    if (iVar2 == 0) goto LAB_00019f0c;
    if (((_open != (char *)0x0) && ('\x01' < *_open)) &&
       (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
      dlt_user_log_write_string(auStack_830,"swl_dcRenewOvipCert");
      dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
      dlt_user_log_write_string(auStack_830,"Failed to initialize semaphore g_sSemMakeDBUScall");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    if (_open != (char *)0x0) {
      if (('\x01' < *_open) && (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,2), 0 < iVar2))
      {
        dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
        dlt_user_log_write_string(auStack_830,"swl_dcRenewOvipCert");
        dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
        dlt_user_log_write_string(auStack_830,"Failed to initialize semaphore init");
        dlt_user_log_write_finish(auStack_830);
      }
LAB_00019f0c:
      if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
         (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
        dlt_user_log_write_string(auStack_830,"swl_dcInit");
        dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
        dlt_user_log_write_string(auStack_830,"DCC Client init");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    iVar2 = pthread_create(&DAT_0003a870,(pthread_attr_t *)0x0,(__start_routine *)&LAB_000194b0,
                           (void *)0x0);
    if (iVar2 == 0) {
      if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
         (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
        dlt_user_log_write_string(auStack_830,"swl_dcInit");
        dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
        dlt_user_log_write_string(auStack_830,"Thread created with success! With thread ID =");
        dlt_user_log_write_int(auStack_830,DAT_0003a870);
        dlt_user_log_write_finish(auStack_830);
      }
      iVar2 = secOsal_SemaphoreTimedWait(&DAT_0003a810,10);
      if (iVar2 == 0) {
        if (_open != (char *)0x0) {
          cVar1 = *_open;
          if ('\x04' < cVar1) {
            iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,5);
            if (0 < iVar2) {
              dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
              dlt_user_log_write_string(auStack_830,"swl_dcRenewOvipCert");
              dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
              dlt_user_log_write_string(auStack_830," Success of sync-ing with ThreadID =");
              dlt_user_log_write_int(auStack_830,DAT_0003a870);
              dlt_user_log_write_finish(auStack_830);
            }
            if (_open == (char *)0x0) goto LAB_00019fa4;
            cVar1 = *_open;
          }
          if (('\x03' < cVar1) &&
             (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,4), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
            dlt_user_log_write_string(auStack_830,"swl_dcRequestDldNewCertificate");
            dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
            dlt_user_log_write_string
                      (auStack_830,
                       "Make DBUS call: device_certificate_control_call_delete_device_certificate!")
            ;
            dlt_user_log_write_finish(auStack_830);
          }
        }
LAB_00019fa4:
        device_certificate_control_call_delete_device_certificate(DAT_0003a800,0,FUN_00019248,0);
        iVar2 = secOsal_SemaphoreTimedWait(&DAT_0003a7a8,0x1e);
        if (iVar2 == 0) {
          if (((_open != (char *)0x0) && ('\x04' < *_open)) &&
             (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,5), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
            dlt_user_log_write_string(auStack_830,"swl_dcRenewOvipCert");
            dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
            dlt_user_log_write_string(auStack_830," Success of sync-ing with Download Status CB");
            dlt_user_log_write_finish(auStack_830);
          }
          uVar5 = 1;
        }
        else {
          uVar5 = 0;
          if (_open != (char *)0x0) {
            if (('\x01' < *_open) &&
               (iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_830,2), 0 < iVar3)) {
              dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
              dlt_user_log_write_string(auStack_830,"swl_dcRenewOvipCert");
              dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
              pcVar4 = "g_sSemMakeDBUScall: sem_wait failed on connect request.Err:";
              goto LAB_0001a160;
            }
            goto LAB_0001a178;
          }
        }
      }
      else {
        if (((_open != (char *)0x0) && ('\x01' < *_open)) &&
           (iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_830,2), 0 < iVar3)) {
          dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
          dlt_user_log_write_string(auStack_830,"swl_dcRenewOvipCert");
          dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
          pcVar4 = "g_sSemDccInit: sem_wait failed on connect request.Err:";
LAB_0001a160:
          dlt_user_log_write_string(auStack_830,pcVar4);
          dlt_user_log_write_int(auStack_830,iVar2);
          dlt_user_log_write_finish(auStack_830);
        }
LAB_0001a178:
        uVar5 = 0;
      }
      FUN_00018c34();
      if (((_open != (char *)0x0) && ('\x04' < *_open)) &&
         (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,5), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
        dlt_user_log_write_string(auStack_830,"swl_dcDeinit");
        dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
        dlt_user_log_write_string(auStack_830," Wait to exit thread with ID =");
        dlt_user_log_write_int(auStack_830,DAT_0003a870);
        dlt_user_log_write_finish(auStack_830);
      }
      pthread_join(DAT_0003a870,(void **)0x0);
      if (((_open != (char *)0x0) && ('\x04' < *_open)) &&
         (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,5), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
        dlt_user_log_write_string(auStack_830,"swl_dcDeinit");
        dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
        dlt_user_log_write_string(auStack_830," Destroy also the semaphores ");
        dlt_user_log_write_finish(auStack_830);
      }
      secOsal_SemaphoreDestroy(&DAT_0003a810);
      secOsal_SemaphoreDestroy(&DAT_0003a7a8);
      goto LAB_0001a264;
    }
    if (((_open != (char *)0x0) && ('\x01' < *_open)) &&
       (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
      dlt_user_log_write_string(auStack_830,"swl_dcInit");
      dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
      dlt_user_log_write_string(auStack_830,"Failed to create thread");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  uVar5 = 0;
LAB_0001a264:
  if (((_open != (char *)0x0) && ('\x04' < *_open)) &&
     (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,5), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
    dlt_user_log_write_string(auStack_830,"swl_dcRenewOvipCert");
    dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
    dlt_user_log_write_string(auStack_830,"Return value = ");
    dlt_user_log_write_bool(auStack_830,uVar5);
    dlt_user_log_write_string(auStack_830," and download status =");
    dlt_user_log_write_int(auStack_830,DAT_0003a75c);
    dlt_user_log_write_finish(auStack_830);
  }
  if (param_1 == (undefined4 *)0x0) {
    if (((_open != (char *)0x0) && ('\x01' < *_open)) &&
       (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"[swl][DCC Client]");
      dlt_user_log_write_string(auStack_830,"swl_dcRenewOvipCert");
      dlt_user_log_write_string(auStack_830,&DAT_0002d5a4);
      dlt_user_log_write_string
                (auStack_830,
                 " Variable peFinalDownloadStatus to return the download status from DBUS is not allocated (==NULL)! "
                );
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    *param_1 = DAT_0003a75c;
  }
  return uVar5;
}



//==== FUN_0001a874 @ 0001a874 size=920

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4
FUN_0001a874(int param_1,undefined4 param_2,char *param_3,char *param_4,undefined4 param_5)

{
  int iVar1;
  uint uVar2;
  char *pcVar3;
  char cVar4;
  uint uVar5;
  char *pcVar6;
  int iVar7;
  int iVar8;
  int local_844;
  undefined1 auStack_840 [2076];
  
  iVar8 = 0;
  iVar7 = 0;
  while (iVar1 = SwlSearchSubstring(param_1 + iVar7 + 1,&DAT_0002dc18,&local_844), iVar1 == 1) {
    iVar1 = iVar7 + local_844;
    iVar7 = iVar1 + 1;
    cVar4 = *(char *)(param_1 + iVar1 + 5);
    if (cVar4 == '\0' || cVar4 == '/') {
      iVar8 = param_1 + iVar1 + 2;
    }
  }
  if (iVar8 == 0) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar7 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar7) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_840,"SwlProdGetFilenameFromMediaPath");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"Couldn\'t find \"SWL\" folder in path:");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else {
    uVar2 = snprintf(param_3,0x301,"%s",iVar8);
    if (uVar2 < 0x301) {
      cVar4 = *param_3;
      if (cVar4 == '\0') {
        uVar5 = 0xffffffff;
        uVar2 = 0;
        pcVar3 = param_3;
      }
      else {
        uVar2 = 0;
        pcVar6 = param_3;
        do {
          uVar5 = uVar2;
          pcVar3 = pcVar6 + 1;
          if (cVar4 == '/') {
            *pcVar6 = '\\';
          }
          uVar2 = uVar5 + 1;
          cVar4 = *pcVar3;
          pcVar6 = pcVar3;
        } while (cVar4 != '\0');
      }
      if (param_3[uVar5] != '\\') {
        uVar2 = uVar2 + 1;
        *pcVar3 = '\\';
      }
      if (uVar2 < 0x301) {
        uVar5 = snprintf(param_3 + uVar2,0x301 - uVar2,param_4,param_2,param_5);
        if (uVar5 < 0x301 - uVar2) {
          return 1;
        }
        if ((_open != (char *)0x0) && ('\x01' < *_open)) {
          iVar7 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar7) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
            dlt_user_log_write_string(auStack_840,"SwlProdGetFilenameFromMediaPath");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840,"snprintf() passed buffer is too small: ");
            dlt_user_log_write_int(auStack_840,uVar5);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      else if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar7 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar7) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_840,"SwlProdGetFilenameFromMediaPath");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"buffer is too small: ");
          dlt_user_log_write_int(auStack_840,0x301);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar7 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar7) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_840,"SwlProdGetFilenameFromMediaPath");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"snprintf() passed buffer is too small: ");
        dlt_user_log_write_int(auStack_840,uVar2);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  return 0;
}



//==== FUN_0001ac5c @ 0001ac5c size=288

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_0001ac5c(char *param_1)

{
  int iVar1;
  uint uVar2;
  char acStack_b34 [772];
  undefined1 auStack_830 [2076];
  
  memset(acStack_b34,0,0x301);
  iVar1 = dlsGetParamsFromOpenSSLConfig(4,acStack_b34,0x301);
  if ((iVar1 == 1) && (uVar2 = snprintf(param_1,0x301,"%s/swl/",acStack_b34), 0x300 < uVar2)) {
    iVar1 = 0;
    if (_open != (char *)0x0) {
      if ('\x01' < *_open) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_830,"SwlProdGetSwlFolder");
          dlt_user_log_write_string(auStack_830,": ");
          dlt_user_log_write_string(auStack_830,"snprintf() passed buffer is too small: ");
          dlt_user_log_write_int(auStack_830,uVar2);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      return 0;
    }
  }
  return iVar1;
}



//==== FUN_0001ad98 @ 0001ad98 size=3956

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* WARNING: Restarted to delay deadcode elimination for space: stack */

int FUN_0001ad98(char *param_1)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  FILE *pFVar4;
  int iVar5;
  int *piVar6;
  DIR *__dirp;
  dirent *pdVar7;
  char *pcVar8;
  size_t sVar9;
  int local_14fc;
  stat sStack_14f8;
  stat sStack_14a0;
  char acStack_1448 [768];
  int local_1148 [192];
  char acStack_e48 [772];
  char acStack_b44 [772];
  undefined1 auStack_840 [2076];
  
  memset(acStack_e48,0,0x301);
  local_14fc = -1;
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdGetEncryptionKeyCounter");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"...called");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  uVar2 = snprintf(acStack_e48,0x301,"%s/%s",param_1,"encryptionKeyCounter");
  if (uVar2 < 0x301) {
    iVar3 = __xstat(3,acStack_e48,&sStack_14f8);
    if (iVar3 == -1) {
      memset(acStack_1448,0,0x300);
      memset(local_1148,0,0x300);
      memset(acStack_b44,0,0x300);
      if ((_open != (char *)0x0) && ('\x04' < *_open)) {
        iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,5);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_840,"SwlProdCreateFolderStructure");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840," called...for <<");
          dlt_user_log_write_string(auStack_840,acStack_e48);
          dlt_user_log_write_string(auStack_840,&DAT_0002d5a4);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      sVar9 = strlen(acStack_e48);
      if (sVar9 < 0x300) {
        bVar1 = true;
        strncpy((char *)local_1148,acStack_e48,0x2ff);
        pcVar8 = strrchr((char *)local_1148,0x2f);
        if (pcVar8 != (char *)0x0) {
          *pcVar8 = '\0';
        }
        pcVar8 = strtok((char *)local_1148,"/");
LAB_0001b950:
        do {
          if (!(bool)(pcVar8 != (char *)0x0 & bVar1)) {
            if (!bVar1) goto LAB_0001aeb8;
            if ((_open != (char *)0x0) && ('\x03' < *_open)) {
              iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
              if (0 < iVar3) {
                dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                dlt_user_log_write_string(auStack_840,"SwlProdCreateFolderStructure");
                dlt_user_log_write_string(auStack_840,": ");
                dlt_user_log_write_string(auStack_840,"Created directory ");
                dlt_user_log_write_string(auStack_840,acStack_1448);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            local_14fc = 0;
            goto LAB_0001b450;
          }
          uVar2 = snprintf(acStack_b44,0x300,"%s%s",acStack_1448,&DAT_0002f370);
          if (uVar2 < 0x300) {
            uVar2 = snprintf(acStack_1448,0x300,"%s%s",acStack_b44,pcVar8);
            if (uVar2 < 0x300) goto LAB_0001bac8;
            if ((_open != (char *)0x0) && ('\x01' < *_open)) {
              iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
              if (0 < iVar3) {
                dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                dlt_user_log_write_string(auStack_840,"SwlProdCreateFolderStructure");
                dlt_user_log_write_string(auStack_840,": ");
                dlt_user_log_write_string(auStack_840," snprintf fails (2)! tmpDir: ");
                dlt_user_log_write_string(auStack_840,acStack_1448);
                dlt_user_log_write_finish(auStack_840);
              }
            }
          }
          else if ((_open != (char *)0x0) && ('\x01' < *_open)) {
            iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
              dlt_user_log_write_string(auStack_840,"SwlProdCreateFolderStructure");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840," snprintf fails! tmpString: ");
              dlt_user_log_write_string(auStack_840,acStack_b44);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          bVar1 = false;
        } while( true );
      }
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_840,"SwlProdCreateFolderStructure");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840," invalid buffer length: fileName len ");
          sVar9 = strlen(acStack_e48);
          dlt_user_log_write_int(auStack_840,sVar9);
          dlt_user_log_write_string(auStack_840,", destination buffer len ");
          dlt_user_log_write_int(auStack_840,0x300);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      pFVar4 = fopen(acStack_e48,"r");
      if (pFVar4 == (FILE *)0x0) {
        if ((_open != (char *)0x0) && ('\x01' < *_open)) {
          iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
            dlt_user_log_write_string(auStack_840,"SwlProdGetEncryptionKeyCounter");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840," the file [");
            dlt_user_log_write_string(auStack_840,acStack_e48);
            dlt_user_log_write_string(auStack_840,"] exists, but cannot be opened! ");
            dlt_user_log_write_string(auStack_840," errno: ");
            piVar6 = __errno_location();
            dlt_user_log_write_int(auStack_840,*piVar6);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar3 = -1;
        sfi_RemoveFile(acStack_e48);
        memset(acStack_b44,0,0x301);
        local_1148[0] = -1;
        iVar5 = FUN_0001ac5c(acStack_b44);
        if (iVar5 == 1) {
          __dirp = opendir(acStack_b44);
          if (__dirp != (DIR *)0x0) {
            pdVar7 = readdir(__dirp);
            while (pdVar7 != (dirent *)0x0) {
              pcVar8 = strrchr(pdVar7->d_name,0x5f);
              if (pcVar8 != (char *)0x0) {
                iVar5 = __isoc99_sscanf(pcVar8,"_%d.key",local_1148);
                if (iVar5 == 1) {
                  if (iVar3 < local_1148[0]) {
                    iVar3 = local_1148[0];
                  }
                }
                else if ((_open != (char *)0x0) && ('\x02' < *_open)) {
                  iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
                  if (0 < iVar5) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                    dlt_user_log_write_string(auStack_840,"SwlProdGetMaxEncKeyCounter");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string(auStack_840,"Could not get keyCount from: ");
                    dlt_user_log_write_string(auStack_840,pdVar7->d_name);
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
              }
              pdVar7 = readdir(__dirp);
            }
            closedir(__dirp);
            goto LAB_0001b3b0;
          }
          if ((_open != (char *)0x0) && ('\x01' < *_open)) {
            iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
              dlt_user_log_write_string(auStack_840,"SwlProdGetMaxEncKeyCounter");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840,"Could not open dir: ");
              dlt_user_log_write_string(auStack_840,acStack_b44);
              dlt_user_log_write_finish(auStack_840);
            }
            iVar3 = -1;
            goto LAB_0001b3b0;
          }
LAB_0001b704:
          local_14fc = 0;
        }
        else {
LAB_0001b3b0:
          if ((_open != (char *)0x0) && ('\x03' < *_open)) {
            iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
            if (0 < iVar5) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
              dlt_user_log_write_string(auStack_840,"SwlProdGetMaxEncKeyCounter");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840," max counter: ");
              dlt_user_log_write_int(auStack_840,iVar3);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          if (iVar3 == -1) goto LAB_0001b704;
          local_14fc = iVar3 + 1;
        }
LAB_0001b450:
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
            dlt_user_log_write_string(auStack_840,"SwlProdGetEncryptionKeyCounter");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840,"Creating file ");
            dlt_user_log_write_string(auStack_840,acStack_e48);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        pFVar4 = fopen(acStack_e48,"w");
        if (pFVar4 == (FILE *)0x0) {
          local_14fc = -1;
          goto LAB_0001aed8;
        }
        iVar3 = fprintf(pFVar4,"%d",local_14fc + 1);
        if (((iVar3 < 0) && (_open != (char *)0x0)) && ('\x01' < *_open)) {
          iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar5) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
            dlt_user_log_write_string(auStack_840,"SwlProdGetEncryptionKeyCounter");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840," fprintf() failed with error: ");
            piVar6 = __errno_location();
            dlt_user_log_write_int(auStack_840,*piVar6);
            dlt_user_log_write_string(auStack_840,", dwRetVal: ");
            dlt_user_log_write_int(auStack_840,iVar3);
            dlt_user_log_write_string(auStack_840,", line: ");
            dlt_user_log_write_int(auStack_840,0x1d8);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      else {
        iVar3 = __isoc99_fscanf(pFVar4,"%d",&local_14fc);
        if (((iVar3 != 1) && (local_14fc = -1, _open != (char *)0x0)) && ('\x01' < *_open)) {
          iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar5) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
            dlt_user_log_write_string(auStack_840,"SwlProdGetEncryptionKeyCounter");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840," fscanf() failed with error: ");
            piVar6 = __errno_location();
            dlt_user_log_write_int(auStack_840,*piVar6);
            dlt_user_log_write_string(auStack_840,", dwRetVal: ");
            dlt_user_log_write_int(auStack_840,iVar3);
            dlt_user_log_write_string(auStack_840,", line: ");
            dlt_user_log_write_int(auStack_840,0x1a2);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        pFVar4 = freopen(acStack_e48,"w",pFVar4);
        if (pFVar4 == (FILE *)0x0) goto LAB_0001aeb8;
        iVar3 = local_14fc;
        if (local_14fc != 0x7ffffffe) {
          iVar3 = local_14fc + 1;
        }
        iVar3 = fprintf(pFVar4,"%d",iVar3);
        if (((iVar3 < 0) && (_open != (char *)0x0)) && ('\x01' < *_open)) {
          iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar5) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
            dlt_user_log_write_string(auStack_840,"SwlProdGetEncryptionKeyCounter");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840," fprintf() failed with error: ");
            piVar6 = __errno_location();
            dlt_user_log_write_int(auStack_840,*piVar6);
            dlt_user_log_write_string(auStack_840,", dwRetVal: ");
            dlt_user_log_write_int(auStack_840,iVar3);
            dlt_user_log_write_string(auStack_840,", line: ");
            dlt_user_log_write_int(auStack_840,0x1ad);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      sfi_SyncFileToDisk(pFVar4,acStack_e48);
      fclose(pFVar4);
    }
  }
  else if ((_open != (char *)0x0) && ('\x01' < *_open)) {
    iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdGetEncryptionKeyCounter");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"snprintf() passed buffer is too small: ");
      dlt_user_log_write_int(auStack_840,uVar2);
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_0001aeb8:
  if ((-1 < local_14fc) && (DAT_0003a760 < 0)) {
    DAT_0003a760 = local_14fc;
  }
LAB_0001aed8:
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdGetEncryptionKeyCounter");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840," EncryptionKeyCounter: ");
      dlt_user_log_write_int(auStack_840,local_14fc);
      dlt_user_log_write_finish(auStack_840);
      return local_14fc;
    }
  }
  return local_14fc;
LAB_0001bac8:
  iVar3 = __xstat(3,acStack_1448,&sStack_14a0);
  if (iVar3 == -1) {
    iVar3 = mkdir(acStack_1448,0x1a1);
    if (iVar3 == 0) {
      bVar1 = true;
      sfi_SyncFolderToDisk(acStack_1448);
      goto LAB_0001bb98;
    }
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_840,"SwlProdCreateFolderStructure");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"Failed to create directory ");
        dlt_user_log_write_string(auStack_840,acStack_1448);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else {
    if ((sStack_14a0.st_mode & 0xf000) == 0x4000) {
      bVar1 = true;
      goto LAB_0001bb98;
    }
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar3 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_840,"SwlProdCreateFolderStructure");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"Directory \'");
        dlt_user_log_write_string(auStack_840,acStack_1448);
        dlt_user_log_write_string
                  (auStack_840,"\' cannot be created! File with the same name already exists!");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  bVar1 = false;
LAB_0001bb98:
  pcVar8 = strtok((char *)0x0,"/");
  goto LAB_0001b950;
}



//==== SwlProdEncKeyStore @ 0001be98 size=2532

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

char * SwlProdEncKeyStore(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  uint uVar1;
  DIR *pDVar2;
  dirent *pdVar3;
  char *pcVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  char *local_1ad4;
  char *local_1ad0;
  char *local_1ac8;
  int local_1ab8;
  undefined1 auStack_1ab4 [4];
  stat sStack_1ab0;
  undefined1 auStack_1a58 [772];
  undefined1 auStack_1754 [772];
  char acStack_1450 [772];
  char acStack_114c [772];
  char acStack_e48 [772];
  char acStack_b44 [772];
  undefined1 auStack_840 [2076];
  
  memset(auStack_1a58,0,0x301);
  memset(auStack_1754,0,0x301);
  memset(acStack_1450,0,0x301);
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar7 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar7) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdEncKeyStore");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"...called");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  local_1ac8 = (char *)FUN_0001ac5c(auStack_1754);
  if (local_1ac8 == (char *)0x1) {
    iVar7 = FUN_0001ad98(auStack_1754);
    if (iVar7 < 0) {
      if (_open == (char *)0x0) {
LAB_0001c7cc:
        local_1ac8 = _open;
      }
      else if (*_open < '\x02') {
        local_1ac8 = (char *)0x0;
      }
      else {
        iVar7 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar7) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_840,"SwlProdEncKeyStore");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"Could not get encryptionKeyCounter");
          dlt_user_log_write_finish(auStack_840);
        }
LAB_0001c544:
        local_1ac8 = (char *)0x0;
      }
      goto LAB_0001bf38;
    }
    local_1ac8 = (char *)FUN_0001a874(param_1,param_2,auStack_1a58,"encryption_%s_%d.key",iVar7);
    if (local_1ac8 != (char *)0x1) goto LAB_0001bf38;
    uVar1 = snprintf(acStack_1450,0x301,"%s%s",auStack_1754,auStack_1a58);
    if (0x300 < uVar1) {
      if (_open == (char *)0x0) goto LAB_0001c7cc;
      if ('\x01' < *_open) {
        iVar7 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar7) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_840,"SwlProdEncKeyStore");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"snprintf() passed buffer is too small: ");
          dlt_user_log_write_int(auStack_840,uVar1);
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_0001c544;
      }
      local_1ac8 = (char *)0x0;
      goto LAB_0001bf38;
    }
    local_1ac8 = (char *)SwlProdCopyFile(param_3,acStack_1450,0);
    pcVar4 = _open;
    if (_open == (char *)0x0) {
      memset(acStack_114c,0,0x301);
      memset(acStack_e48,0,0x301);
      memset(acStack_b44,0,0x301);
      goto LAB_0001bf90;
    }
    if (local_1ac8 == (char *)0x1) {
      if ('\x03' < *_open) goto LAB_0001c724;
    }
    else if ('\x01' < *_open) {
LAB_0001c724:
      iVar7 = dlt_user_log_write_start(&SwlCtx,auStack_840);
      if (0 < iVar7) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_840,"SwlProdEncKeyStore");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,param_3);
        dlt_user_log_write_string(auStack_840," copied with ");
        pcVar4 = "success to ";
        if (local_1ac8 != (char *)0x1) {
          pcVar4 = "error to ";
        }
        dlt_user_log_write_string(auStack_840,pcVar4);
        dlt_user_log_write_string(auStack_840,acStack_1450);
        dlt_user_log_write_finish(auStack_840);
      }
      goto LAB_0001bf38;
    }
    memset(acStack_114c,0,0x301);
    memset(acStack_e48,0,0x301);
    memset(acStack_b44,0,0x301);
  }
  else {
LAB_0001bf38:
    pcVar4 = _open;
    memset(acStack_114c,0,0x301);
    memset(acStack_e48,0,0x301);
    memset(acStack_b44,0,0x301);
    if (pcVar4 == (char *)0x0) goto LAB_0001bf90;
  }
  if ('\x03' < *pcVar4) {
    iVar7 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar7) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdRemoveOldLicenses");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"...called");
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_0001bf90:
  local_1ad0 = acStack_e48;
  local_1ad4 = acStack_b44;
  uVar1 = FUN_0001ac5c(acStack_114c);
  if (uVar1 == 1) {
    pDVar2 = opendir(acStack_114c);
    if (pDVar2 == (DIR *)0x0) {
      if (_open == (char *)0x0) {
        uVar1 = 0;
        iVar7 = 0;
      }
      else if (*_open < '\x02') {
        uVar1 = 0;
        iVar7 = 0;
      }
      else {
        iVar7 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar7) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_840,"SwlProdRemoveOldLicenses");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"Could not open directory: ");
          dlt_user_log_write_string(auStack_840,acStack_114c);
          dlt_user_log_write_finish(auStack_840);
        }
        iVar7 = 0;
        uVar1 = 0;
      }
    }
    else {
      pdVar3 = readdir(pDVar2);
      if (pdVar3 == (dirent *)0x0) {
        iVar7 = 0;
      }
      else {
        iVar7 = 0;
        do {
          iVar6 = SwlSearchSubstring(pdVar3->d_name,".key",auStack_1ab4);
          if (iVar6 == 1) {
            iVar7 = iVar7 + 1;
          }
          pdVar3 = readdir(pDVar2);
        } while (pdVar3 != (dirent *)0x0);
      }
      closedir(pDVar2);
    }
  }
  else {
    iVar7 = 0;
  }
  do {
    while( true ) {
      while( true ) {
        if (uVar1 != 1 || iVar7 < 0x41) {
          return local_1ac8;
        }
        pDVar2 = opendir(acStack_114c);
        if (pDVar2 != (DIR *)0x0) break;
        uVar1 = 0;
        if (_open != (char *)0x0) {
          if (*_open < '\x02') {
            uVar1 = 0;
          }
          else {
            iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
            if (0 < iVar6) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
              dlt_user_log_write_string(auStack_840,"SwlProdRemoveOldLicenses");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840,"Could not open directory: ");
              dlt_user_log_write_string(auStack_840,acStack_114c);
              dlt_user_log_write_finish(auStack_840);
            }
            uVar1 = 0;
          }
        }
      }
      pdVar3 = readdir(pDVar2);
      if (pdVar3 != (dirent *)0x0) break;
LAB_0001c230:
      uVar1 = 0;
      closedir(pDVar2);
    }
    iVar6 = 0x7fffffff;
    do {
      while( true ) {
        pcVar4 = strrchr(pdVar3->d_name,0x5f);
        if (pcVar4 != (char *)0x0) break;
LAB_0001c04c:
        pdVar3 = readdir(pDVar2);
        if (pdVar3 == (dirent *)0x0) goto LAB_0001c164;
      }
      iVar5 = __isoc99_sscanf(pcVar4,"_%d.key",&local_1ab8);
      if (((iVar5 != 1) || (iVar6 <= local_1ab8)) || (DAT_0003a760 <= local_1ab8))
      goto LAB_0001c04c;
      uVar1 = snprintf(local_1ad0,0x301,"%s",pdVar3->d_name);
      if (uVar1 < 0x301) {
        iVar6 = local_1ab8;
        goto LAB_0001c04c;
      }
      if ((_open == (char *)0x0) || (*_open < '\x02')) goto LAB_0001c04c;
      iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (iVar5 < 1) goto LAB_0001c04c;
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdRemoveOldLicenses");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"snprintf() passed buffer is too small: ");
      dlt_user_log_write_int(auStack_840,uVar1);
      dlt_user_log_write_finish(auStack_840);
      pdVar3 = readdir(pDVar2);
    } while (pdVar3 != (dirent *)0x0);
LAB_0001c164:
    if (iVar6 == 0x7fffffff) goto LAB_0001c230;
    uVar1 = snprintf(local_1ad4,0x301,"%s/%s",acStack_114c,local_1ad0);
    if (0x300 < uVar1) {
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar6) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_840,"SwlProdRemoveOldLicenses");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"snprintf() passed buffer is too small: ");
          dlt_user_log_write_int(auStack_840,uVar1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_0001c230;
    }
    sfi_RemoveFile(local_1ad4);
    iVar6 = __xstat(3,local_1ad4,&sStack_1ab0);
    if (iVar6 == -1) {
      iVar7 = iVar7 + -1;
    }
    uVar1 = (uint)(iVar6 == -1);
    closedir(pDVar2);
  } while( true );
}



//==== SwlProdEncKeyRetrieve @ 0001c938 size=1404

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int SwlProdEncKeyRetrieve(undefined4 param_1,char *param_2,size_t param_3)

{
  char cVar1;
  int iVar2;
  DIR *__dirp;
  dirent *pdVar3;
  char *pcVar4;
  char *__s;
  int local_e60;
  int local_e5c;
  int local_e50;
  int local_e4c;
  char acStack_e48 [772];
  char local_b44 [772];
  undefined1 auStack_840 [2076];
  
  memset(acStack_e48,0,0x301);
  memset(local_b44,0,0x301);
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdEncKeyRetrieve");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"...called");
      dlt_user_log_write_finish(auStack_840);
      iVar2 = FUN_0001ac5c(acStack_e48);
      goto joined_r0x0001c9b4;
    }
  }
  iVar2 = FUN_0001ac5c(acStack_e48);
joined_r0x0001c9b4:
  if (iVar2 == 1) {
    __dirp = opendir(acStack_e48);
    if (__dirp != (DIR *)0x0) {
      pdVar3 = readdir(__dirp);
      if (pdVar3 == (dirent *)0x0) {
        closedir(__dirp);
        return 0;
      }
      local_e5c = -1;
      local_e60 = 0;
      do {
        __s = pdVar3->d_name;
        iVar2 = SwlSearchSubstring(__s,"\\encryption_",&local_e4c);
        if (iVar2 == 1) {
          snprintf(local_b44,0x301,"%s",__s);
          local_b44[local_e4c + 1] = '\0';
          pcVar4 = strrchr(__s,0x5f);
          if (pcVar4 != (char *)0x0) {
            iVar2 = __isoc99_sscanf(pcVar4,"_%d.key",&local_e50);
            if (iVar2 == 1) {
              if (local_b44[0] != '\0') {
                pcVar4 = local_b44;
                cVar1 = local_b44[0];
                do {
                  pcVar4 = pcVar4 + 1;
                  if (cVar1 == '\\') {
                    pcVar4[-1] = '/';
                  }
                  cVar1 = *pcVar4;
                } while (cVar1 != '\0');
              }
              iVar2 = SwlSearchSubstring(param_1,local_b44,&local_e4c);
              if ((iVar2 == 1) && (local_e5c < local_e50)) {
                iVar2 = snprintf(param_2,param_3,"%s%s",acStack_e48,__s);
                if ((int)param_3 < iVar2) {
                  if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                    if (0 < iVar2) {
                      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                      dlt_user_log_write_string(auStack_840,"SwlProdEncKeyRetrieve");
                      dlt_user_log_write_string(auStack_840,": ");
                      dlt_user_log_write_string(auStack_840,"Enc key file name truncated: ");
                      dlt_user_log_write_string(auStack_840,param_2);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                }
                else {
                  local_e5c = local_e50;
                  local_e60 = 1;
                }
              }
            }
            else if ((_open != (char *)0x0) && ('\x02' < *_open)) {
              iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
              if (0 < iVar2) {
                dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                dlt_user_log_write_string(auStack_840,"SwlProdEncKeyRetrieve");
                dlt_user_log_write_string(auStack_840,": ");
                dlt_user_log_write_string(auStack_840,"Wrong filename format for: ");
                dlt_user_log_write_string(auStack_840,__s);
                dlt_user_log_write_finish(auStack_840);
              }
            }
          }
        }
        else if ((_open != (char *)0x0) && ('\x02' < *_open)) {
          iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
            dlt_user_log_write_string(auStack_840,"SwlProdEncKeyRetrieve");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840," substring not found: ");
            dlt_user_log_write_string(auStack_840,"\\encryption_");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        pdVar3 = readdir(__dirp);
      } while (pdVar3 != (dirent *)0x0);
      closedir(__dirp);
      if (local_e60 != 1) {
        return local_e60;
      }
      if (_open == (char *)0x0) {
        return 1;
      }
      if (*_open < '\x04') {
        return 1;
      }
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (iVar2 < 1) {
        return 1;
      }
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdEncKeyRetrieve");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"The following encryption key will be used: ");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_finish(auStack_840);
      return 1;
    }
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_840,"SwlProdEncKeyRetrieve");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"Couldn\'t open directory: ");
        dlt_user_log_write_string(auStack_840,acStack_e48);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  return 0;
}



//==== SwlProdEncKeyLookup @ 0001cf2c size=1604

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int SwlProdEncKeyLookup(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  DIR *__dirp;
  dirent *pdVar2;
  size_t __n;
  uint uVar3;
  int iVar4;
  char *pcVar5;
  char acStack_1754 [772];
  char acStack_1450 [772];
  char acStack_114c [772];
  char acStack_e48 [772];
  char acStack_b44 [772];
  undefined1 auStack_840 [2076];
  
  memset(acStack_1754,0,0x301);
  memset(acStack_1450,0,0x301);
  memset(acStack_114c,0,0x301);
  memset(acStack_e48,0,0x301);
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdEncKeyLookup");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"...called");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar1 = FUN_0001a874(param_1,param_2,acStack_1754,"encryption_%s_",0);
  if (iVar1 == 1) {
    memset(acStack_b44,0,0x301);
    iVar1 = FUN_0001ac5c(acStack_b44);
    if ((iVar1 != 1) || (__dirp = opendir(acStack_b44), __dirp == (DIR *)0x0)) {
      return 0;
    }
    pdVar2 = readdir(__dirp);
    __n = strlen(acStack_1754);
    if (pdVar2 != (dirent *)0x0) {
      do {
        iVar1 = strncmp(pdVar2->d_name,acStack_1754,__n);
        if (iVar1 == 0) {
          uVar3 = snprintf(acStack_1450,0x301,"%s%s",acStack_b44,pdVar2->d_name);
          if (uVar3 < 0x301) {
            closedir(__dirp);
            if ((_open != (char *)0x0) && ('\x03' < *_open)) {
              iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
              if (0 < iVar1) {
                dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                dlt_user_log_write_string(auStack_840,"SwlProdEncKeyLookup");
                dlt_user_log_write_string(auStack_840,": ");
                dlt_user_log_write_string(auStack_840,"License key is already there! FileName: =");
                dlt_user_log_write_string(auStack_840,acStack_1754);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar1 = FUN_0001ac5c(acStack_e48);
            if (iVar1 != 1) {
              return iVar1;
            }
            iVar1 = FUN_0001ad98(acStack_e48);
            if (iVar1 < 0) {
              if (_open == (char *)0x0) {
                return 0;
              }
              if (*_open < '\x03') {
                return 0;
              }
              iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
              if (iVar4 < 1) {
                return 0;
              }
              dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
              dlt_user_log_write_string(auStack_840,"SwlProdEncKeyLookup");
              dlt_user_log_write_string(auStack_840,": ");
              pcVar5 = " invalid counter: ";
              iVar4 = iVar1;
            }
            else {
              iVar4 = 0x301;
              uVar3 = snprintf(acStack_114c,0x301,"%s%s%d.key",acStack_e48,acStack_1754,iVar1);
              if (uVar3 < 0x302) {
                if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                  iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                  if (0 < iVar1) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                    dlt_user_log_write_string(auStack_840,"SwlProdEncKeyLookup");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string(auStack_840," renaming ");
                    dlt_user_log_write_string(auStack_840,acStack_1450);
                    dlt_user_log_write_string(auStack_840,&DAT_0002e06c);
                    dlt_user_log_write_string(auStack_840,acStack_114c);
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
                iVar1 = rename(acStack_1450,acStack_114c);
                if (iVar1 == 0) {
                  sfi_SyncFolderToDisk(acStack_e48);
                  return 1;
                }
                if (_open == (char *)0x0) {
                  return 1;
                }
                if (*_open < '\x03') {
                  return 1;
                }
                iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
                if (iVar1 < 1) {
                  return 1;
                }
                dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                dlt_user_log_write_string(auStack_840,"SwlProdEncKeyLookup");
                dlt_user_log_write_string(auStack_840,": ");
                dlt_user_log_write_string(auStack_840,"Could not rename file: ");
                dlt_user_log_write_string(auStack_840,acStack_1450);
                dlt_user_log_write_finish(auStack_840);
                return 1;
              }
              if (_open == (char *)0x0) {
                return 0;
              }
              if (*_open < '\x02') {
                return 0;
              }
              iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
              if (iVar1 < 1) {
                return 0;
              }
              dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
              dlt_user_log_write_string(auStack_840,"SwlProdEncKeyLookup");
              dlt_user_log_write_string(auStack_840,": ");
              pcVar5 = "snprintf() passed buffer is too small: ";
            }
            dlt_user_log_write_string(auStack_840,pcVar5);
            dlt_user_log_write_int(auStack_840,iVar4);
            dlt_user_log_write_finish(auStack_840);
            return 0;
          }
          if (((_open != (char *)0x0) && ('\x01' < *_open)) &&
             (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2), 0 < iVar1)) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
            dlt_user_log_write_string(auStack_840,"SwlProdIsInCache");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840,"snprintf() passed buffer is too small: ");
            dlt_user_log_write_int(auStack_840,uVar3);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        pdVar2 = readdir(__dirp);
      } while (pdVar2 != (dirent *)0x0);
    }
    iVar1 = 0;
    closedir(__dirp);
  }
  return iVar1;
}



//==== FUN_0001d5f8 @ 0001d5f8 size=1020

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0001d5f8(void)

{
  int iVar1;
  undefined1 auStack_830 [2076];
  
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"ENVC >> ");
      dlt_user_log_write_string(auStack_830,"DbusMainThread");
      dlt_user_log_write_string(auStack_830,"Spawned DBUS running...");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  g_EnvGMLTreadContext = g_main_context_new();
  if (g_EnvGMLTreadContext == 0) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"ENVC >> ");
        dlt_user_log_write_string(auStack_830,"DbusMainThread");
        dlt_user_log_write_string(auStack_830,"g_main_context_new failed !");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    goto LAB_0001d724;
  }
  g_main_context_push_thread_default();
  DAT_0003a878 = g_main_loop_new(g_EnvGMLTreadContext,0);
  if (DAT_0003a878 == 0) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"ENVC >> ");
        dlt_user_log_write_string(auStack_830,"DbusMainThread");
        dlt_user_log_write_string(auStack_830,"g_main_loop cannot be created !");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"ENVC >> ");
        dlt_user_log_write_string(auStack_830,"DbusMainThread");
        dlt_user_log_write_string
                  (auStack_830,"g_main_loop successfully created. Connecting to DBUS...");
        dlt_user_log_write_finish(auStack_830);
      }
      if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
         (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"ENVC >> ");
        dlt_user_log_write_string(auStack_830,"ConnectToSensorDbusServer");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    DAT_0003a87c = g_bus_get_sync(1,0,0);
    if (DAT_0003a87c == 0) {
      if (_open != (char *)0x0) {
        if ('\x02' < *_open) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,3);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_830,"ENVC >> ");
            dlt_user_log_write_string(auStack_830,"ConnectToSensorDbusServer");
            dlt_user_log_write_string(auStack_830,"g_bus_get_sync failed !");
            dlt_user_log_write_finish(auStack_830);
          }
        }
        goto LAB_0001d6e0;
      }
    }
    else {
      sensor_isensor_connection_proxy_new
                (DAT_0003a87c,1,"com.contiautomotive.sensor","/com/contiautomotive/sensor",0,
                 FUN_0001da50,0);
      g_main_loop_run(DAT_0003a878);
LAB_0001d6e0:
      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"ENVC >> ");
          dlt_user_log_write_string(auStack_830,"DbusMainThread");
          dlt_user_log_write_string(auStack_830,"g_main_loop finished. Deinit started...");
          dlt_user_log_write_finish(auStack_830);
        }
      }
    }
    g_main_loop_unref(DAT_0003a878);
    DAT_0003a878 = 0;
  }
  g_main_context_pop_thread_default(g_EnvGMLTreadContext);
  g_main_context_unref(g_EnvGMLTreadContext);
  g_EnvGMLTreadContext = 0;
LAB_0001d724:
  secOsal_SemaphorePost(&DAT_0003a880);
  return 0;
}



//==== FUN_0001da50 @ 0001da50 size=556

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001da50(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  undefined4 uVar2;
  int local_82c;
  undefined1 auStack_828 [2072];
  
  local_82c = 0;
  DAT_0003a8d8 = sensor_isensor_connection_proxy_new_finish(param_2,&local_82c);
  if (local_82c == 0) {
    if (DAT_0003a8d8 != 0) {
      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_828,"ENVC >> ");
          dlt_user_log_write_string(auStack_828,"ProxyNewCB");
          dlt_user_log_write_string(auStack_828,"connected with bus name:");
          uVar2 = g_dbus_connection_get_unique_name(DAT_0003a87c);
          dlt_user_log_write_string(auStack_828,uVar2);
          dlt_user_log_write_finish(auStack_828);
        }
      }
      sensor_isensor_connection_call_get_sock_address(DAT_0003a8d8,0,FUN_0001dcb0,0);
      return;
    }
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"ENVC >> ");
        dlt_user_log_write_string(auStack_828,"ProxyNewCB");
        dlt_user_log_write_string
                  (auStack_828,"proxy consumer not created! Proxy new finish returned NULL value!");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    g_main_loop_quit(DAT_0003a878);
  }
  else {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"ENVC >> ");
        dlt_user_log_write_string(auStack_828,"ProxyNewCB");
        dlt_user_log_write_string(auStack_828,"proxy consumer not created:");
        dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_82c + 8));
        dlt_user_log_write_finish(auStack_828);
      }
    }
    g_error_free(local_82c);
    DAT_0003a8d8 = 0;
    g_main_loop_quit(DAT_0003a878);
  }
  return;
}



//==== FUN_0001dcb0 @ 0001dcb0 size=1132

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001dcb0(undefined4 param_1,undefined4 param_2)

{
  char cVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int local_83c;
  undefined4 local_838;
  int local_834;
  undefined1 auStack_830 [2076];
  
  local_83c = 0;
  local_838 = 0;
  iVar2 = sensor_isensor_connection_call_get_sock_address_finish
                    (DAT_0003a8d8,&local_838,param_2,&local_83c);
  if ((local_83c != 0) && (iVar2 == 0)) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,3);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_830,"ENVC >> ");
        dlt_user_log_write_string(auStack_830,"GetSockAddrCB");
        dlt_user_log_write_string(auStack_830,"getSocket failed:");
        dlt_user_log_write_string(auStack_830,*(undefined4 *)(local_83c + 8));
        dlt_user_log_write_finish(auStack_830);
      }
    }
    g_error_free(local_83c);
    DAT_0003a8dc = 0;
    g_main_loop_quit(DAT_0003a878);
    return;
  }
  DAT_0003a8dc = local_838;
  if (_open == (char *)0x0) {
    local_834 = 0;
  }
  else {
    if (*_open < '\x04') {
      cVar1 = *_open;
    }
    else {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_830,"ENVC >> ");
        dlt_user_log_write_string(auStack_830,"GetSockAddrCB");
        dlt_user_log_write_string(auStack_830,"socketName:");
        dlt_user_log_write_string(auStack_830,local_838);
        dlt_user_log_write_finish(auStack_830);
      }
      local_834 = 0;
      if (_open == (char *)0x0) goto LAB_0001dd98;
      cVar1 = *_open;
    }
    local_834 = 0;
    if ('\x03' < cVar1) {
      local_834 = 0;
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_830,"ENVC >> ");
        dlt_user_log_write_string(auStack_830,"StartPeerConnection");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
LAB_0001dd98:
  DAT_0003a8e0 = g_dbus_connection_new_for_address_sync(DAT_0003a8dc,1,0,0,&local_834);
  if (DAT_0003a8e0 == 0) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_830,"ENVC >> ");
        dlt_user_log_write_string(auStack_830,"StartPeerConnection");
        dlt_user_log_write_string(auStack_830,"Error connecting to D-Bus address");
        dlt_user_log_write_string(auStack_830,DAT_0003a8dc);
        dlt_user_log_write_string(auStack_830,*(undefined4 *)(local_834 + 8));
        dlt_user_log_write_finish(auStack_830);
      }
    }
    g_error_free(local_834);
    g_main_loop_quit(DAT_0003a878);
    return;
  }
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_830,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_830,"ENVC >> ");
      dlt_user_log_write_string(auStack_830,"GetSignals");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  uVar3 = g_variant_type_checked_(&DAT_0002e314);
  g_variant_builder_init(auStack_830,uVar3);
  uVar3 = g_variant_type_checked_(&DAT_0002e31c);
  g_variant_builder_open(auStack_830,uVar3);
  uVar3 = g_variant_new(&DAT_0002d2bc,0x170);
  g_variant_builder_add_value(auStack_830,uVar3);
  uVar3 = g_variant_new(&DAT_0002d2bc,0x19a);
  g_variant_builder_add_value(auStack_830,uVar3);
  uVar3 = g_variant_new(&DAT_0002d2bc,0x199);
  g_variant_builder_add_value(auStack_830,uVar3);
  g_variant_builder_close(auStack_830);
  uVar3 = g_variant_builder_end(auStack_830);
  iVar2 = DAT_0003a8e0;
  uVar4 = g_variant_type_checked_("(a(iiay))");
  g_dbus_connection_call
            (iVar2,0,"/com/contiautomotive/sensorserver","com.contiautomotive.sensor.ISensorServer",
             "getSignals",uVar3,uVar4,0,0xffffffff,0,&DAT_0001e17c,0);
  return;
}



//==== SwlEnvCondCheck @ 0001e8b0 size=1760

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

char SwlEnvCondCheck(int param_1)

{
  int iVar1;
  int iVar2;
  char *pcVar3;
  char cVar4;
  bool bVar5;
  pthread_t local_83c;
  undefined1 auStack_838 [2072];
  
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"ENVC >> ");
      dlt_user_log_write_string(auStack_838,"SwlEnvCondCheck");
      dlt_user_log_write_string(auStack_838,"SwlEnvCondCheck V2.0");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  local_83c = 0;
  iVar1 = secOsal_SemaphoreInit(&DAT_0003a880);
  if (iVar1 != 0) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"ENVC >> ");
        dlt_user_log_write_string(auStack_838,"StartMainThread");
        dlt_user_log_write_string(auStack_838,"Failed to initialize generic semaphore!");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    DAT_0003a8e4 = 0;
    DAT_0003a8e8 = 0;
    DAT_0003a8ec = 0;
    DAT_0003a8f0 = 0;
    return '\0';
  }
  g_type_init();
  iVar1 = pthread_create(&local_83c,(pthread_attr_t *)0x0,FUN_0001d5f8,(void *)0x0);
  if (iVar1 != 0) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"ENVC >> ");
        dlt_user_log_write_string(auStack_838,"StartMainThread");
        dlt_user_log_write_string(auStack_838,"Error creating dbus listener thread !");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    secOsal_SemaphoreDestroy(&DAT_0003a880);
    DAT_0003a8e4 = 0;
    DAT_0003a8e8 = 0;
    DAT_0003a8ec = 0;
    DAT_0003a8f0 = 0;
    return '\0';
  }
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"ENVC >> ");
      dlt_user_log_write_string(auStack_838,"StartMainThread");
      dlt_user_log_write_string(auStack_838,"Spawned dbus thread.");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  iVar1 = secOsal_SemaphoreTimedWait(&DAT_0003a880,5);
  if (iVar1 != 0) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"ENVC >> ");
        dlt_user_log_write_string(auStack_838,"SwlEnvCondCheck");
        dlt_user_log_write_string(auStack_838,"semaphore wait failed with err:");
        dlt_user_log_write_int(auStack_838,iVar1);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    if (DAT_0003a878 != 0) {
      g_main_loop_quit();
    }
  }
  cVar4 = DAT_0003a8f0;
  if (DAT_0003a8f0 == '\0') goto LAB_0001ea3c;
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"ENVC >> ");
      dlt_user_log_write_string(auStack_838,"EnvCondCheck");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  if (param_1 == 2) {
    if (DAT_0003a8e8 != 0) {
      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"ENVC >> ");
          dlt_user_log_write_string(auStack_838,"EnvCondCheck");
          dlt_user_log_write_string
                    (auStack_838,"package update: vehicle status condition is valid!");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      goto LAB_0001ea3c;
    }
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"ENVC >> ");
        dlt_user_log_write_string(auStack_838,"EnvCondCheck");
        dlt_user_log_write_string
                  (auStack_838,"package update: vehicle status condition is invalid!");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else {
    bVar5 = param_1 == 4;
    if (param_1 == 1 || bVar5) {
      if (DAT_0003a8ec == 2) {
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"ENVC >> ");
            dlt_user_log_write_string(auStack_838,"EnvCondCheck");
            pcVar3 = "firmware update:";
            if (bVar5) {
              pcVar3 = "data update:";
            }
            dlt_user_log_write_string(auStack_838,pcVar3);
            dlt_user_log_write_string(auStack_838,"Engine condition is valid!");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        if (param_1 != 1) goto LAB_0001ea3c;
        if (DAT_0003a8e4 == 0 || DAT_0003a8e4 == 0xffff) {
          if ((_open != (char *)0x0) && ('\x03' < *_open)) {
            iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_838,"ENVC >> ");
              dlt_user_log_write_string(auStack_838,"EnvCondCheck");
              dlt_user_log_write_string(auStack_838,"vehicle speed condition is valid.");
              dlt_user_log_write_finish(auStack_838);
            }
          }
          goto LAB_0001ea3c;
        }
        if ((_open != (char *)0x0) && ('\x02' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"ENVC >> ");
            dlt_user_log_write_string(auStack_838,"EnvCondCheck");
            dlt_user_log_write_string(auStack_838,"vehicle speed condition is invalid!");
            dlt_user_log_write_finish(auStack_838);
          }
        }
      }
      else if ((_open != (char *)0x0) && ('\x02' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"ENVC >> ");
          dlt_user_log_write_string(auStack_838,"EnvCondCheck");
          pcVar3 = "data update:";
          if (!bVar5) {
            pcVar3 = "firmware update:";
          }
          dlt_user_log_write_string(auStack_838,pcVar3);
          dlt_user_log_write_string(auStack_838,"Engine condition is invalid!");
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
  }
  cVar4 = '\0';
LAB_0001ea3c:
  secOsal_SemaphoreDestroy(&DAT_0003a880);
  DAT_0003a8e4 = 0;
  DAT_0003a8e8 = 0;
  DAT_0003a8ec = 0;
  DAT_0003a8f0 = 0;
  return cVar4;
}



//==== FUN_0001f030 @ 0001f030 size=88

void FUN_0001f030(FILE *param_1,void *param_2,int *param_3,size_t param_4)

{
  size_t sVar1;
  int iVar2;
  
  iVar2 = *param_3;
  if (param_4 != 0) {
    param_2 = memmove(param_2,(void *)((int)param_2 + (iVar2 - param_4)),param_4);
  }
  sVar1 = fread((void *)((int)param_2 + param_4),1,iVar2 - param_4,param_1);
  *param_3 = sVar1 + param_4;
  return;
}



//==== FUN_0001f088 @ 0001f088 size=1060

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

bool FUN_0001f088(void *param_1,size_t param_2,int param_3,undefined4 *param_4,uint *param_5,
                 FILE *param_6,int *param_7)

{
  int iVar1;
  size_t sVar2;
  undefined1 auStack_838 [2072];
  
  if (((_open != (char *)0x0) && ('\x04' < *_open)) &&
     (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,5), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_838,"MIMEp >> ");
    dlt_user_log_write_string(auStack_838,"storeBytesToMIMEpart");
    dlt_user_log_write_string(auStack_838," ..called ");
    dlt_user_log_write_finish(auStack_838);
  }
  if (param_3 == 1) {
    if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
       (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"MIMEp >> ");
      dlt_user_log_write_string(auStack_838,"storeBytesToMIMEpart");
      dlt_user_log_write_string(auStack_838,"-------- ");
      dlt_user_log_write_string(auStack_838,MIMEpartOutputType_enumNames._4_4_);
      dlt_user_log_write_finish(auStack_838);
    }
    if (param_6 != (FILE *)0x0) {
      sVar2 = fwrite(param_1,1,param_2,param_6);
      return param_2 == sVar2;
    }
    if (((_open != (char *)0x0) && ('\x02' < *_open)) &&
       (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"MIMEp >> ");
      dlt_user_log_write_string(auStack_838,"storeBytesToMIMEpart");
      dlt_user_log_write_string
                (auStack_838," This MIME part has output to file set, but file descriptor is NULL! "
                );
      dlt_user_log_write_finish(auStack_838);
    }
  }
  else {
    if (param_3 == 0) {
      if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
         (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_838,"MIMEp >> ");
        dlt_user_log_write_string(auStack_838,"storeBytesToMIMEpart");
        dlt_user_log_write_string(auStack_838,"-------- ");
        dlt_user_log_write_string(auStack_838,MIMEpartOutputType_enumNames._0_4_);
        dlt_user_log_write_finish(auStack_838);
      }
      return true;
    }
    if (param_3 == 2) {
      if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
         (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_838,"MIMEp >> ");
        dlt_user_log_write_string(auStack_838,"storeBytesToMIMEpart");
        dlt_user_log_write_string(auStack_838,"-------- ");
        dlt_user_log_write_string(auStack_838,MIMEpartOutputType_enumNames._8_4_);
        dlt_user_log_write_finish(auStack_838);
      }
      if (*param_5 < param_2 + *param_7) {
        if (((_open != (char *)0x0) && ('\x02' < *_open)) &&
           (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_838,"MIMEp >> ");
          dlt_user_log_write_string(auStack_838,"storeBytesToMIMEpart");
          dlt_user_log_write_string(auStack_838," Receive Buffer size ");
          dlt_user_log_write_int(auStack_838,*param_5);
          dlt_user_log_write_string(auStack_838,"exceeded! ");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      else {
        snprintf((char *)*param_4,param_2,"%s",param_1);
        *param_7 = *param_7 + param_2;
      }
    }
    else if (((_open != (char *)0x0) && ('\x02' < *_open)) &&
            (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"MIMEp >> ");
      dlt_user_log_write_string(auStack_838,"storeBytesToMIMEpart");
      dlt_user_log_write_string(auStack_838," Unexpected value from switch!");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  return false;
}



//==== FUN_0001f4fc @ 0001f4fc size=1608

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined1
FUN_0001f4fc(undefined4 param_1,void *param_2,size_t *param_3,char *param_4,FILE *param_5)

{
  size_t __needlelen;
  void *pvVar1;
  int iVar2;
  FILE *__stream;
  char *pcVar3;
  FILE *pFVar4;
  undefined1 uVar5;
  size_t __haystacklen;
  int iVar6;
  undefined4 local_844;
  undefined1 auStack_840 [2076];
  
  __needlelen = strlen(param_4);
  local_844 = 0;
  if ((_open == (char *)0x0) || (*_open < '\x05')) {
LAB_0001f570:
    if (param_5 != (FILE *)0x0) goto LAB_0001f57c;
LAB_0001f9a4:
    __stream = param_5;
    pFVar4 = param_5;
LAB_0001f59c:
    pcVar3 = (char *)0x0;
    if (_open == (char *)0x0) goto LAB_0001f5c0;
    if ('\x03' < *_open) {
      iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar6) {
        dlt_user_log_write_string(auStack_840,"MIMEp >> ");
        dlt_user_log_write_string(auStack_840,"crunchBytesUntil");
        dlt_user_log_write_string(auStack_840,"... thisMIMEpartOutputType = [");
        dlt_user_log_write_string
                  (auStack_840,*(undefined4 *)(MIMEpartOutputType_enumNames + (int)pFVar4 * 4));
        dlt_user_log_write_string(auStack_840,&DAT_0002e914);
        dlt_user_log_write_int(auStack_840,pFVar4);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else {
    iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,5);
    if (iVar6 < 1) goto LAB_0001f570;
    dlt_user_log_write_string(auStack_840,"MIMEp >> ");
    dlt_user_log_write_string(auStack_840,"crunchBytesUntil");
    dlt_user_log_write_string(auStack_840,"... called for :[");
    dlt_user_log_write_string(auStack_840,param_4);
    dlt_user_log_write_string(auStack_840,"] strlen=");
    dlt_user_log_write_int(auStack_840,__needlelen);
    dlt_user_log_write_finish(auStack_840);
    if (param_5 == (FILE *)0x0) goto LAB_0001f9a4;
LAB_0001f57c:
    if (param_5->_flags == 0) {
LAB_0001f9b4:
      __stream = (FILE *)0x0;
      pFVar4 = (FILE *)0x0;
      goto LAB_0001f59c;
    }
    if (param_5->_IO_read_ptr != (char *)0x0) {
      __stream = (FILE *)0x0;
      pFVar4 = (FILE *)0x2;
      goto LAB_0001f59c;
    }
    if (param_5->_IO_read_base == (char *)0x0) goto LAB_0001f9b4;
    __stream = fopen(param_5->_IO_read_base,"wb");
    if (__stream == (FILE *)0x0) {
      if (_open == (char *)0x0) {
        pFVar4 = (FILE *)0x0;
        goto LAB_0001fb24;
      }
      if ('\x01' < *_open) {
        iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar6) {
          dlt_user_log_write_string(auStack_840,"MIMEp >> ");
          dlt_user_log_write_string(auStack_840,"checkMIMEpartOutputType");
          dlt_user_log_write_string(auStack_840," Cannot open MIME-part file: [");
          dlt_user_log_write_string(auStack_840,param_5->_IO_read_base);
          dlt_user_log_write_string(auStack_840,&DAT_0002e8c4);
          dlt_user_log_write_finish(auStack_840);
        }
        pFVar4 = (FILE *)0x0;
        goto LAB_0001f59c;
      }
      pFVar4 = (FILE *)0x0;
    }
    else {
      if (_open == (char *)0x0) {
        pFVar4 = (FILE *)0x1;
LAB_0001fb24:
        pcVar3 = (char *)0x0;
        goto LAB_0001f5c0;
      }
      if ('\x03' < *_open) {
        iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
        if (0 < iVar6) {
          dlt_user_log_write_string(auStack_840,"MIMEp >> ");
          dlt_user_log_write_string(auStack_840,"checkMIMEpartOutputType");
          dlt_user_log_write_string(auStack_840," Successfully opened --- MIME-part file: [");
          dlt_user_log_write_string(auStack_840,param_5->_IO_read_base);
          dlt_user_log_write_string(auStack_840,&DAT_0002e8c4);
          dlt_user_log_write_finish(auStack_840);
        }
        pFVar4 = (FILE *)0x1;
        goto LAB_0001f59c;
      }
      pFVar4 = (FILE *)0x1;
    }
  }
  pcVar3 = _open;
LAB_0001f5c0:
  do {
    __haystacklen = *param_3;
    pvVar1 = memmem(param_2,__haystacklen,param_4,__needlelen);
    if (pvVar1 != (void *)0x0) {
      if ((pcVar3 == (char *)0x0) || (*pcVar3 < '\x04')) {
        iVar6 = (int)pvVar1 - (int)param_2;
      }
      else {
        iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
        if (0 < iVar6) {
          dlt_user_log_write_string(auStack_840,"MIMEp >> ");
          dlt_user_log_write_string(auStack_840,"crunchBytesUntil");
          dlt_user_log_write_string(auStack_840," Match found! ");
          dlt_user_log_write_finish(auStack_840);
        }
        iVar6 = (int)pvVar1 - (int)param_2;
        if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
           (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"MIMEp >> ");
          dlt_user_log_write_string(auStack_840,"crunchBytesUntil");
          dlt_user_log_write_string(auStack_840," Match found and processed! : crunchFirstBytes = ")
          ;
          dlt_user_log_write_int(auStack_840,iVar6);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      uVar5 = 1;
      FUN_0001f088(param_2,iVar6,pFVar4,&param_5->_IO_read_ptr,&param_5->_IO_read_end,__stream,
                   &local_844);
      FUN_0001f030(param_1,param_2,param_3,(*param_3 - __needlelen) - iVar6);
LAB_0001f68c:
      if (__stream != (FILE *)0x0) {
        sfi_SyncFileToDisk(__stream,param_5->_IO_read_base);
        fclose(__stream);
      }
      if (pFVar4 != (FILE *)0x0) {
        *(undefined1 *)&param_5->_IO_write_base = uVar5;
      }
      return uVar5;
    }
    if ((pcVar3 != (char *)0x0) && ('\x03' < *pcVar3)) {
      iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar6) {
        dlt_user_log_write_string(auStack_840,"MIMEp >> ");
        dlt_user_log_write_string(auStack_840,"crunchBytesUntil");
        dlt_user_log_write_string(auStack_840," Match not found in this buffer! ");
        dlt_user_log_write_finish(auStack_840);
      }
      __haystacklen = *param_3;
    }
    FUN_0001f088(param_2,__haystacklen - __needlelen,pFVar4,&param_5->_IO_read_ptr,
                 &param_5->_IO_read_end,__stream,&local_844);
    iVar6 = FUN_0001f030(param_1,param_2,param_3,__needlelen);
    if (iVar6 == 0) {
      uVar5 = 0;
      goto LAB_0001f68c;
    }
    pcVar3 = _open;
  } while( true );
}



//==== SWLProcessMIMESrvResponse @ 0001fba0 size=4984

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* WARNING: Restarted to delay deadcode elimination for space: stack */

uint SWLProcessMIMESrvResponse(char *param_1,char *param_2,undefined4 param_3)

{
  char cVar1;
  size_t sVar2;
  void *pvVar3;
  uint uVar4;
  int iVar5;
  int iVar6;
  FILE *__stream;
  uint uVar7;
  int iVar8;
  char **ppcVar9;
  char *pcVar10;
  int local_1264;
  int *local_1230;
  int local_122c;
  int local_1228;
  size_t local_1224;
  char *local_1220;
  int *local_121c;
  undefined4 local_1218;
  undefined4 local_1214;
  char local_1210;
  char *local_120c;
  undefined4 local_1208;
  undefined4 local_1204;
  undefined4 local_1200;
  undefined1 local_11fc;
  undefined4 local_11f8;
  undefined4 local_11f4;
  undefined4 local_11f0;
  undefined4 local_11ec;
  undefined1 local_11e8;
  undefined4 local_11e4;
  char acStack_11e0 [76];
  char local_1194 [84];
  int local_1140;
  undefined1 local_113c;
  undefined1 auStack_113b [251];
  int local_1040;
  undefined1 auStack_103c [2044];
  undefined1 auStack_840 [2076];
  
  local_11e4 = 0;
  memset(acStack_11e0,0,0x4c);
  pcVar10 = _open;
  local_1230 = (int *)0x0;
  if (param_1 == (char *)0x0) {
    if (_open == (char *)0x0) {
      return 0;
    }
    if (*_open < '\x02') {
      return 0;
    }
    iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (iVar5 < 1) {
      return 0;
    }
    dlt_user_log_write_string(auStack_840,"MIMEp >> ");
    dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
    dlt_user_log_write_string
              (auStack_840," Curl cannot be performed! CURLINFO_CONTENT_TYPE - returned NULL !");
    dlt_user_log_write_finish(auStack_840);
    return 0;
  }
  if (_open == (char *)0x0) {
    sVar2 = strlen(param_1);
    pvVar3 = memmem(param_1,sVar2,"multipart/form-data",0x13);
    if (pvVar3 == (void *)0x0) goto LAB_0001fc30;
  }
  else {
    if (*_open < '\x04') {
      sVar2 = strlen(param_1);
      pvVar3 = memmem(param_1,sVar2,"multipart/form-data",0x13);
      if (pvVar3 == (void *)0x0) goto LAB_0001fc30;
    }
    else {
      iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"MIMEp >> ");
        dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
        dlt_user_log_write_string(auStack_840," Server response Content Type: [");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840,"]");
        dlt_user_log_write_finish(auStack_840);
      }
      sVar2 = strlen(param_1);
      pvVar3 = memmem(param_1,sVar2,"multipart/form-data",0x13);
      if (pvVar3 == (void *)0x0) {
        if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
           (iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4), 0 < iVar5)) {
          dlt_user_log_write_string(auStack_840,"MIMEp >> ");
          dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
          dlt_user_log_write_string(auStack_840," Server response is not of type ");
          dlt_user_log_write_string(auStack_840,"multipart/form-data");
          dlt_user_log_write_string(auStack_840," !");
          dlt_user_log_write_finish(auStack_840);
        }
LAB_0001fc30:
        uVar4 = SwlProdCopyFile(param_2,param_3,0);
        return uVar4;
      }
      pcVar10 = _open;
      if (_open == (char *)0x0) goto LAB_0001fd94;
    }
    if ('\x03' < *pcVar10) {
      iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"MIMEp >> ");
        dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
        dlt_user_log_write_string(auStack_840," received - Multipart Content Type !");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
LAB_0001fd94:
  local_1140 = 0;
  local_1040 = 0;
  iVar5 = g_regex_new("boundary=\"?(?<boundary>[A-Za-z0-9\'()_+,./:=?-]+)\"?",0,0);
  if (iVar5 == 0) {
    uVar4 = 0;
  }
  else {
    g_regex_match(iVar5,param_1,0,&local_1040);
    if (local_1040 == 0) {
      uVar4 = 0;
    }
    else {
      uVar4 = g_match_info_matches();
      uVar4 = uVar4 & 0xff;
      if (uVar4 == 1) {
        iVar6 = g_match_info_fetch_named(local_1040,"boundary");
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar8 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
          if (0 < iVar8) {
            dlt_user_log_write_string(auStack_840,"MIMEp >> ");
            dlt_user_log_write_string(auStack_840,"SWL_MIMEextractBoundary");
            dlt_user_log_write_string(auStack_840," Found boundary substring= [");
            dlt_user_log_write_string(auStack_840,iVar6);
            dlt_user_log_write_string(auStack_840,&DAT_0002e8c4);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        if (iVar6 != 0) {
          snprintf((char *)&local_11e4,0x50,"%s",iVar6);
          g_free(iVar6);
        }
        goto joined_r0x0001fe8c;
      }
    }
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar6) {
        dlt_user_log_write_string(auStack_840,"MIMEp >> ");
        dlt_user_log_write_string(auStack_840,"SWL_MIMEextractBoundary");
        dlt_user_log_write_string(auStack_840," Server response doesn\'t contain \"");
        dlt_user_log_write_string(auStack_840,"boundary=");
        dlt_user_log_write_string(auStack_840,"\" flag !");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
joined_r0x0001fe8c:
  if (local_1140 != 0) {
    g_error_free();
  }
  if (local_1040 != 0) {
    g_match_info_free();
  }
  if (iVar5 != 0) {
    g_regex_unref(iVar5);
  }
  if (uVar4 == 0) {
    if ((_open == (char *)0x0) || (*_open < '\x02')) {
      return 0;
    }
    iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (iVar5 < 1) {
      return 0;
    }
    dlt_user_log_write_string(auStack_840,"MIMEp >> ");
    dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
    dlt_user_log_write_string
              (auStack_840," Could not extract MIME boundary from server\'s ContentType response!");
    dlt_user_log_write_finish(auStack_840);
    return 0;
  }
  if (uVar4 != 1) {
    return uVar4;
  }
  local_1140 = 0x656e6f6e;
  local_113c = 0;
  memset(auStack_113b,0,0xfb);
  local_1220 = "RequestStatus";
  local_120c = "LicenseKey";
  local_1218 = 0x100;
  local_1214 = 0;
  local_1210 = '\0';
  local_1208 = 0;
  local_1204 = 0;
  local_11fc = 0;
  local_11f8 = 0;
  local_11f4 = 0;
  local_11f0 = 0;
  local_11ec = 0;
  local_11e8 = 0;
  local_1194[0] = '\0';
  local_1194[1] = '\0';
  local_1194[2] = '\0';
  local_1194[3] = '\0';
  local_121c = &local_1140;
  local_1200 = param_3;
  memset(local_1194 + 4,0,0x4e);
  snprintf(local_1194,0x52,"%s%s",&DAT_0002eb48,&local_11e4);
  local_1040 = 0;
  memset(auStack_103c,0,0x7fc);
  local_122c = 0;
  local_1228 = 0;
  local_1224 = 0;
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar5) {
      dlt_user_log_write_string(auStack_840,"MIMEp >> ");
      dlt_user_log_write_string(auStack_840,"SWL_MIMEparseFile");
      dlt_user_log_write_string(auStack_840," ...called for psMimeFilePath= [");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,&DAT_0002e8c4);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  __stream = fopen(param_2,"rb");
  if (__stream == (FILE *)0x0) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"MIMEp >> ");
        dlt_user_log_write_string(auStack_840,"SWL_MIMEparseFile");
        dlt_user_log_write_string(auStack_840," Cannot open MIME-part file: [");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_string(auStack_840,&DAT_0002e8c4);
        dlt_user_log_write_finish(auStack_840);
      }
    }
LAB_0002008c:
    uVar4 = 0;
LAB_00020090:
    local_1264 = 0;
  }
  else {
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"MIMEp >> ");
        dlt_user_log_write_string(auStack_840,"SWL_MIMEparseFile");
        dlt_user_log_write_string(auStack_840," Opened file OK! ");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    local_1224 = fread(&local_1040,1,0x800,__stream);
    if (local_1224 == 0) {
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar5) {
          dlt_user_log_write_string(auStack_840,"MIMEp >> ");
          dlt_user_log_write_string(auStack_840,"SWL_MIMEparseFile");
          dlt_user_log_write_string(auStack_840," Cannot read from file - could be empty! ");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_0002008c;
    }
    uVar4 = FUN_0001f4fc(__stream,&local_1040,&local_1224,local_1194,0);
    if (uVar4 != 1) goto LAB_00020090;
    local_1264 = g_regex_new("Content-Disposition.* name=\"?(?<name>[A-Za-z0-9_]+)\"?.*\r\n",2,0,
                             &local_122c);
    if (local_1264 == 0) {
      uVar4 = 0;
    }
    else {
      sVar2 = 0;
      do {
        g_regex_match(local_1264,&local_1040,0,&local_1228);
        if ((local_1228 == 0) || (cVar1 = g_match_info_matches(), cVar1 != '\x01')) {
          if ((_open != (char *)0x0) && ('\x03' < *_open)) {
            iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
            if (0 < iVar5) {
              dlt_user_log_write_string(auStack_840,"MIMEp >> ");
              dlt_user_log_write_string(auStack_840,"SWL_MIMEparseFile");
              dlt_user_log_write_string
                        (auStack_840,
                         " Content-Disposition regex not matched at all! Ignore this MIME part! ");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          uVar4 = FUN_0001f4fc(__stream,&local_1040,&local_1224,local_1194,0);
          pcVar10 = (char *)0x0;
          if (uVar4 == 1) goto LAB_00020a40;
        }
        else {
          if ((_open != (char *)0x0) && ('\x03' < *_open)) {
            iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
            if (0 < iVar5) {
              dlt_user_log_write_string(auStack_840,"MIMEp >> ");
              dlt_user_log_write_string(auStack_840,"SWL_MIMEparseFile");
              dlt_user_log_write_string(auStack_840," Found \"Content-Disposition\" substring!");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          pcVar10 = (char *)g_match_info_fetch_named(local_1228,"name");
          if (pcVar10 == (char *)0x0) {
            if ((_open != (char *)0x0) && ('\x03' < *_open)) {
              iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
              if (0 < iVar5) {
                dlt_user_log_write_string(auStack_840,"MIMEp >> ");
                dlt_user_log_write_string(auStack_840,"SWL_MIMEparseFile");
                dlt_user_log_write_string(auStack_840," Content-Disposition name NOT Found !");
                dlt_user_log_write_finish(auStack_840);
              }
            }
          }
          else {
            if ((_open != (char *)0x0) && ('\x03' < *_open)) {
              iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
              if (0 < iVar5) {
                dlt_user_log_write_string(auStack_840,"MIMEp >> ");
                dlt_user_log_write_string(auStack_840,"SWL_MIMEparseFile");
                dlt_user_log_write_string(auStack_840," Content-Disposition name= [");
                dlt_user_log_write_string(auStack_840,pcVar10);
                dlt_user_log_write_string(auStack_840,"]");
                dlt_user_log_write_finish(auStack_840);
              }
            }
            sVar2 = strlen(pcVar10);
          }
LAB_00020a40:
          iVar5 = 0;
          uVar4 = FUN_0001f4fc(__stream,&local_1040,&local_1224,&DAT_0002eca8,0);
          if (uVar4 == 1) {
            if ((sVar2 != 0) && (local_1220 != (char *)0x0)) {
              ppcVar9 = &local_1220;
              do {
                if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
                   (iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,4), 0 < iVar6)) {
                  dlt_user_log_write_string(auStack_840,"MIMEp >> ");
                  dlt_user_log_write_string(auStack_840,"searchMIMEpartForName");
                  dlt_user_log_write_string(auStack_840," --1 MIMEpartIndex = ");
                  dlt_user_log_write_int(auStack_840,iVar5);
                  dlt_user_log_write_finish(auStack_840);
                }
                if ((pcVar10 != (char *)0x0) &&
                   (iVar6 = strncmp(pcVar10,*ppcVar9,sVar2), iVar6 == 0)) {
                  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                    iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                    if (0 < iVar6) {
                      dlt_user_log_write_string(auStack_840,"MIMEp >> ");
                      dlt_user_log_write_string(auStack_840,"searchMIMEpartForName");
                      dlt_user_log_write_string
                                (auStack_840," -- Found MIME part name inside part #nr ");
                      dlt_user_log_write_int(auStack_840,iVar5);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  goto LAB_00020d5c;
                }
                ppcVar9 = ppcVar9 + 5;
                iVar5 = iVar5 + 1;
              } while (*ppcVar9 != (char *)0x0);
            }
            ppcVar9 = (char **)0x0;
LAB_00020d5c:
            uVar4 = FUN_0001f4fc(__stream,&local_1040,&local_1224,local_1194,ppcVar9);
          }
        }
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
          if (0 < iVar5) {
            dlt_user_log_write_string(auStack_840,"MIMEp >> ");
            dlt_user_log_write_string(auStack_840,"SWL_MIMEparseFile");
            dlt_user_log_write_string
                      (auStack_840,"^^^^^^^^^^^^^^ finished MIME PART ^^^^^^^^^^^^^^^ ");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        if (pcVar10 != (char *)0x0) {
          g_free(pcVar10);
        }
        if (local_1228 != 0) {
          g_match_info_free();
          local_1228 = 0;
        }
        iVar5 = memcmp(&DAT_0002eb48,&local_1040,2);
        if (iVar5 == 0) {
          if ((_open != (char *)0x0) && ('\x03' < *_open)) {
            iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
            if (0 < iVar5) {
              dlt_user_log_write_string(auStack_840,"MIMEp >> ");
              dlt_user_log_write_string(auStack_840,"checkEOF_MIMEfile");
              dlt_user_log_write_string(auStack_840," -- EOF found! ");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          break;
        }
      } while (uVar4 == 1);
    }
  }
  if (local_122c != 0) {
    g_error_free();
    local_122c = 0;
  }
  if (local_1264 != 0) {
    g_regex_unref(local_1264);
  }
  if (__stream != (FILE *)0x0) {
    fclose(__stream);
  }
  if (uVar4 == 0) {
    if (_open == (char *)0x0) {
      return 0;
    }
    if (*_open < '\x02') {
      return 0;
    }
    iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (iVar5 < 1) {
      return 0;
    }
    dlt_user_log_write_string(auStack_840,"MIMEp >> ");
    dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
    dlt_user_log_write_string(auStack_840," Parsing of MIME file - failed!");
    dlt_user_log_write_finish(auStack_840);
    return 0;
  }
  if (_open != (char *)0x0) {
    if ('\x03' < *_open) {
      iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"MIMEp >> ");
        dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
        dlt_user_log_write_string(auStack_840," MIME parser - LicenseKey part parsing status = ");
        dlt_user_log_write_bool(auStack_840,local_11fc);
        dlt_user_log_write_string(auStack_840," !");
        dlt_user_log_write_finish(auStack_840);
      }
      if (_open == (char *)0x0) goto LAB_000202cc;
      if ('\x03' < *_open) {
        iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
        if (0 < iVar5) {
          dlt_user_log_write_string(auStack_840,"MIMEp >> ");
          dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
          dlt_user_log_write_string
                    (auStack_840," MIME parser - RequestStatus part parsing status = ");
          dlt_user_log_write_bool(auStack_840,local_1210);
          dlt_user_log_write_string(auStack_840," !");
          dlt_user_log_write_finish(auStack_840);
        }
        if (_open == (char *)0x0) goto LAB_000202cc;
      }
    }
    if ('\x03' < *_open) {
      iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"MIMEp >> ");
        dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
        dlt_user_log_write_string(auStack_840," Response from server: RequestStatus value = [");
        dlt_user_log_write_string(auStack_840,&local_1140);
        dlt_user_log_write_string(auStack_840,&DAT_0002edf0);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
LAB_000202cc:
  if (local_1210 != '\0') {
    uVar7 = strtol((char *)&local_1140,(char **)&local_1230,10);
    if (local_1230 == &local_1140) {
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar5) {
          dlt_user_log_write_string(auStack_840,"MIMEp >> ");
          dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
          dlt_user_log_write_string(auStack_840," Error converting RequestStatus to long !");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      if (4 < uVar7) {
        if ((_open != (char *)0x0) && ('\x02' < *_open)) {
          iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
          if (0 < iVar5) {
            dlt_user_log_write_string(auStack_840,"MIMEp >> ");
            dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
            dlt_user_log_write_string
                      (auStack_840," RequestStatus Description not available for this value! ");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_000202d8;
      }
      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
        iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
        if (0 < iVar5) {
          dlt_user_log_write_string(auStack_840,"MIMEp >> ");
          dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
          dlt_user_log_write_string(auStack_840," RequestStatus Description: ");
          dlt_user_log_write_string(auStack_840,(&swl_RequestStatusDescription)[uVar7]);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    if ((local_1210 != '\0') && (uVar7 == 0)) {
      return uVar4;
    }
  }
LAB_000202d8:
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar5 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar5) {
      dlt_user_log_write_string(auStack_840,"MIMEp >> ");
      dlt_user_log_write_string(auStack_840,"SWLProcessMIMESrvResponse");
      dlt_user_log_write_string(auStack_840," RequestStaus != OK - delete parsed license file ");
      dlt_user_log_write_string(auStack_840,param_3);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  sfi_RemoveFile(param_3);
  return 0;
}



//==== FUN_0002106c @ 0002106c size=880

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_0002106c(undefined4 param_1,char *param_2,undefined4 param_3)

{
  int iVar1;
  int iVar2;
  char *__s1;
  size_t __n;
  char acStack_e40 [772];
  char acStack_b3c [772];
  undefined1 auStack_838 [2072];
  
  memset(acStack_e40,0,0x301);
  memset(acStack_b3c,0,0x301);
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_838,"SwlProdDecryptVerify");
      dlt_user_log_write_string(auStack_838,": ");
      dlt_user_log_write_string(auStack_838,"...called for: ");
      dlt_user_log_write_string(auStack_838,param_1);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  iVar1 = dlsDecryptVerify(param_1,param_2,0x300,param_3,0,0);
  if (iVar1 == 0) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_838,"SwlProdDecryptVerify");
        dlt_user_log_write_string(auStack_838,": ");
        dlt_user_log_write_string(auStack_838," failed to decrypt file: ");
        dlt_user_log_write_string(auStack_838,param_1);
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else if (iVar1 == 1) {
    snprintf(acStack_e40,0x300,"%s",param_2);
    snprintf(acStack_b3c,0x300,".%s_",&DAT_0002f274);
    __s1 = strrchr(param_2,0x2e);
    if (__s1 != (char *)0x0) {
      __n = strlen(acStack_b3c);
      iVar2 = strncmp(__s1,acStack_b3c,__n);
      if (iVar2 == 0) {
        *__s1 = '\0';
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
            dlt_user_log_write_string(auStack_838,"SwlProdDecryptVerify");
            dlt_user_log_write_string(auStack_838,": ");
            dlt_user_log_write_string(auStack_838," Remove file extension! From [");
            dlt_user_log_write_string(auStack_838,acStack_e40);
            dlt_user_log_write_string(auStack_838,"] to [");
            dlt_user_log_write_string(auStack_838,param_2);
            dlt_user_log_write_string(auStack_838,&DAT_0002edf0);
            dlt_user_log_write_finish(auStack_838);
          }
        }
        iVar2 = rename(acStack_e40,param_2);
        if ((iVar2 != 0) && (iVar1 = 0, _open != (char *)0x0)) {
          if ('\x01' < *_open) {
            iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
              dlt_user_log_write_string(auStack_838,"SwlProdDecryptVerify");
              dlt_user_log_write_string(auStack_838,": ");
              dlt_user_log_write_string(auStack_838,"Fail to rename with the original item name!");
              dlt_user_log_write_finish(auStack_838);
            }
          }
          iVar1 = 0;
        }
      }
    }
  }
  return iVar1;
}



//==== FUN_00021438 @ 00021438 size=628

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_00021438(undefined4 param_1,char *param_2)

{
  int iVar1;
  int iVar2;
  char *__s;
  char *pcVar3;
  byte *pbVar4;
  byte bStack_845;
  byte local_844 [12];
  undefined1 auStack_838 [2076];
  
  iVar1 = pclKeyReadData(0,param_1,0,0,local_844,10);
  if (iVar1 < 1) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_838,"SwlProdReadPersKeyToUpper");
        dlt_user_log_write_string(auStack_838,": ");
        dlt_user_log_write_string(auStack_838,"Key could not be read from persistency !");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else {
    if ((uint)(iVar1 * 2) < 0x15) {
      memset(param_2,0,0x15);
      pbVar4 = &bStack_845;
      __s = param_2;
      do {
        pcVar3 = __s + 2;
        pbVar4 = pbVar4 + 1;
        sprintf(__s,"%02X",(uint)*pbVar4);
        __s = pcVar3;
      } while (pcVar3 != param_2 + iVar1 * 2);
      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_838,"SwlProdReadPersKeyToUpper");
          dlt_user_log_write_string(auStack_838,": ");
          dlt_user_log_write_string(auStack_838,"Key hex value from persistence is: ");
          dlt_user_log_write_string(auStack_838,param_2);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      return 1;
    }
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_838,"SwlProdReadPersKeyToUpper");
        dlt_user_log_write_string(auStack_838,": ");
        dlt_user_log_write_string(auStack_838,"Key value is to large:");
        dlt_user_log_write_int(auStack_838,iVar1);
        dlt_user_log_write_string(auStack_838,"bytes, and cannot fit in the local buffer.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  return 0;
}



//==== FUN_000216ec @ 000216ec size=656

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_000216ec(char *param_1)

{
  uint uVar1;
  int iVar2;
  undefined1 auStack_828 [2072];
  
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_828,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_828,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_828,"SwlProdGetTargetUniversesFlagPath");
      dlt_user_log_write_string(auStack_828,": ");
      dlt_user_log_write_string(auStack_828,"...called");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  if (param_1 == (char *)0x0) {
    if (_open != (char *)0x0) {
      if (*_open < '\x02') {
        return 0;
      }
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_828,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_828,"SwlProdGetTargetUniversesFlagPath");
        dlt_user_log_write_string(auStack_828,": ");
        dlt_user_log_write_string(auStack_828,"invalid parameter ");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    return 0;
  }
  uVar1 = snprintf(param_1,0x301,"%s%s",&DAT_0002f368,"load_all_universes.txt");
  if (uVar1 < 0x301) {
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_828,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_828,"SwlProdGetTargetUniversesFlagPath");
        dlt_user_log_write_string(auStack_828,": ");
        dlt_user_log_write_string(auStack_828,"var SWL path: ");
        dlt_user_log_write_string(auStack_828,param_1);
        dlt_user_log_write_finish(auStack_828);
      }
    }
    return 1;
  }
  if ((_open != (char *)0x0) && ('\x01' < *_open)) {
    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_828,2);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_828,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_828,"SwlProdGetTargetUniversesFlagPath");
      dlt_user_log_write_string(auStack_828,": ");
      dlt_user_log_write_string(auStack_828,"snprintf() passed buffer is too small");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  *param_1 = '\0';
  return 0;
}



//==== SwlProdGetInterfaceVersion @ 000219d0 size=180

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 SwlProdGetInterfaceVersion(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((_open == (char *)0x0) || (*_open < '\x04')) ||
     (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_820,4), iVar1 < 1)) {
    return 0x2000000;
  }
  dlt_user_log_write_string(auStack_820,"SWL:PDXT: ");
  dlt_user_log_write_string(auStack_820,"SwlProdGetInterfaceVersion");
  dlt_user_log_write_string(auStack_820,": ");
  dlt_user_log_write_string(auStack_820,"...called");
  dlt_user_log_write_finish(auStack_820);
  return 0x2000000;
}



//==== SwlProdValidateMedia @ 00021a9c size=11880

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint SwlProdValidateMedia(char *param_1)

{
  uint uVar1;
  uint uVar2;
  int iVar3;
  FILE *pFVar4;
  FILE *__stream;
  char *pcVar5;
  uint uVar6;
  size_t __maxlen;
  size_t sVar7;
  __int32_t **pp_Var8;
  char *pcVar9;
  char *pcVar10;
  undefined *puVar11;
  undefined1 *puVar12;
  char **ppcVar13;
  undefined1 *puVar14;
  int iVar15;
  char cVar16;
  bool bVar17;
  bool bVar18;
  char *local_2d1c;
  uint local_2d10;
  int local_2d00;
  undefined4 local_2ce4;
  undefined1 auStack_2ce0 [24];
  stat sStack_2cc8;
  char acStack_2c6c [512];
  undefined1 auStack_2a6c [512];
  undefined1 local_286c [4];
  undefined1 auStack_2868 [508];
  char acStack_266c [772];
  char acStack_2368 [772];
  char acStack_2064 [60];
  undefined1 auStack_2028 [712];
  undefined1 auStack_1d60 [772];
  char local_1a5c [772];
  char local_1758 [772];
  byte abStack_1454 [772];
  stat asStack_1150 [3];
  undefined1 auStack_1028 [480];
  char local_e48 [772];
  char local_b44 [772];
  char *local_840;
  undefined1 *local_83c;
  byte *local_838;
  stat *local_834;
  char *local_830;
  char *local_82c;
  
  pcVar9 = acStack_2368;
  memset(acStack_266c,0,0x301);
  puVar12 = auStack_2028;
  memset(pcVar9,0,0x301);
  puVar14 = auStack_1028;
  memset(acStack_2064,0,0x301);
  memset(auStack_1d60,0,0x301);
  local_2ce4 = 0;
  sfi_HelperInit();
  puVar11 = &SwlCtx;
  if (param_1 == (char *)0x0) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
        dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
        dlt_user_log_write_string(&local_840,": ");
        dlt_user_log_write_string(&local_840,"mediaPath -> NULL");
        dlt_user_log_write_finish(&local_840);
      }
    }
LAB_00021c18:
    local_2d10 = 0;
    pcVar9 = _open;
  }
  else {
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
        dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
        dlt_user_log_write_string(&local_840,": ");
        dlt_user_log_write_string(&local_840,"...called for mediaPath=");
        dlt_user_log_write_string(&local_840,param_1);
        dlt_user_log_write_finish(&local_840);
      }
    }
    uVar2 = snprintf(acStack_2064,0x301,"%s/%s",param_1,"Certificates/");
    if (0x2ff < uVar2) {
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
          dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
          dlt_user_log_write_string(&local_840,": ");
          dlt_user_log_write_string(&local_840," snprintf fails! pszMediaCertificatesPath:");
          dlt_user_log_write_string(&local_840,acStack_2064);
          dlt_user_log_write_finish(&local_840);
        }
      }
      goto LAB_00021c18;
    }
    uVar2 = snprintf(acStack_266c,0x301,"%s/%s",param_1,"MediaHeader/MediaVersion.ini");
    if (0x2ff < uVar2) {
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
          dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
          dlt_user_log_write_string(&local_840,": ");
          pcVar9 = " snprintf fails! pszMediaVersionPath:";
LAB_00021e94:
          dlt_user_log_write_string(&local_840,pcVar9);
          dlt_user_log_write_string(&local_840,acStack_266c);
          dlt_user_log_write_finish(&local_840);
        }
      }
      goto LAB_00021c18;
    }
    iVar3 = __xstat(3,acStack_266c,&sStack_2cc8);
    if (iVar3 == -1) {
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
        if (0 < iVar3) {
          dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
          dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
          dlt_user_log_write_string(&local_840,": ");
          pcVar9 = "Invalid SWL Media: Media header not found:";
          goto LAB_00021e94;
        }
      }
      goto LAB_00021c18;
    }
    local_2d10 = dlsGetCodeSigningCertAndCA
                           (acStack_266c,acStack_2064,&local_2ce4,auStack_1d60,0x301);
    if (local_2d10 == 1) {
      dlsImportCRL(acStack_2064,local_2ce4);
      if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
         (iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4), 0 < iVar3)) {
        dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
        dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
        dlt_user_log_write_string(&local_840,": ");
        dlt_user_log_write_string(&local_840,"Verify signature for MediaVersion.ini!");
        dlt_user_log_write_finish(&local_840);
      }
      iVar3 = secInit();
      if (iVar3 == 1) {
        iVar3 = secVerifySignature(acStack_266c,0,auStack_1d60,acStack_2064,pcVar9,0x301,0x2000);
        SwlProdPrintOnUART("MediaHeader verification status = %d",iVar3 == 1);
        if (iVar3 == 1) {
          pcVar10 = local_e48;
          memset(pcVar10,0,0x301);
          memset(local_b44,0,0x301);
          if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
             (iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4), 0 < iVar3)) {
            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
            dlt_user_log_write_string(&local_840,"SwlProdOpenIniFile");
            dlt_user_log_write_string(&local_840,": ");
            dlt_user_log_write_string(&local_840,"... called");
            dlt_user_log_write_finish(&local_840);
          }
          builtin_strncpy(local_b44,"/tmp/tmpIniFileXXXXXX",0x16);
          iVar3 = mkstemp(local_b44);
          if (iVar3 == -1) {
            if (((_open != (char *)0x0) && ('\x01' < *_open)) &&
               (iVar15 = dlt_user_log_write_start(&SwlCtx,&local_840,2), 0 < iVar15)) {
              dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
              dlt_user_log_write_string(&local_840,"SwlProdOpenIniFile");
              dlt_user_log_write_string(&local_840,": ");
              dlt_user_log_write_string(&local_840,"Couldn\'t open temporary file");
              dlt_user_log_write_finish(&local_840);
            }
LAB_00023410:
            local_2d00 = 0;
          }
          else {
            pFVar4 = fdopen(iVar3,"w");
            if (pFVar4 == (FILE *)0x0) {
              if (((_open != (char *)0x0) && ('\x01' < *_open)) &&
                 (iVar15 = dlt_user_log_write_start(&SwlCtx,&local_840,2), 0 < iVar15)) {
                dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                dlt_user_log_write_string(&local_840,"SwlProdOpenIniFile");
                dlt_user_log_write_string(&local_840,": ");
                dlt_user_log_write_string(&local_840,"Couldn\'t open temporary FILE *");
                dlt_user_log_write_finish(&local_840);
              }
              goto LAB_00023410;
            }
            __stream = fopen(pcVar9,"r");
            if (__stream == (FILE *)0x0) {
              if (((_open != (char *)0x0) && ('\x01' < *_open)) &&
                 (iVar15 = dlt_user_log_write_start(&SwlCtx,&local_840,2), 0 < iVar15)) {
                dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                dlt_user_log_write_string(&local_840,"SwlProdOpenIniFile");
                dlt_user_log_write_string(&local_840,": ");
                dlt_user_log_write_string(&local_840,"Couldn\'t open file ");
                dlt_user_log_write_string(&local_840,pcVar9);
                dlt_user_log_write_finish(&local_840);
              }
              if (pFVar4 == (FILE *)0x0) goto LAB_00023410;
              bVar17 = false;
            }
            else {
              while (pcVar5 = fgets(pcVar10,0x301,__stream), pcVar5 != (char *)0x0) {
                if (local_e48[0] == '\t' || local_e48[0] == ' ') {
                  iVar15 = 0;
                  do {
                    iVar15 = iVar15 + 1;
                    cVar16 = pcVar10[iVar15];
                  } while (cVar16 == ' ' || cVar16 == '\t');
                }
                else {
                  iVar15 = 0;
                  cVar16 = local_e48[0];
                }
                if (cVar16 == ';') {
                  local_e48[iVar15] = '#';
                }
                fputs(pcVar10 + iVar15,pFVar4);
              }
              bVar17 = true;
              fclose(__stream);
            }
            fclose(pFVar4);
            if (!bVar17) goto LAB_00023410;
            local_2d00 = sfi_OpenCnfFile(local_b44);
            if (local_2d00 == 0) {
              if ((_open == (char *)0x0) || (*_open < '\x02')) goto LAB_00023410;
              iVar15 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
              if (0 < iVar15) {
                dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                dlt_user_log_write_string(&local_840,"SwlProdOpenIniFile");
                dlt_user_log_write_string(&local_840,": ");
                dlt_user_log_write_string(&local_840,"Couldn\'t open: ");
                dlt_user_log_write_string(&local_840,local_b44);
                dlt_user_log_write_finish(&local_840);
              }
            }
          }
          if (iVar3 != -1) {
            remove(local_b44);
          }
          if (local_2d00 == 0) {
            if ((_open != (char *)0x0) && ('\x01' < *_open)) {
              iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
              if (0 < iVar3) {
                dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                dlt_user_log_write_string(&local_840,"SwlProdProcessMediaIni");
                dlt_user_log_write_string(&local_840,": ");
                dlt_user_log_write_string(&local_840,"Media header is not a .ini file:");
                dlt_user_log_write_string(&local_840,pcVar9);
                dlt_user_log_write_finish(&local_840);
              }
            }
          }
          else {
            memset(local_b44,0,0x301);
            memset(pcVar10,0,0x81);
            iVar3 = sfi_GetCnfTagValue(local_2d00,"MediaHeader","HashListChecksum",pcVar10,0x81);
            if (iVar3 == 0) {
              if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
                if (0 < iVar3) {
                  dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                  dlt_user_log_write_string(&local_840,"SwlProdVerifyHash");
                  dlt_user_log_write_string(&local_840,": ");
                  dlt_user_log_write_string
                            (&local_840,"Hash List checksum not found in MediaVersion.ini");
                  dlt_user_log_write_finish(&local_840);
                }
              }
              goto LAB_00022e18;
            }
            if ((_open != (char *)0x0) && ('\x03' < *_open)) {
              iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4);
              if (0 < iVar3) {
                dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                dlt_user_log_write_string(&local_840,"SwlProdVerifyHash");
                dlt_user_log_write_string(&local_840,": ");
                dlt_user_log_write_string
                          (&local_840,"Hash List checksum found in MediaVersion.ini: ");
                dlt_user_log_write_string(&local_840,pcVar10);
                dlt_user_log_write_finish(&local_840);
              }
            }
            uVar2 = snprintf(local_b44,0x301,"%s/%s",param_1,"HashList.ini");
            if (uVar2 < 0x300) {
              local_2d10 = dlsComputeFileHash(local_b44,asStack_1150,0x81);
              if (local_2d10 == 0) goto LAB_00022f14;
              iVar3 = strncasecmp(pcVar10,(char *)asStack_1150,0x80);
              if (iVar3 != 0) {
                if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                  iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
                  if (iVar3 < 1) goto LAB_00022e18;
                  dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                  dlt_user_log_write_string(&local_840,"SwlProdVerifyHash");
                  dlt_user_log_write_string(&local_840,": ");
                  pcVar10 = "Checksum for HashList.ini does not match:";
                  goto LAB_00022f8c;
                }
                goto LAB_00022e18;
              }
              SwlProdPrintOnUART("hash validation=%d",local_2d10);
              if (local_2d10 == 1) {
                iVar3 = sfi_GetCnfTagValue(local_2d00,"MediaHeader","MediaVersion",&DAT_0003a8f8,
                                           0x81);
                if (iVar3 == 1) {
                  if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
                     (iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4), 0 < iVar3)) {
                    dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                    dlt_user_log_write_string(&local_840,"SwlProdProcessMediaIni");
                    dlt_user_log_write_string(&local_840,": ");
                    dlt_user_log_write_string
                              (&local_840,"Media Version Key found in MediaVersion.ini: ");
                    dlt_user_log_write_string(&local_840,&DAT_0003a8f8);
                    dlt_user_log_write_finish(&local_840);
                  }
                }
                else {
                  DAT_0003a8f8 = '\0';
                  if (((_open != (char *)0x0) && ('\x02' < *_open)) &&
                     (iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,3), 0 < iVar3)) {
                    dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                    dlt_user_log_write_string(&local_840,"SwlProdProcessMediaIni");
                    dlt_user_log_write_string(&local_840,": ");
                    dlt_user_log_write_string
                              (&local_840,"MediaVersion not found in media header file:");
                    dlt_user_log_write_string(&local_840,pcVar9);
                    dlt_user_log_write_finish(&local_840);
                  }
                }
                iVar3 = SwlProdEncKeyLookup(param_1,&DAT_0003a8f8);
                if (iVar3 == 0) {
                  memset(acStack_2c6c,0,0x200);
                  memset(local_1a5c,0,0x301);
                  memset(local_1758,0,0x301);
                  uVar2 = sfi_GetCnfTagValue(local_2d00,"MediaHeader","LocalEncryptionKeyLocation",
                                             local_1a5c,0x301);
                  uVar6 = sfi_GetCnfTagValue(local_2d00,"MediaHeader","ServerEncryptionKeyURL",
                                             local_1758,0x301);
                  local_2d10 = 0;
                  if (((uVar6 | uVar2) & 0xff) == 0) {
                    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                      iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4);
                      if (0 < iVar3) {
                        dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                        dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                        dlt_user_log_write_string(&local_840,": ");
                        dlt_user_log_write_string
                                  (&local_840,
                                   "License location tags NOT defined in MediaVersion.ini! No SWE should be encrypted! Continue SWL flow."
                                  );
                        dlt_user_log_write_finish(&local_840);
                      }
                    }
                    local_2d10 = 1;
                  }
                  uVar1 = (uint)(uVar2 == 1);
                  bVar17 = uVar6 == 1;
                  if ((uVar2 == 1 && bVar17) && (local_1758[0] == '\0' && local_1a5c[0] == '\0')) {
                    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                      iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4);
                      if (0 < iVar3) {
                        dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                        dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                        dlt_user_log_write_string(&local_840,": ");
                        dlt_user_log_write_string
                                  (&local_840,
                                   "License location tags NOT set in MediaVersion.ini. No SWE should be encrypted! Continue SWL flow."
                                  );
                        dlt_user_log_write_finish(&local_840);
                      }
                    }
                    local_2d10 = 1;
                    SwlProdPrintOnUART("factory=1");
                  }
                  if ((uVar2 == 0 && bVar17) && (local_1758[0] == '\0')) {
                    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                      iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4);
                      if (0 < iVar3) {
                        dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                        dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                        dlt_user_log_write_string(&local_840,": ");
                        dlt_user_log_write_string
                                  (&local_840,
                                   "Only server license location tag is empty in MediaVersion.ini. No SWE should be encrypted! Continue SWL flow."
                                  );
                        dlt_user_log_write_finish(&local_840);
                      }
                    }
                    local_2d10 = 1;
                  }
                  if (uVar6 == 0) {
                    uVar2 = uVar1;
                  }
                  else {
                    uVar2 = 0;
                  }
                  if ((uVar2 == 0) || (local_1a5c[0] != '\0')) {
                    if (((local_2d10 ^ 1) & uVar1) != 0) {
                      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                        iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4);
                        if (0 < iVar3) {
                          dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                          dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                          dlt_user_log_write_string(&local_840,": ");
                          dlt_user_log_write_string
                                    (&local_840,
                                     "Encryption Key Location on USB found in MediaVersion.ini: ");
                          dlt_user_log_write_string(&local_840,local_1a5c);
                          dlt_user_log_write_finish(&local_840);
                        }
                      }
                      memset(abStack_1454,0,0x15);
                      memset(pcVar10,0,0x200);
                      memset(local_b44,0,0x200);
                      seclCtx_Init();
                      local_2d10 = seclGetSOC_UIN(abStack_1454,0x15);
                      seclCtx_Deinit();
                      __maxlen = strlen(param_1);
                      sVar7 = snprintf(local_b44,__maxlen,"%s",param_1);
                      if (((__maxlen != sVar7) && (_open != (char *)0x0)) && ('\x02' < *_open)) {
                        iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,3);
                        if (0 < iVar3) {
                          dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                          dlt_user_log_write_string(&local_840,"SwlProdGetMountPoint");
                          dlt_user_log_write_string(&local_840,": ");
                          dlt_user_log_write_string(&local_840," Copied from media path : ");
                          dlt_user_log_write_int(&local_840,sVar7);
                          dlt_user_log_write_string(&local_840," characters from ");
                          dlt_user_log_write_int(&local_840,__maxlen);
                          dlt_user_log_write_finish(&local_840);
                        }
                      }
                      pcVar5 = strstr(local_b44,"/SWL");
                      if (((pcVar5 != (char *)0x0) && (pcVar5[4] == '/' || pcVar5[4] == '\0')) &&
                         ((*pcVar5 = '\0', _open != (char *)0x0 && ('\x04' < *_open)))) {
                        iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,5);
                        if (0 < iVar3) {
                          dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                          dlt_user_log_write_string(&local_840,"SwlProdGetMountPoint");
                          dlt_user_log_write_string(&local_840,": ");
                          dlt_user_log_write_string(&local_840," USB mount point=[");
                          dlt_user_log_write_string(&local_840,local_b44);
                          dlt_user_log_write_string(&local_840,"] extracted from mediaPath=[ ");
                          dlt_user_log_write_string(&local_840,param_1);
                          dlt_user_log_write_string(&local_840,&DAT_0002f9c8);
                          dlt_user_log_write_finish(&local_840);
                        }
                      }
                      if (local_2d10 == 1) {
                        local_2d10 = SwlProdStrReplace(local_1a5c,"$(MEDIAROOT)",local_b44,
                                                       acStack_2c6c,0x200);
                        if ((local_2d10 == 1) &&
                           (local_2d10 = SwlProdStrReplace(acStack_2c6c,"$(mediaVersion)",
                                                           &DAT_0003a8f8,pcVar10,0x200),
                           local_2d10 == 1)) {
                          FUN_00015dd8(abStack_1454,abStack_1454);
                          local_2d10 = SwlProdStrReplace(pcVar10,"$(uin)",abStack_1454,acStack_2c6c,
                                                         0x200);
                          if (local_2d10 == 1) {
                            memset(asStack_1150,0,0x58);
                            iVar3 = __lxstat(3,acStack_2c6c,asStack_1150);
                            if (iVar3 == 0) {
                              bVar18 = (asStack_1150[0].st_mode & 0xf000) == 0x8000;
                              SwlProdPrintOnUART("localLicense (file:%s) found = %d",acStack_2c6c,
                                                 bVar18);
LAB_00024550:
                              if (bVar18) goto LAB_0002387c;
                            }
                            else {
                              memset(&local_840,0,0x200);
                              snprintf((char *)&local_840,0x200,"%s",acStack_2c6c);
                              pcVar5 = dirname((char *)&local_840);
                              iVar3 = __lxstat(3,pcVar5,asStack_1150);
                              if (iVar3 == 0) {
                                bVar18 = (asStack_1150[0].st_mode & 0xf000) == 0x4000;
                                SwlProdPrintOnUART("localLicense (folder:%s) found = %d",pcVar5,
                                                   bVar18);
                                SwlProdPrintOnUART("localLicense (file:%s) found = %d",acStack_2c6c,
                                                   0);
                                if (bVar18) {
                                  iVar3 = 0;
                                  do {
                                    uVar2 = (uint)abStack_1454[iVar3];
                                    if (uVar2 == 0) break;
                                    if (uVar2 - 0x41 < 0x1a) {
                                      pp_Var8 = __ctype_tolower_loc();
                                      abStack_1454[iVar3] = (byte)(*pp_Var8)[uVar2];
                                    }
                                    iVar3 = iVar3 + 1;
                                  } while (iVar3 != 0x15);
                                  abStack_1454[iVar3] = 0;
                                  SwlProdStrReplace(pcVar10,"$(uin)",abStack_1454,acStack_2c6c,0x200
                                                   );
                                  iVar3 = __lxstat(3,acStack_2c6c,asStack_1150);
                                  bVar18 = iVar3 == 0 &&
                                           (asStack_1150[0].st_mode & 0xf000) == 0x8000;
                                  SwlProdPrintOnUART("localLicense2 (file:%s) found = %d",
                                                     acStack_2c6c,bVar18);
                                  goto LAB_00024550;
                                }
                              }
                              else {
                                SwlProdPrintOnUART("localLicense (folder:%s) found = %d",pcVar5,0);
                                SwlProdPrintOnUART("localLicense (file:%s) found = %d",acStack_2c6c,
                                                   0);
                              }
                            }
                            if (_open == (char *)0x0) {
                              local_2d10 = 0;
                            }
                            else {
                              if ('\x02' < *_open) {
                                iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,3);
                                if (0 < iVar3) {
                                  dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                                  dlt_user_log_write_string(&local_840,"SwlProdGetEncKeyLocalPath");
                                  dlt_user_log_write_string(&local_840,": ");
                                  dlt_user_log_write_string
                                            (&local_840,"License Key not found locally:");
                                  dlt_user_log_write_string(&local_840,acStack_2c6c);
                                  dlt_user_log_write_finish(&local_840);
                                }
                              }
                              local_2d10 = 0;
                            }
                          }
                        }
                      }
                      else if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                        iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
                        if (0 < iVar3) {
                          dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                          dlt_user_log_write_string(&local_840,"SwlProdGetEncKeyLocalPath");
                          dlt_user_log_write_string(&local_840,": ");
                          dlt_user_log_write_string(&local_840," Cannot get target UIN: ");
                          dlt_user_log_write_string(&local_840,abStack_1454);
                          dlt_user_log_write_finish(&local_840);
                        }
                      }
LAB_0002387c:
                      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                        iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4);
                        if (0 < iVar3) {
                          dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                          dlt_user_log_write_string(&local_840,"SwlProdGetEncKeyLocalPath");
                          dlt_user_log_write_string(&local_840,": ");
                          dlt_user_log_write_string(&local_840,"license path: ");
                          dlt_user_log_write_string(&local_840,acStack_2c6c);
                          dlt_user_log_write_finish(&local_840);
                        }
                      }
                      if (local_2d10 == 1) {
                        local_2d10 = entry(acStack_2c6c);
                      }
                    }
                    if (local_2d10 == 0 && bVar17) {
                      memset(puVar14 + -0x42c,0,0x301);
                      memset(puVar14 + -0x128,0,0x301);
                      memset(pcVar10,0,0x301);
                      memset(local_b44,0,0x301);
                      if ((*(char **)(puVar11 + 8) != (char *)0x0) &&
                         ('\x03' < **(char **)(puVar11 + 8))) {
                        iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
                        if (0 < iVar3) {
                          dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                          dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                          dlt_user_log_write_string(&local_840,": ");
                          dlt_user_log_write_string
                                    (&local_840,"Encryption Key URL found in MediaVersion.ini: ");
                          dlt_user_log_write_string(&local_840,local_1758);
                          dlt_user_log_write_finish(&local_840);
                        }
                      }
                      memset(puVar12 + -0xcb8,0,0x15);
                      memset(auStack_2a6c,0,0x200);
                      *(undefined4 *)(puVar12 + -0x844) = 0;
                      memset(auStack_2868,0,0x1fc);
                      seclCtx_Init();
                      local_2d10 = seclGetSOC_UIN(auStack_2ce0,0x15);
                      seclCtx_Deinit();
                      uVar2 = pclKeyReadData(0,"ERG_OVIP_TSM_CONFIG_PARAM_ATT_OTA_URL",0,0,
                                             local_286c,0x200);
                      pcVar5 = *(char **)(puVar11 + 8);
                      if ((int)uVar2 < 1) {
                        if ((pcVar5 != (char *)0x0) && ('\x02' < *pcVar5)) {
                          iVar3 = dlt_user_log_write_start(puVar11,&local_840,3);
                          if (0 < iVar3) {
                            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                            dlt_user_log_write_string(&local_840,"SwlProdGetEncKeyServerURL");
                            dlt_user_log_write_string(&local_840,": ");
                            dlt_user_log_write_string
                                      (&local_840," ATT_OTA_URL cannot be read from persistency! ");
                            dlt_user_log_write_finish(&local_840);
                          }
                        }
                        local_2d10 = 0;
LAB_00023a04:
                        if ((*(char **)(puVar11 + 8) != (char *)0x0) &&
                           ('\x01' < **(char **)(puVar11 + 8))) {
                          iVar3 = dlt_user_log_write_start(puVar11,&local_840,2);
                          if (0 < iVar3) {
                            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                            dlt_user_log_write_string(&local_840,"SwlProdGetEncKeyServerURL");
                            dlt_user_log_write_string(&local_840,": ");
                            dlt_user_log_write_string(&local_840," Cannot get target UIN: ");
                            dlt_user_log_write_string(&local_840,auStack_2ce0);
                            dlt_user_log_write_finish(&local_840);
                          }
                        }
LAB_00023a94:
                        iVar3 = dlsGetParamsFromOpenSSLConfig(0,abStack_1454,0x301);
                        if (iVar3 == 0) {
LAB_00023ae8:
                          local_2d10 = 0;
                        }
LAB_00023ab0:
                        if (DAT_0003a8f8 != '\0') goto LAB_00022e2c;
                      }
                      else {
                        if ((pcVar5 != (char *)0x0) && ('\x04' < *pcVar5)) {
                          iVar3 = dlt_user_log_write_start(puVar11,&local_840,5);
                          if (0 < iVar3) {
                            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                            dlt_user_log_write_string(&local_840,"SwlProdGetEncKeyServerURL");
                            dlt_user_log_write_string(&local_840,": ");
                            dlt_user_log_write_string
                                      (&local_840," ATT_OTA_URL read from persistency =[");
                            dlt_user_log_write_raw(&local_840,local_286c,uVar2 & 0xffff);
                            dlt_user_log_write_string(&local_840,&DAT_0002edf0);
                            dlt_user_log_write_finish(&local_840);
                          }
                        }
                        if (local_2d10 != 1) goto LAB_00023a04;
                        local_2d10 = SwlProdStrReplace(local_1758,"$(ATT_OTA_URL)",local_286c,
                                                       auStack_2a6c,0x200);
                        if ((local_2d10 != 1) ||
                           (local_2d10 = SwlProdStrReplace(auStack_2a6c,"$(mediaVersion)",
                                                           &DAT_0003a8f8,auStack_2a6c,0x200),
                           local_2d10 != 1)) goto LAB_00023a94;
                        FUN_00015dd8(auStack_2ce0,auStack_2ce0);
                        local_2d10 = SwlProdStrReplace(auStack_2a6c,"$(uin)",auStack_2ce0,
                                                       auStack_2a6c,0x200);
                        if (local_2d10 != 1) goto LAB_00023a94;
                        if ((*(char **)(puVar11 + 8) != (char *)0x0) &&
                           ('\x04' < **(char **)(puVar11 + 8))) {
                          iVar3 = dlt_user_log_write_start(puVar11,&local_840,5);
                          if (0 < iVar3) {
                            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                            dlt_user_log_write_string(&local_840,"SwlProdGetEncKeyServerURL");
                            dlt_user_log_write_string(&local_840,": ");
                            dlt_user_log_write_string(&local_840," Final processed version: [");
                            dlt_user_log_write_string(&local_840,auStack_2a6c);
                            dlt_user_log_write_string(&local_840,&DAT_0002e8c4);
                            dlt_user_log_write_finish(&local_840);
                          }
                        }
                        snprintf(local_b44,0x301,"%s",auStack_2a6c);
                        iVar3 = dlsGetParamsFromOpenSSLConfig(0,abStack_1454,0x301);
                        if (iVar3 == 0) goto LAB_00023ae8;
                        if ((*(char **)(puVar11 + 8) != (char *)0x0) &&
                           ('\x03' < **(char **)(puVar11 + 8))) {
                          iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
                          if (0 < iVar3) {
                            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                            dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                            dlt_user_log_write_string(&local_840,": ");
                            dlt_user_log_write_string
                                      (&local_840,"Successfully got OVIP Private Key file!");
                            dlt_user_log_write_finish(&local_840);
                          }
                        }
                        local_2d10 = dlsGetParamsFromOpenSSLConfig(1,asStack_1150,0x301);
                        if (local_2d10 != 1) goto LAB_00023ab0;
                        if ((*(char **)(puVar11 + 8) != (char *)0x0) &&
                           ('\x03' < **(char **)(puVar11 + 8))) {
                          iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
                          if (0 < iVar3) {
                            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                            dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                            dlt_user_log_write_string(&local_840,": ");
                            dlt_user_log_write_string(&local_840,"Successfully got OVIP Cert file!")
                            ;
                            dlt_user_log_write_finish(&local_840);
                          }
                        }
                        local_2d10 = dlsGetParamsFromOpenSSLConfig(2,pcVar10,0x301);
                        pcVar5 = *(char **)(puVar11 + 8);
                        if (local_2d10 == 0) {
                          if ((pcVar5 == (char *)0x0) || (*pcVar5 < '\x03')) goto LAB_00023ae8;
                          iVar3 = dlt_user_log_write_start(puVar11,&local_840,3);
                          if (0 < iVar3) {
                            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                            dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                            dlt_user_log_write_string(&local_840,": ");
                            dlt_user_log_write_string(&local_840,"Cannot get CA Cert file!");
                            dlt_user_log_write_finish(&local_840);
                          }
                          goto LAB_00023ab0;
                        }
                        if ((pcVar5 != (char *)0x0) && ('\x03' < *pcVar5)) {
                          iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
                          if (0 < iVar3) {
                            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                            dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                            dlt_user_log_write_string(&local_840,": ");
                            dlt_user_log_write_string(&local_840,"Successfully got CA Cert file!");
                            dlt_user_log_write_finish(&local_840);
                          }
                        }
                        if (DAT_0003a8f8 != '\0') {
                          if (local_2d10 == 1) {
                            ppcVar13 = &local_840;
                            local_83c = &DAT_0003a8f8;
                            local_834 = asStack_1150;
                            local_82c = "/tmp/license.key";
                            local_840 = local_b44;
                            local_838 = abStack_1454;
                            local_830 = pcVar10;
                            SwlProdPrintOnUART("licenseServer=%s");
                            local_2d10 = SwlGetRemoteEncryptionKey
                                                   (local_840,local_83c,local_838,local_834,
                                                    local_830,local_82c);
                            if (local_2d10 == 1) {
                              local_2d10 = entry("/tmp/license.key");
                              iVar3 = remove("/tmp/license.key");
                              pcVar10 = *(char **)(puVar11 + 8);
                              if (iVar3 == -1) {
                                if (((pcVar10 != (char *)0x0) && ('\x02' < *pcVar10)) &&
                                   (iVar3 = dlt_user_log_write_start(puVar11,ppcVar13,3), 0 < iVar3)
                                   ) {
                                  dlt_user_log_write_string(ppcVar13,"SWL:PDXT: ");
                                  dlt_user_log_write_string(ppcVar13,"SwlProdVerifyEncLocAndKey");
                                  dlt_user_log_write_string(ppcVar13,": ");
                                  pcVar10 = "failed to remove ";
                                  goto LAB_00023f68;
                                }
                              }
                              else if (((pcVar10 != (char *)0x0) && ('\x04' < *pcVar10)) &&
                                      (iVar3 = dlt_user_log_write_start(puVar11,ppcVar13,5),
                                      0 < iVar3)) {
                                dlt_user_log_write_string(ppcVar13,"SWL:PDXT: ");
                                dlt_user_log_write_string(ppcVar13,"SwlProdVerifyEncLocAndKey");
                                dlt_user_log_write_string(ppcVar13,": ");
                                pcVar10 = " deleted ";
LAB_00023f68:
                                dlt_user_log_write_string(ppcVar13,pcVar10);
                                dlt_user_log_write_string(ppcVar13,"/tmp/license.key");
                                dlt_user_log_write_finish(ppcVar13);
                              }
                            }
                          }
                          goto LAB_00022e2c;
                        }
                      }
                      if ((*(char **)(puVar11 + 8) != (char *)0x0) &&
                         ('\x02' < **(char **)(puVar11 + 8))) {
                        iVar3 = dlt_user_log_write_start(puVar11,&local_840,3);
                        if (0 < iVar3) {
                          dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                          dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                          dlt_user_log_write_string(&local_840,": ");
                          dlt_user_log_write_string
                                    (&local_840,
                                     "Cannot retrieve license file since media version is missing.")
                          ;
                          dlt_user_log_write_finish(&local_840);
                        }
                      }
                      local_2d10 = 0;
                    }
                  }
                  else {
                    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                      iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,4);
                      if (0 < iVar3) {
                        dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                        dlt_user_log_write_string(&local_840,"SwlProdVerifyEncLocAndKey");
                        dlt_user_log_write_string(&local_840,": ");
                        dlt_user_log_write_string
                                  (&local_840,
                                   "Only local license location tag is empty in MediaVersion.ini. No SWE should be encrypted! Continue SWL flow."
                                  );
                        dlt_user_log_write_finish(&local_840);
                      }
                    }
                    local_2d10 = 1;
                  }
                }
              }
            }
            else {
              if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
                if (0 < iVar3) {
                  dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                  dlt_user_log_write_string(&local_840,"SwlProdVerifyHash");
                  dlt_user_log_write_string(&local_840,": ");
                  dlt_user_log_write_string(&local_840," snprintf fails! pszHashListIniPath:");
                  dlt_user_log_write_string(&local_840,local_b44);
                  dlt_user_log_write_finish(&local_840);
                }
              }
LAB_00022f14:
              if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                iVar3 = dlt_user_log_write_start(&SwlCtx,&local_840,2);
                if (0 < iVar3) {
                  dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                  dlt_user_log_write_string(&local_840,"SwlProdVerifyHash");
                  dlt_user_log_write_string(&local_840,": ");
                  pcVar10 = "Hash List file not found:";
LAB_00022f8c:
                  dlt_user_log_write_string(&local_840,pcVar10);
                  dlt_user_log_write_string(&local_840,local_b44);
                  dlt_user_log_write_finish(&local_840);
                }
              }
LAB_00022e18:
              local_2d10 = 0;
              SwlProdPrintOnUART("hash validation=%d",0);
            }
LAB_00022e2c:
            sfi_CloseCnfFile(local_2d00);
          }
          sfi_RemoveFile(pcVar9);
        }
        else {
          local_2d10 = 0;
        }
        secDeinit();
      }
      else {
        local_2d10 = 0;
      }
    }
    if (*(X509 **)(puVar12 + -0xcbc) != (X509 *)0x0) {
      X509_free(*(X509 **)(puVar12 + -0xcbc));
    }
    if (local_2d10 == 1) {
      pcVar9 = *(char **)(puVar11 + 8);
      if (pcVar9 == (char *)0x0) {
        memset(puVar14 + -0x128,0,0x301);
        memset(local_e48,0,0x301);
        memset(local_b44,0,0x301);
      }
      else {
        if (*pcVar9 < '\x04') {
          memset(puVar14 + -0x128,0,0x301);
          memset(local_e48,0,0x301);
          memset(local_b44,0,0x301);
        }
        else {
          iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
          if (0 < iVar3) {
            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
            dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
            dlt_user_log_write_string(&local_840,": ");
            dlt_user_log_write_string(&local_840,"Media Header successfully validated!");
            dlt_user_log_write_finish(&local_840);
          }
          pcVar9 = *(char **)(puVar11 + 8);
          memset(puVar14 + -0x128,0,0x301);
          memset(local_e48,0,0x301);
          memset(local_b44,0,0x301);
          if (pcVar9 == (char *)0x0) goto LAB_00021ff0;
        }
        if ('\x03' < *pcVar9) {
          iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
          if (0 < iVar3) {
            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
            dlt_user_log_write_string(&local_840,"SwlProdCheckUSBUniversesFlag");
            dlt_user_log_write_string(&local_840,": ");
            dlt_user_log_write_string(&local_840,"...called with media path: ");
            dlt_user_log_write_string(&local_840,param_1);
            dlt_user_log_write_finish(&local_840);
          }
        }
      }
LAB_00021ff0:
      local_2d1c = local_b44;
      iVar3 = sfi_splitFolder(param_1,asStack_1150,0x301,local_e48,0x301);
      if (iVar3 == 1) {
        uVar2 = snprintf(local_2d1c,0x301,"%s%s",asStack_1150,"load_all_universes.txt");
        if (uVar2 < 0x301) {
          iVar3 = sfi_checkFileAccess(local_2d1c);
          if (iVar3 == 1) {
            memset(local_2d1c,0,0x301);
            if ((*(char **)(puVar11 + 8) != (char *)0x0) && ('\x03' < **(char **)(puVar11 + 8))) {
              iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
              if (0 < iVar3) {
                dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                dlt_user_log_write_string(&local_840,"SwlProdCreateTargetUniversesFlag");
                dlt_user_log_write_string(&local_840,": ");
                dlt_user_log_write_string(&local_840,"...called");
                dlt_user_log_write_finish(&local_840);
              }
            }
            iVar3 = FUN_000216ec(local_2d1c);
            if (iVar3 == 1) {
              iVar3 = sfi_createFolderStructure(local_2d1c,1,0x1a1);
              if (iVar3 == 1) {
                pFVar4 = fopen(local_2d1c,"wb");
                if (pFVar4 != (FILE *)0x0) {
                  sfi_SyncFileToDisk(pFVar4,local_2d1c);
                  fclose(pFVar4);
                  if ((*(char **)(puVar11 + 8) != (char *)0x0) &&
                     ('\x03' < **(char **)(puVar11 + 8))) {
                    iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
                    if (0 < iVar3) {
                      dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                      dlt_user_log_write_string(&local_840,"SwlProdCreateTargetUniversesFlag");
                      dlt_user_log_write_string(&local_840,": ");
                      dlt_user_log_write_string(&local_840," created file!");
                      dlt_user_log_write_finish(&local_840);
                    }
                  }
                  if ((*(char **)(puVar11 + 8) != (char *)0x0) &&
                     ('\x03' < **(char **)(puVar11 + 8))) {
                    iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
                    if (0 < iVar3) {
                      dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                      dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
                      dlt_user_log_write_string(&local_840,": ");
                      dlt_user_log_write_string
                                (&local_840,
                                 "load_all_universes.txt file created with success on the target");
                      dlt_user_log_write_finish(&local_840);
                    }
                  }
                  goto LAB_00021c34;
                }
                pcVar9 = *(char **)(puVar11 + 8);
                if (pcVar9 == (char *)0x0) goto LAB_00021c34;
                if (*pcVar9 < '\x02') goto LAB_00022548;
                iVar3 = dlt_user_log_write_start(puVar11,&local_840,2);
                if (0 < iVar3) {
                  dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                  dlt_user_log_write_string(&local_840,"SwlProdCreateTargetUniversesFlag");
                  dlt_user_log_write_string(&local_840,": ");
                  dlt_user_log_write_string
                            (&local_840," cannot create universe flag on the target! ");
                  dlt_user_log_write_finish(&local_840);
                }
                goto LAB_0002253c;
              }
              pcVar9 = *(char **)(puVar11 + 8);
              if (pcVar9 == (char *)0x0) goto LAB_00021c34;
              if ('\x01' < *pcVar9) {
                iVar3 = dlt_user_log_write_start(puVar11,&local_840,2);
                if (0 < iVar3) {
                  dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                  dlt_user_log_write_string(&local_840,"SwlProdCreateTargetUniversesFlag");
                  dlt_user_log_write_string(&local_840,": ");
                  dlt_user_log_write_string
                            (&local_840," cannot create universe flag folder on the target! ");
                  dlt_user_log_write_finish(&local_840);
                }
                goto LAB_0002253c;
              }
            }
            else {
LAB_0002253c:
              pcVar9 = *(char **)(puVar11 + 8);
              if (pcVar9 == (char *)0x0) goto LAB_00021c34;
            }
LAB_00022548:
            if ('\x02' < *pcVar9) {
              iVar3 = dlt_user_log_write_start(puVar11,&local_840,3);
              if (0 < iVar3) {
                dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
                dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
                dlt_user_log_write_string(&local_840,": ");
                dlt_user_log_write_string
                          (&local_840,"failed to create load_all_universes.txt file on the target");
                dlt_user_log_write_finish(&local_840);
              }
            }
            goto LAB_00021c34;
          }
        }
        else {
          pcVar9 = *(char **)(puVar11 + 8);
          if (pcVar9 == (char *)0x0) goto LAB_00022448;
          if (*pcVar9 < '\x02') goto LAB_000220ac;
          iVar3 = dlt_user_log_write_start(puVar11,&local_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
            dlt_user_log_write_string(&local_840,"SwlProdCheckUSBUniversesFlag");
            dlt_user_log_write_string(&local_840,": ");
            dlt_user_log_write_string(&local_840,"snprintf() passed buffer is too small");
            dlt_user_log_write_finish(&local_840);
          }
        }
LAB_000220a8:
        pcVar9 = *(char **)(puVar11 + 8);
LAB_000220ac:
        if (pcVar9 == (char *)0x0) goto LAB_00022448;
        if (*pcVar9 < '\x04') {
          memset(local_2d1c,0,0x301);
LAB_000220d0:
          if ('\x03' < *pcVar9) {
            iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
            if (0 < iVar3) {
              dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
              dlt_user_log_write_string(&local_840,"SwlProdRemoveTargetUniversesFlag");
              dlt_user_log_write_string(&local_840,": ");
              dlt_user_log_write_string(&local_840,"...called");
              dlt_user_log_write_finish(&local_840);
            }
          }
        }
        else {
          iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
          if (0 < iVar3) {
            dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
            dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
            dlt_user_log_write_string(&local_840,": ");
            dlt_user_log_write_string
                      (&local_840,
                       "load_all_universes.txt file does not exist on the SWL media, so only the telecoded univers will be updated!"
                      );
            dlt_user_log_write_finish(&local_840);
          }
          pcVar9 = *(char **)(puVar11 + 8);
          memset(local_2d1c,0,0x301);
          if (pcVar9 != (char *)0x0) goto LAB_000220d0;
        }
      }
      else {
        pcVar9 = *(char **)(puVar11 + 8);
        if (pcVar9 != (char *)0x0) {
          if ('\x01' < *pcVar9) {
            iVar3 = dlt_user_log_write_start(puVar11,&local_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
              dlt_user_log_write_string(&local_840,"SwlProdCheckUSBUniversesFlag");
              dlt_user_log_write_string(&local_840,": ");
              dlt_user_log_write_string(&local_840," could not retrieve SWL folder path!");
              dlt_user_log_write_finish(&local_840);
            }
            goto LAB_000220a8;
          }
          goto LAB_000220ac;
        }
LAB_00022448:
        memset(local_2d1c,0,0x301);
      }
      iVar3 = FUN_000216ec(local_2d1c);
      if (iVar3 == 1) {
        sfi_RemoveFile(local_2d1c);
      }
      goto LAB_00021c34;
    }
    pcVar9 = *(char **)(puVar11 + 8);
  }
  if ((pcVar9 != (char *)0x0) && ('\x03' < *pcVar9)) {
    iVar3 = dlt_user_log_write_start(puVar11,&local_840,4);
    if (0 < iVar3) {
      dlt_user_log_write_string(&local_840,"SWL:PDXT: ");
      dlt_user_log_write_string(&local_840,"SwlProdValidateMedia");
      dlt_user_log_write_string(&local_840,": ");
      dlt_user_log_write_string(&local_840,"Media Header validation failed!");
      dlt_user_log_write_finish(&local_840);
    }
  }
LAB_00021c34:
  SwlProdPrintOnUART("MediaHeader processing status = %d",local_2d10);
  sfi_HelperDeinit();
  return local_2d10;
}



//==== SwlProdValidateItem @ 00024d44 size=2876

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int SwlProdValidateItem(char *param_1,char *param_2)

{
  bool bVar1;
  int iVar2;
  uint uVar3;
  int iVar4;
  char *pcVar5;
  int iVar6;
  stat sStack_11a8;
  undefined1 auStack_114c [772];
  char acStack_e48 [772];
  char local_b44 [772];
  undefined1 auStack_840 [2076];
  
  memset(auStack_114c,0,0x301);
  sfi_HelperInit();
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdValidateItem");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"...called for: ");
      dlt_user_log_write_string(auStack_840,param_1);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (param_1 == (char *)0x0 || param_2 == (char *)0x0) {
LAB_00024dac:
    iVar6 = 0;
  }
  else {
    iVar2 = dlsCheckFileForMIMEHeader(param_1);
    if (iVar2 == 1) {
      iVar2 = SwlProdEncKeyRetrieve(param_1,auStack_114c,0x301);
      if (iVar2 == 0) {
        if ((_open == (char *)0x0) || (*_open < '\x02')) {
LAB_00024fd8:
          iVar6 = 0;
          goto LAB_00024dc8;
        }
        iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_840,"SwlProdValidateItem");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840," failed to retrieve the encryption key path: ");
          dlt_user_log_write_string(auStack_840,auStack_114c);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      else {
        iVar2 = secInit();
        if (iVar2 == 1) {
          iVar2 = FUN_0002106c(param_1,param_2,auStack_114c);
          if (iVar2 == 0) {
            if (_open != (char *)0x0) {
              if (*_open < '\x02') {
                iVar6 = 0;
                goto LAB_000251ac;
              }
              iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
              if (0 < iVar2) {
                dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                dlt_user_log_write_string(auStack_840,"SwlProdValidateItem");
                dlt_user_log_write_string(auStack_840,": ");
                dlt_user_log_write_string(auStack_840," failed to decrypt file ");
                dlt_user_log_write_string(auStack_840,param_1);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar6 = 0;
          }
          else {
            memset(acStack_e48,0,0x301);
            memset(local_b44,0,0x301);
            if ((_open != (char *)0x0) && ('\x03' < *_open)) {
              iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
              if (0 < iVar2) {
                dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                dlt_user_log_write_string(auStack_840,"SwlProdCheckForSplit");
                dlt_user_log_write_string(auStack_840,": ");
                dlt_user_log_write_string(auStack_840,"...called for: ");
                dlt_user_log_write_string(auStack_840,param_1);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar2 = 1;
            do {
              local_b44[0] = '\0';
              iVar6 = snprintf(acStack_e48,0x300,"%s%02d",param_1,iVar2);
              if (iVar6 < 0x301) {
                if ((_open != (char *)0x0) && ('\x04' < *_open)) {
                  iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,5);
                  if (0 < iVar6) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                    dlt_user_log_write_string(auStack_840,"SwlProdCheckForSplit");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string(auStack_840," Got split name ");
                    dlt_user_log_write_string(auStack_840,acStack_e48);
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
                iVar6 = __xstat(3,acStack_e48,&sStack_11a8);
                if (iVar6 != 0) {
                  if ((_open != (char *)0x0) && ('\x04' < *_open)) {
                    iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,5);
                    if (0 < iVar6) {
                      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                      dlt_user_log_write_string(auStack_840,"SwlProdCheckForSplit");
                      dlt_user_log_write_string(auStack_840,": ");
                      dlt_user_log_write_string(auStack_840," Split file not found ");
                      dlt_user_log_write_string(auStack_840,acStack_e48);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  iVar6 = 1;
                  goto LAB_000252d0;
                }
                if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                  iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                  if (0 < iVar6) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                    dlt_user_log_write_string(auStack_840,"SwlProdCheckForSplit");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string(auStack_840," Split file found ");
                    dlt_user_log_write_string(auStack_840,acStack_e48);
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
                iVar6 = FUN_0002106c(acStack_e48,local_b44,auStack_114c);
                if (iVar6 == 0) {
                  if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                    iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                    if (0 < iVar6) {
                      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                      dlt_user_log_write_string(auStack_840,"SwlProdCheckForSplit");
                      dlt_user_log_write_string(auStack_840,": ");
                      dlt_user_log_write_string(auStack_840," failed to decrypt split: ");
                      dlt_user_log_write_string(auStack_840,acStack_e48);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
LAB_000254c4:
                  iVar6 = 0;
                  bVar1 = false;
                }
                else {
                  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                    iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                    if (0 < iVar6) {
                      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                      dlt_user_log_write_string(auStack_840,"SwlProdCheckForSplit");
                      dlt_user_log_write_string(auStack_840,": ");
                      dlt_user_log_write_string(auStack_840," Split successfully decrypted: ");
                      dlt_user_log_write_string(auStack_840,acStack_e48);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  iVar6 = SwlProdCopyFile(local_b44,param_2,1);
                  if (iVar6 == 0) {
                    if (_open != (char *)0x0) {
                      if (*_open < '\x02') {
                        iVar6 = 0;
                        bVar1 = false;
                        goto LAB_000252d4;
                      }
                      iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                      if (0 < iVar6) {
                        dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                        dlt_user_log_write_string(auStack_840,"SwlProdCheckForSplit");
                        dlt_user_log_write_string(auStack_840,": ");
                        dlt_user_log_write_string(auStack_840," failed to concatenate split: ");
                        dlt_user_log_write_string(auStack_840,local_b44);
                        dlt_user_log_write_finish(auStack_840);
                      }
                    }
                    goto LAB_000254c4;
                  }
                  iVar6 = 1;
                  bVar1 = true;
                }
              }
              else {
                if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                  iVar6 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                  if (0 < iVar6) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                    dlt_user_log_write_string(auStack_840,"SwlProdCheckForSplit");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string
                              (auStack_840," failed to retrieve the possible split file name");
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
                iVar6 = 0;
LAB_000252d0:
                bVar1 = false;
              }
LAB_000252d4:
              if (local_b44[0] != '\0') {
                iVar4 = remove(local_b44);
                if (iVar4 == 0) {
                  if ((_open != (char *)0x0) && ('\x04' < *_open)) {
                    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,5);
                    if (0 < iVar4) {
                      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                      dlt_user_log_write_string(auStack_840,"SwlProdCheckForSplit");
                      dlt_user_log_write_string(auStack_840,": ");
                      pcVar5 = " Successfully deleted split ";
                      goto LAB_000253f0;
                    }
                  }
                }
                else if ((_open != (char *)0x0) && ('\x02' < *_open)) {
                  iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
                    dlt_user_log_write_string(auStack_840,"SwlProdCheckForSplit");
                    dlt_user_log_write_string(auStack_840,": ");
                    pcVar5 = "Warning: Could not delete file ";
LAB_000253f0:
                    dlt_user_log_write_string(auStack_840,pcVar5);
                    dlt_user_log_write_string(auStack_840,local_b44);
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
              }
              iVar2 = iVar2 + 1;
            } while (bVar1);
          }
LAB_000251ac:
          secDeinit();
          goto LAB_00024db0;
        }
        if ((_open == (char *)0x0) || (*_open < '\x02')) goto LAB_00024fd8;
        iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_840,"SwlProdValidateItem");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"Failed to init Security Interface!");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_00024dac;
    }
    uVar3 = snprintf(param_2,0x300,"%s",param_1);
    if (0x2ff < uVar3) {
      if ((_open == (char *)0x0) || (*_open < '\x02')) goto LAB_00024fd8;
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_840,"SwlProdValidateItem");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840," snprintf fails! pstrOutputFullFileName: ");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_finish(auStack_840);
      }
      goto LAB_00024dac;
    }
    iVar6 = 1;
  }
LAB_00024db0:
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_840,"SwlProdValidateItem");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"returns: ");
      pcVar5 = "true";
      if (iVar6 != 1) {
        pcVar5 = "false";
      }
      dlt_user_log_write_string(auStack_840,pcVar5);
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_00024dc8:
  sfi_HelperDeinit();
  return iVar6;
}



//==== SwlProdScriptCommand @ 00025998 size=180

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 SwlProdScriptCommand(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((_open == (char *)0x0) || (*_open < '\x04')) ||
     (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_820,4), iVar1 < 1)) {
    return 1;
  }
  dlt_user_log_write_string(auStack_820,"SWL:PDXT: ");
  dlt_user_log_write_string(auStack_820,"SwlProdScriptCommand");
  dlt_user_log_write_string(auStack_820,": ");
  dlt_user_log_write_string(auStack_820,"...called");
  dlt_user_log_write_finish(auStack_820);
  return 1;
}



//==== SwlProdValidateEnvCond @ 00025a64 size=176

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void SwlProdValidateEnvCond(undefined4 param_1)

{
  int iVar1;
  undefined1 auStack_828 [2076];
  
  if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
     (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"SWL:PDXT: ");
    dlt_user_log_write_string(auStack_828,"SwlProdValidateEnvCond");
    dlt_user_log_write_string(auStack_828,": ");
    dlt_user_log_write_string(auStack_828,"...called");
    dlt_user_log_write_finish(auStack_828);
  }
  SwlEnvCondCheck(param_1);
  return;
}



//==== SwlProdGetProjectInfo @ 00025b2c size=2580

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void SwlProdGetProjectInfo(undefined4 *param_1)

{
  ushort uVar1;
  undefined2 uVar2;
  undefined2 uVar3;
  int iVar4;
  char *pcVar5;
  byte local_b45;
  undefined2 local_b44;
  uint local_b40;
  undefined1 auStack_b3c [772];
  undefined1 auStack_838 [2076];
  
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_838,"SwlProdGetProjectInfo");
      dlt_user_log_write_string(auStack_838,": ");
      dlt_user_log_write_string(auStack_838,"...called");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  if (param_1 == (undefined4 *)0x0) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_838,"SwlProdGetProjectInfo");
        dlt_user_log_write_string(auStack_838,": ");
        dlt_user_log_write_string(auStack_838,"NULL input parameter.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    return;
  }
  iVar4 = FUN_00021438("ERG_OVIP_LOADING_SETUP_VARIANTS",&DAT_0003a97c);
  if (iVar4 != 1) {
    *param_1 = 0;
    if (_open == (char *)0x0) {
      return;
    }
    if (*_open < '\x03') {
      return;
    }
    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
    if (iVar4 < 1) {
      return;
    }
    dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
    dlt_user_log_write_string(auStack_838,"SwlProdGetProjectInfo");
    dlt_user_log_write_string(auStack_838,": ");
    dlt_user_log_write_string
              (auStack_838,
               "Key ERG_OVIP_LOADING_SETUP_VARIANTS could not be read from persistency !");
    dlt_user_log_write_finish(auStack_838);
    return;
  }
  if ((DAT_0003a98e == '0') && (DAT_0003a98f == '0')) {
    local_b45 = DAT_0003a990;
    local_b40 = (uint)DAT_0003a990;
    if (local_b40 == 0) {
      uVar1 = (ushort)DAT_0003a990;
      local_b44 = uVar1;
      iVar4 = pclKeyReadData(0,"ERG_OVIP_CUSTOMER_SETTING",0,0,&local_b45,1);
      if (iVar4 < 0) {
        if ((_open != (char *)0x0) && ('\x02' < *_open)) {
          iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
            dlt_user_log_write_string(auStack_838,"SwlProdReadUIConfig");
            dlt_user_log_write_string(auStack_838,": ");
            dlt_user_log_write_string
                      (auStack_838,
                       " ERG_OVIP_CUSTOMER_SETTING Key could not be read from persistency!");
            dlt_user_log_write_finish(auStack_838);
          }
        }
      }
      else {
        iVar4 = pclKeyReadData(0,"ERG_OVIP_DRE_BTEL_THEME_DEFAULT_000",0,0,&local_b40,4);
        if (iVar4 < 0) {
          if ((_open != (char *)0x0) && ('\x02' < *_open)) {
            iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
            if (0 < iVar4) {
              dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
              dlt_user_log_write_string(auStack_838,"SwlProdReadUIConfig");
              dlt_user_log_write_string(auStack_838,": ");
              dlt_user_log_write_string
                        (auStack_838,
                         " ERG_OVIP_DRE_BTEL_THEME_DEFAULT_000 Key could not be read from persistency!"
                        );
              dlt_user_log_write_finish(auStack_838);
            }
          }
        }
        else {
          iVar4 = pclKeyReadData(0,"ERG_OVIP_THD",0,0,&local_b44,2);
          if (iVar4 < 0) {
            if ((_open != (char *)0x0) && ('\x02' < *_open)) {
              iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
              if (0 < iVar4) {
                dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
                dlt_user_log_write_string(auStack_838,"SwlProdReadUIConfig");
                dlt_user_log_write_string(auStack_838,": ");
                dlt_user_log_write_string
                          (auStack_838," ERG_OVIP_THD Key could not be read from persistency!");
                dlt_user_log_write_finish(auStack_838);
              }
            }
          }
          else {
            uVar2 = CONCAT11((undefined1)local_b44,local_b44._1_1_);
            local_b44 = uVar1;
            iVar4 = pclKeyReadData(0,"ERG_OVIP_TVD",0,0,&local_b44,2);
            pcVar5 = _open;
            if (iVar4 < 0) {
              if ((_open != (char *)0x0) && ('\x02' < *_open)) {
                iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
                if (0 < iVar4) {
                  dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
                  dlt_user_log_write_string(auStack_838,"SwlProdReadUIConfig");
                  dlt_user_log_write_string(auStack_838,": ");
                  dlt_user_log_write_string
                            (auStack_838," ERG_OVIP_TVD Key could not be read from persistency!");
                  dlt_user_log_write_finish(auStack_838);
                }
              }
            }
            else {
              uVar3 = CONCAT11((undefined1)local_b44,local_b44._1_1_);
              if (_open == (char *)0x0) {
                memset(auStack_b3c,0,0x301);
              }
              else {
                if (*_open < '\x04') {
                  memset(auStack_b3c,0,0x301);
                }
                else {
                  iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
                    dlt_user_log_write_string(auStack_838,"SwlProdReadUIConfig");
                    dlt_user_log_write_string(auStack_838,": ");
                    dlt_user_log_write_string(auStack_838,"Customer_Settings =");
                    if (local_b45 == 1) {
                      pcVar5 = "ENABLED";
                    }
                    else {
                      pcVar5 = "DISABLED";
                    }
                    dlt_user_log_write_string(auStack_838,pcVar5);
                    dlt_user_log_write_string(auStack_838,"Universe =");
                    dlt_user_log_write_int(auStack_838,local_b40);
                    dlt_user_log_write_string(auStack_838,"Resolution =");
                    dlt_user_log_write_int(auStack_838,uVar2);
                    dlt_user_log_write_string(auStack_838,&DAT_00030208);
                    dlt_user_log_write_int(auStack_838,uVar3);
                    dlt_user_log_write_finish(auStack_838);
                  }
                  pcVar5 = _open;
                  memset(auStack_b3c,0,0x301);
                  if (pcVar5 == (char *)0x0) goto LAB_00025e5c;
                }
                if ('\x03' < *pcVar5) {
                  iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
                    dlt_user_log_write_string(auStack_838,"SwlProdCheckTargetUniversesFlag");
                    dlt_user_log_write_string(auStack_838,": ");
                    dlt_user_log_write_string(auStack_838,"...called");
                    dlt_user_log_write_finish(auStack_838);
                  }
                }
              }
LAB_00025e5c:
              iVar4 = FUN_000216ec(auStack_b3c);
              if (iVar4 == 1) {
                iVar4 = sfi_checkFileAccess(auStack_b3c);
              }
              if (iVar4 == 0) {
                if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                  iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
                    dlt_user_log_write_string(auStack_838,"SwlProdReadUIConfig");
                    dlt_user_log_write_string(auStack_838,": ");
                    dlt_user_log_write_string
                              (auStack_838,"load_all_universes.txt file not found on the target");
                    dlt_user_log_write_finish(auStack_838);
                  }
                }
                if (local_b45 == 1) {
                  switch(local_b40) {
                  case 1:
                    break;
                  case 2:
                    break;
                  case 3:
                    break;
                  case 4:
                    break;
                  case 5:
                    break;
                  case 6:
                  }
                }
              }
              else if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
                if (0 < iVar4) {
                  dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
                  dlt_user_log_write_string(auStack_838,"SwlProdReadUIConfig");
                  dlt_user_log_write_string(auStack_838,": ");
                  dlt_user_log_write_string
                            (auStack_838,
                             "load_all_universes.txt file found on the target, so all the universes will be updated"
                            );
                  dlt_user_log_write_finish(auStack_838);
                }
              }
            }
          }
        }
      }
      sprintf(&DAT_0003a98e,"%02X");
      goto LAB_00025ed0;
    }
  }
  if ((_open != (char *)0x0) && ('\x02' < *_open)) {
    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_838,"SwlProdGetProjectInfo");
      dlt_user_log_write_string(auStack_838,": ");
      dlt_user_log_write_string
                (auStack_838,
                 "NON zero bytes in Setup Variants: Could not overwrite them with UI Display Configuration!"
                );
      dlt_user_log_write_finish(auStack_838);
    }
  }
LAB_00025ed0:
  *param_1 = &DAT_0003a97c;
  return;
}



//==== SwlProdGetHwInfo @ 00026640 size=888

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void SwlProdGetHwInfo(undefined4 *param_1)

{
  int iVar1;
  undefined4 local_83c;
  undefined1 auStack_838 [2076];
  
  local_83c = 0;
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
      dlt_user_log_write_string(auStack_838,"SwlProdGetHwInfo");
      dlt_user_log_write_string(auStack_838,": ");
      dlt_user_log_write_string(auStack_838,"...called");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  if (param_1 == (undefined4 *)0x0) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
        dlt_user_log_write_string(auStack_838,"SwlProdGetHwInfo");
        dlt_user_log_write_string(auStack_838,": ");
        dlt_user_log_write_string(auStack_838,"NULL input parameter.");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else {
    iVar1 = FUN_00021438("ERG_OVIP_LOADING_SETUP_HWCONFIG",&DAT_0003a994);
    if (iVar1 == 1) {
      iVar1 = strncmp(&DAT_0003a994,"00000000000000000000",0x14);
      if (iVar1 == 0) {
        iVar1 = pclKeyReadData(0,"ERG_OVIP_VARIANTS",0,0,&local_83c,4);
        if (iVar1 < 1) {
          *param_1 = 0;
          if ((_open != (char *)0x0) && ('\x02' < *_open)) {
            iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
              dlt_user_log_write_string(auStack_838,"SwlProdGetHwInfo");
              dlt_user_log_write_string(auStack_838,": ");
              dlt_user_log_write_string(auStack_838," OLD Key could not be read from persistency !")
              ;
              dlt_user_log_write_finish(auStack_838);
            }
          }
        }
        else {
          sprintf(&DAT_0003a994,"%08X",local_83c);
          *param_1 = &DAT_0003a994;
          if ((_open != (char *)0x0) && ('\x03' < *_open)) {
            iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
              dlt_user_log_write_string(auStack_838,"SwlProdGetHwInfo");
              dlt_user_log_write_string(auStack_838,": ");
              dlt_user_log_write_string(auStack_838,"OLD Key value from persistence is: ");
              dlt_user_log_write_string(auStack_838,&DAT_0003a994);
              dlt_user_log_write_finish(auStack_838);
            }
          }
        }
      }
      else {
        *param_1 = &DAT_0003a994;
      }
    }
    else {
      *param_1 = 0;
      if ((_open != (char *)0x0) && ('\x02' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"SWL:PDXT: ");
          dlt_user_log_write_string(auStack_838,"SwlProdGetHwInfo");
          dlt_user_log_write_string(auStack_838,": ");
          dlt_user_log_write_string(auStack_838,"Key could not be read from persistency !");
          dlt_user_log_write_finish(auStack_838);
          return;
        }
      }
    }
  }
  return;
}



//==== SwlProdGetMediaVersion @ 00026a24 size=228

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

bool SwlProdGetMediaVersion(char *param_1,uint param_2)

{
  uint uVar1;
  int iVar2;
  undefined1 auStack_828 [2072];
  
  if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
     (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_828,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_828,"SWL:PDXT: ");
    dlt_user_log_write_string(auStack_828,"SwlProdGetMediaVersion");
    dlt_user_log_write_string(auStack_828,": ");
    dlt_user_log_write_string(auStack_828,"...called: ");
    dlt_user_log_write_string(auStack_828,&DAT_0003a8f8);
    dlt_user_log_write_finish(auStack_828);
  }
  uVar1 = snprintf(param_1,param_2,"%s",&DAT_0003a8f8);
  return uVar1 < param_2;
}



//==== FUN_00026b2c @ 00026b2c size=204

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00026b2c(int param_1)

{
  ulong e;
  char *pcVar1;
  int iVar2;
  undefined1 auStack_828 [2072];
  
  e = ERR_peek_last_error();
  pcVar1 = ERR_error_string(e,(char *)0x0);
  if ((((_open != (char *)0x0) && (param_1 != 0)) && (param_1 <= *_open)) &&
     (iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_828,param_1), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_828,"SWL:PDXT_S: ");
    dlt_user_log_write_string(auStack_828,"SwlProdPrintLastSSLError");
    dlt_user_log_write_string(auStack_828,": ");
    dlt_user_log_write_string(auStack_828,pcVar1);
    dlt_user_log_write_finish(auStack_828);
  }
  SwlProdPrintOnUART("lastSSLError = %s",pcVar1);
  return;
}



//==== FUN_00026c10 @ 00026c10 size=100

int FUN_00026c10(char *param_1)

{
  char *__s2;
  uint uVar1;
  int iVar2;
  
  __s2 = strrchr(param_1,0x2e);
  if (__s2 == (char *)0x0) {
    return 0;
  }
  uVar1 = strncmp(".CRL",__s2,4);
  iVar2 = strncmp(".crl",__s2,4);
  if (iVar2 == 0) {
    return 1;
  }
  iVar2 = 1 - uVar1;
  if (1 < uVar1) {
    iVar2 = 0;
  }
  return iVar2;
}



//==== errno_Get @ 00026c7c size=16

int errno_Get(void)

{
  int *piVar1;
  
  piVar1 = __errno_location();
  return *piVar1;
}



//==== dlsGetParamsFromOpenSSLConfig @ 00026c8c size=1644

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 dlsGetParamsFromOpenSSLConfig(undefined4 param_1,char *param_2,uint param_3)

{
  CONF *conf;
  int iVar1;
  char *pcVar2;
  uint uVar3;
  undefined4 uVar4;
  long local_844;
  undefined1 auStack_840 [2076];
  
  local_844 = 0;
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
      dlt_user_log_write_string(auStack_840,"dlsGetParamsFromOpenSSLConfig");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840," called...");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (param_2 == (char *)0x0) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsGetParamsFromOpenSSLConfig");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"pstrParamFullPath-> NULL");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return 0;
  }
  conf = NCONF_new((CONF_METHOD *)0x0);
  if (conf == (CONF *)0x0) {
    if (_open == (char *)0x0) {
      return 0;
    }
    if (*_open < '\x02') {
      return 0;
    }
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (iVar1 < 1) {
      return 0;
    }
    dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
    dlt_user_log_write_string(auStack_840,"dlsGetParamsFromOpenSSLConfig");
    dlt_user_log_write_string(auStack_840,": ");
    dlt_user_log_write_string(auStack_840,"NCONF_new()-> NULL");
    dlt_user_log_write_finish(auStack_840);
    return 0;
  }
  iVar1 = NCONF_load(conf,"/usr/lib/ssl/openssl.cnf",&local_844);
  if (iVar1 == 0) {
    if (local_844 == 0) {
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsGetParamsFromOpenSSLConfig");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"NCONF_load:Error opening config file:");
          dlt_user_log_write_string(auStack_840,"/usr/lib/ssl/openssl.cnf");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsGetParamsFromOpenSSLConfig");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"NCONF_load:Error parsing config file:");
        dlt_user_log_write_string(auStack_840,"/usr/lib/ssl/openssl.cnf");
        dlt_user_log_write_string(auStack_840,"line:");
        dlt_user_log_write_int(auStack_840,local_844);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else {
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsGetParamsFromOpenSSLConfig");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"SSL Config File:");
        dlt_user_log_write_string(auStack_840,"/usr/lib/ssl/openssl.cnf");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    switch(param_1) {
    case 0:
      pcVar2 = NCONF_get_string(conf,"oip_device","private_key");
      break;
    case 1:
      pcVar2 = NCONF_get_string(conf,"oip_device","cert");
      break;
    case 2:
      pcVar2 = NCONF_get_string(conf,"ca","cafile");
      break;
    case 3:
      pcVar2 = NCONF_get_string(conf,"ca","crl_dir");
      break;
    case 4:
      pcVar2 = NCONF_get_string(conf,"","dir");
      break;
    default:
      goto switchD_00026d28_default;
    }
    if (pcVar2 == (char *)0x0) {
switchD_00026d28_default:
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsGetParamsFromOpenSSLConfig");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"NCONF_get_string():PtrNULL:pstrParamPathName");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      uVar3 = snprintf(param_2,0x300,"%s",pcVar2);
      if (uVar3 < param_3) {
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsGetParamsFromOpenSSLConfig");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840,&DAT_00030718);
            dlt_user_log_write_string(auStack_840,param_2);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        uVar4 = 1;
        goto LAB_00026ee4;
      }
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsGetParamsFromOpenSSLConfig");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840," snprintf fails! pstrParamFullPath: ");
          dlt_user_log_write_string(auStack_840,param_2);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
  }
  uVar4 = 0;
LAB_00026ee4:
  NCONF_free(conf);
  return uVar4;
}



//==== dlsGetCodeSigningCertAndCA @ 000273c4 size=5472

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int dlsGetCodeSigningCertAndCA
              (char *param_1,char *param_2,undefined4 *param_3,char *param_4,size_t param_5)

{
  char cVar1;
  BIO *pBVar2;
  CMS_ContentInfo *cms;
  _STACK *p_Var3;
  int iVar4;
  X509 *pXVar5;
  char *__s;
  size_t sVar6;
  void *pvVar7;
  DIR *__dirp;
  dirent *pdVar8;
  _STACK *st;
  int iVar9;
  char *__needle;
  char *pcVar10;
  undefined4 uVar11;
  bool bVar12;
  char local_b59;
  undefined4 local_b58;
  undefined4 uStack_b54;
  undefined4 uStack_b50;
  undefined4 uStack_b4c;
  undefined4 local_b48;
  undefined1 auStack_b44 [772];
  undefined1 auStack_840 [2076];
  
  memset(auStack_b44,0,0x301);
  if (param_1 == (char *)0x0 || param_2 == (char *)0x0) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsGetCodeSigningCertAndCA");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"Invalid input parameters!");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    if (param_4 != (char *)0x0 && param_3 != (undefined4 *)0x0) goto LAB_00027714;
  }
  else if (param_4 != (char *)0x0 && param_3 != (undefined4 *)0x0) {
    local_b58 = 0;
    uStack_b54 = 0;
    uStack_b50 = 0;
    uStack_b4c = 0;
    local_b48 = 0;
    OPENSSL_add_all_algorithms_noconf();
    ERR_load_crypto_strings();
    if (param_1 == (char *)0x0) {
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"Invalid input parameter!");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else {
      pBVar2 = BIO_new_file(param_1,"r");
      if (pBVar2 == (BIO *)0x0) {
        if ((_open != (char *)0x0) && ('\x01' < *_open)) {
          iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840,"Error creating OpenSSL BIO_in files");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        FUN_00026b2c(2);
      }
      else {
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string
                      (auStack_840,"Retrieving Code Signing certificate from Media Version.");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        cms = SMIME_read_CMS(pBVar2,(BIO **)0x0);
        if (cms == (CMS_ContentInfo *)0x0) {
          if ((_open != (char *)0x0) && ('\x01' < *_open)) {
            iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
            if (0 < iVar4) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
              dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840,"SMIME_read_CMS()-> verification failed");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          bVar12 = false;
          FUN_00026b2c(2);
        }
        else {
          p_Var3 = &CMS_get1_certs(cms)->stack;
          iVar4 = sk_num(p_Var3);
          if (iVar4 < 1) {
            bVar12 = false;
            if (_open != (char *)0x0) {
              if ('\x01' < *_open) {
                iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                if (0 < iVar4) {
                  dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                  dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
                  dlt_user_log_write_string(auStack_840,": ");
                  dlt_user_log_write_string(auStack_840,"No certificates found in Media Version !");
                  dlt_user_log_write_finish(auStack_840);
                }
              }
              bVar12 = false;
            }
          }
          else {
            if ((_open != (char *)0x0) && ('\x03' < *_open)) {
              iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
              if (0 < iVar4) {
                dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
                dlt_user_log_write_string(auStack_840,": ");
                dlt_user_log_write_string
                          (auStack_840,"Number of certificates found in Media Version: ");
                iVar4 = sk_num(p_Var3);
                dlt_user_log_write_int(auStack_840,iVar4);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            pXVar5 = sk_value(p_Var3,0);
            pXVar5 = X509_dup(pXVar5);
            *param_3 = pXVar5;
            __s = (char *)pkim_ctmGetCertificateSubjCN();
            if (__s == (char *)0x0) {
              bVar12 = true;
            }
            else {
              scGetHwType(&local_b58,0x14);
              if ((local_b58 & 0xff) == 0x52) {
                if (((local_b58._1_1_ != 'C') || (local_b58._2_1_ != 'C')) ||
                   (local_b58._3_1_ != '\0')) goto LAB_00028624;
                if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                  iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                    dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string(auStack_840," Hardware Type: RCC ");
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
                local_b59 = '\0';
                iVar4 = pclKeyReadData(0,"ERG_OVIP_SSW_PKI_MODE",0,0,&local_b59,1);
                cVar1 = local_b59;
                if (iVar4 != 1) {
                  if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                    if (0 < iVar4) {
                      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                      dlt_user_log_write_string(auStack_840,"dlsGetPkiMode");
                      dlt_user_log_write_string(auStack_840,": ");
                      dlt_user_log_write_string
                                (auStack_840," cannot read ERG_OVIP_SSW_PKI_MODE_NAME key! ");
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  __needle = "Continental / RCC /";
LAB_00028244:
                  pcVar10 = _open;
                  sVar6 = strlen(__s);
                  pvVar7 = memmem(__s,sVar6,__needle,0x13);
                  if (pvVar7 != (void *)0x0) {
                    if (pcVar10 != (char *)0x0) goto LAB_0002758c;
                    goto LAB_00027598;
                  }
                  goto LAB_00028640;
                }
                if (_open != (char *)0x0) {
                  if (*_open < '\x04') {
                    if (local_b59 == '\0') goto LAB_00028780;
                    __needle = "Continental / RCC /";
                    goto LAB_00027564;
                  }
                  iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                    dlt_user_log_write_string(auStack_840,"dlsGetPkiMode");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string(auStack_840," PKI tree mode = ");
                    if (local_b59 == '\0') {
                      dlt_user_log_write_string(auStack_840,"Pre-PROD");
                    }
                    else {
                      dlt_user_log_write_string(auStack_840,"PROD");
                    }
                    dlt_user_log_write_finish(auStack_840);
                  }
                  if (cVar1 != '\0') {
                    __needle = "Continental / RCC /";
                    goto LAB_00028244;
                  }
                  if (_open == (char *)0x0) goto LAB_00028a80;
LAB_00028780:
                  if (*_open < '\x04') goto LAB_0002755c;
                  iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                    dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string(auStack_840," for pre-prod use NAC! ");
                    dlt_user_log_write_finish(auStack_840);
                  }
                  __needle = "Continental / NAC /";
                  goto LAB_00028244;
                }
                if (local_b59 == '\0') {
LAB_00028a80:
                  sVar6 = strlen(__s);
                  __needle = "Continental / NAC /";
                  pvVar7 = memmem(__s,sVar6,"Continental / NAC /",0x13);
                  bVar12 = pvVar7 != (void *)0x0;
                  goto LAB_000275a0;
                }
                __needle = "Continental / RCC /";
                sVar6 = strlen(__s);
                pvVar7 = memmem(__s,sVar6,"Continental / RCC /",0x13);
                if (pvVar7 != (void *)0x0) {
                  bVar12 = true;
                  goto LAB_000275a0;
                }
LAB_00028654:
                bVar12 = false;
              }
              else {
                if (((((local_b58 & 0xff) != 0x4e) || (local_b58._1_1_ != 'A')) ||
                    (local_b58._2_1_ != 'C')) || (local_b58._3_1_ != '\0')) {
LAB_00028624:
                  if ((_open != (char *)0x0) && ('\x02' < *_open)) {
                    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
                    if (0 < iVar4) {
                      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                      dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
                      dlt_user_log_write_string(auStack_840,": ");
                      dlt_user_log_write_string(auStack_840," Hardware Type: ");
                      dlt_user_log_write_string(auStack_840,&local_b58);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  __needle = (char *)0x0;
                  pcVar10 = _open;
LAB_00028640:
                  if ((pcVar10 != (char *)0x0) && ('\x03' < *pcVar10)) {
                    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                    if (0 < iVar4) {
                      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                      dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
                      dlt_user_log_write_string(auStack_840,": ");
                      dlt_user_log_write_string
                                (auStack_840,"Could NOT validate Common Name for CS! Retrieved CN: "
                                );
                      dlt_user_log_write_string(auStack_840,__s);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  goto LAB_00028654;
                }
                if (_open == (char *)0x0) goto LAB_00028a80;
                if ('\x03' < *_open) {
                  iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                    dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string(auStack_840," Hardware Type: NAC ");
                    dlt_user_log_write_finish(auStack_840);
                  }
                  __needle = "Continental / NAC /";
                  goto LAB_00028244;
                }
LAB_0002755c:
                __needle = "Continental / NAC /";
LAB_00027564:
                pcVar10 = _open;
                sVar6 = strlen(__s);
                pvVar7 = memmem(__s,sVar6,__needle,0x13);
                if (pvVar7 == (void *)0x0) goto LAB_00028640;
LAB_0002758c:
                if ('\x03' < *pcVar10) {
                  iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                    dlt_user_log_write_string(auStack_840,"dlsGetCSCert");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string
                              (auStack_840,"Common Name for CS has been successfully validated:");
                    dlt_user_log_write_string(auStack_840,__s);
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
LAB_00027598:
                bVar12 = true;
              }
LAB_000275a0:
              SwlProdPrintOnUART("CN (expected:%s) validation status=%d",__needle);
            }
            if (p_Var3 != (_STACK *)0x0) {
              sk_pop_free(p_Var3,X509_free);
            }
          }
        }
        BIO_free(pBVar2);
        if (cms != (CMS_ContentInfo *)0x0) {
          CMS_ContentInfo_free(cms);
        }
        if (bVar12) {
          if ((_open != (char *)0x0) && ('\x03' < *_open)) {
            iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
            if (0 < iVar4) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
              dlt_user_log_write_string(auStack_840,"dlsGetCodeSigningCertAndCA");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string
                        (auStack_840,"Searching for CA of Code Signing certificate...");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          __dirp = opendir(param_2);
          if (__dirp == (DIR *)0x0) {
            if (_open == (char *)0x0) {
              return 0;
            }
            if (*_open < '\x02') {
              return 0;
            }
            iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
            if (iVar4 < 1) {
              return 0;
            }
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsGetCodeSigningCertAndCA");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840,"Failed to open directory:");
            dlt_user_log_write_string(auStack_840,param_2);
            dlt_user_log_write_finish(auStack_840);
            return 0;
          }
          iVar4 = dlsGetParamsFromOpenSSLConfig(2,auStack_b44,0x301);
          if ((_open != (char *)0x0) && ('\x03' < *_open)) {
            iVar9 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
            if (0 < iVar9) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
              dlt_user_log_write_string(auStack_840,"dlsGetCodeSigningCertAndCA");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840,"rootCA found: ");
              dlt_user_log_write_string(auStack_840,auStack_b44);
              dlt_user_log_write_finish(auStack_840);
            }
            if (((_open != (char *)0x0) && ('\x04' < *_open)) &&
               (iVar9 = dlt_user_log_write_start(&SwlCtx,auStack_840,5), 0 < iVar9)) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
              dlt_user_log_write_string(auStack_840,"dlsGetCodeSigningCertAndCA");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840,"Get each file from the directory: ");
              dlt_user_log_write_string(auStack_840,param_2);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          while (iVar4 == 1) {
            while (pdVar8 = readdir(__dirp), pdVar8 != (dirent *)0x0) {
              if ((pdVar8->d_type & 0xfd) == 8) {
                iVar4 = FUN_00026c10(pdVar8->d_name);
                if (iVar4 != 0) goto LAB_000276b0;
                iVar4 = snprintf(param_4,param_5,"%s/%s",param_2,pdVar8->d_name);
                if ((int)param_5 <= iVar4) {
                  if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                    if (0 < iVar4) {
                      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                      dlt_user_log_write_string(auStack_840,"dlsGetCodeSigningCertAndCA");
                      dlt_user_log_write_string(auStack_840,": ");
                      dlt_user_log_write_string
                                (auStack_840," snprintf fails! pszMediaCertificatesPath:");
                      dlt_user_log_write_string(auStack_840,param_2);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  goto LAB_00027988;
                }
                uVar11 = *param_3;
                if ((_open != (char *)0x0) && ('\x04' < *_open)) {
                  iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,5);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                    dlt_user_log_write_string(auStack_840,"dlsValidateCSCACert");
                    dlt_user_log_write_string(auStack_840,": ");
                    dlt_user_log_write_string(auStack_840,".. called for file: ");
                    dlt_user_log_write_string(auStack_840,param_4);
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
                pBVar2 = BIO_new_file(param_4,"r");
                if (pBVar2 == (BIO *)0x0) {
                  if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                    if (0 < iVar4) {
                      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                      dlt_user_log_write_string(auStack_840,"dlsValidateCSCACert");
                      dlt_user_log_write_string(auStack_840,": ");
                      dlt_user_log_write_string(auStack_840,"BIO_new_file()-> NULL");
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
LAB_0002837c:
                  FUN_00026b2c(2);
LAB_00027ce8:
                  p_Var3 = (_STACK *)0x0;
                }
                else {
                  pXVar5 = PEM_read_bio_X509(pBVar2,(X509 **)0x0,(undefined1 *)0x0,(void *)0x0);
                  if (pXVar5 == (X509 *)0x0) {
                    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                      iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                      if (0 < iVar4) {
                        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                        dlt_user_log_write_string(auStack_840,"dlsValidateCSCACert");
                        dlt_user_log_write_string(auStack_840,": ");
                        dlt_user_log_write_string
                                  (auStack_840,"PEM_read_bio_X509(): The file is not in PEM format!"
                                  );
                        dlt_user_log_write_finish(auStack_840);
                      }
                    }
                    goto LAB_0002837c;
                  }
                  pki_HelperInit();
                  iVar4 = pki_ValidateCommonName(pXVar5,0);
                  pki_HelperDeinit();
                  if (iVar4 != 1) {
LAB_00027cd8:
                    if (pXVar5 != (X509 *)0x0) {
                      st = (_STACK *)0x0;
                      p_Var3 = st;
                      goto LAB_00027bc0;
                    }
                    goto LAB_00027ce8;
                  }
                  st = sk_new_null();
                  if (st == (_STACK *)0x0) {
                    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                      iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                      if (0 < iVar4) {
                        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                        dlt_user_log_write_string(auStack_840,"dlsValidateCSCACert");
                        dlt_user_log_write_string(auStack_840,": ");
                        dlt_user_log_write_string(auStack_840,"Could not initialize X509 stack!");
                        dlt_user_log_write_finish(auStack_840);
                      }
                    }
                    goto LAB_00027cd8;
                  }
                  iVar4 = sk_push(st,pXVar5);
                  if (iVar4 == 0) {
                    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
                      iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
                      if (0 < iVar4) {
                        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                        dlt_user_log_write_string(auStack_840,"dlsValidateCSCACert");
                        dlt_user_log_write_string(auStack_840,": ");
                        dlt_user_log_write_string
                                  (auStack_840,"Unable to add the CS CA certificate on the stack!");
                        dlt_user_log_write_finish(auStack_840);
                      }
                    }
LAB_00028020:
                    p_Var3 = (_STACK *)0x0;
                  }
                  else {
                    iVar4 = pkim_ctmVerifyCertificate(auStack_b44,uVar11,st,0);
                    if (iVar4 != 0) goto LAB_00028020;
                    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
                      iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
                      if (0 < iVar4) {
                        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                        dlt_user_log_write_string(auStack_840,"dlsValidateCSCACert");
                        dlt_user_log_write_string(auStack_840,": ");
                        dlt_user_log_write_string
                                  (auStack_840," CA Certificate for CS successfully found: ");
                        dlt_user_log_write_string(auStack_840,param_4);
                        dlt_user_log_write_finish(auStack_840);
                      }
                    }
                    p_Var3 = (_STACK *)0x1;
                  }
LAB_00027bc0:
                  X509_free(pXVar5);
                  if (st != (_STACK *)0x0) {
                    sk_free(st);
                  }
                }
                if (pBVar2 != (BIO *)0x0) {
                  BIO_free(pBVar2);
                }
              }
              else {
LAB_000276b0:
                p_Var3 = (_STACK *)0x0;
              }
              iVar4 = 1;
              if (p_Var3 != (_STACK *)0x0) goto LAB_000276c4;
            }
            if ((_open != (char *)0x0) && ('\x01' < *_open)) {
              iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
              if (0 < iVar4) {
                dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
                dlt_user_log_write_string(auStack_840,"dlsGetCodeSigningCertAndCA");
                dlt_user_log_write_string(auStack_840,": ");
                dlt_user_log_write_string
                          (auStack_840,"No (more) entries available! CS CA Certificate not found!");
                dlt_user_log_write_finish(auStack_840);
              }
            }
LAB_00027988:
            iVar4 = 0;
          }
LAB_000276c4:
          closedir(__dirp);
          return iVar4;
        }
      }
    }
    if ((X509 *)*param_3 != (X509 *)0x0) {
      X509_free((X509 *)*param_3);
      *param_3 = 0;
    }
    goto LAB_00027714;
  }
  if (_open == (char *)0x0) {
    return 0;
  }
  if ('\x01' < *_open) {
    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
      dlt_user_log_write_string(auStack_840,"dlsGetCodeSigningCertAndCA");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"Invalid output parameters!");
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_00027714:
  if ((_open != (char *)0x0) && ('\x01' < *_open)) {
    iVar4 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
      dlt_user_log_write_string(auStack_840,"dlsGetCodeSigningCertAndCA");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"Could not validate CS CN!");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return 0;
}



//==== SwlProdCopyFile @ 00028b3c size=1804

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void * SwlProdCopyFile(char *param_1,char *param_2,uint param_3)

{
  int iVar1;
  FILE *__stream;
  FILE *__s;
  void *__s_00;
  size_t __n;
  uint uVar2;
  size_t sVar3;
  char *__modes;
  void *pvVar4;
  __off_t _Var5;
  stat sStack_898;
  undefined1 auStack_840 [2076];
  
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
      dlt_user_log_write_string(auStack_840,"SwlProdCopyFile");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840," called...");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if ((param_2 == (char *)0x0 || param_1 == (char *)0x0) || (1 < param_3)) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"SwlProdCopyFile");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"invalid input parameter: ");
        dlt_user_log_write_int(auStack_840,param_1);
        dlt_user_log_write_int(auStack_840,param_2);
        dlt_user_log_write_int(auStack_840,param_3);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return (void *)0x0;
  }
  __stream = fopen(param_1,"rb");
  __modes = "wb";
  if (param_3 != 0) {
    __modes = "ab";
  }
  __s = fopen(param_2,__modes);
  if (__stream == (FILE *)0x0 || __s == (FILE *)0x0) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"SwlProdCopyFile");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840," fopen failed: ");
        dlt_user_log_write_int(auStack_840,__stream);
        dlt_user_log_write_string(auStack_840,&DAT_00030bc4);
        dlt_user_log_write_int(auStack_840,__s);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    if (__stream == (FILE *)0x0) {
      pvVar4 = (void *)0x0;
      __s_00 = (void *)0x0;
      goto LAB_00028dbc;
    }
LAB_00028dac:
    pvVar4 = (void *)0x0;
LAB_00028db0:
    __s_00 = pvVar4;
  }
  else {
    iVar1 = __xstat(3,param_1,&sStack_898);
    if (iVar1 == -1) {
      if (_open != (char *)0x0) {
        if ('\x01' < *_open) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"SwlProdCopyFile");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840," failed to retrieve size of the file: ");
            dlt_user_log_write_string(auStack_840,param_1);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_00028ea8;
      }
      goto LAB_00028dac;
    }
    if (sStack_898.st_size == 0) {
LAB_00028ea8:
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"SwlProdCopyFile");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840," invalid file size: ");
          dlt_user_log_write_int(auStack_840,0);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      goto LAB_00028dac;
    }
    __s_00 = malloc(0x100000);
    _Var5 = sStack_898.st_size;
    if (__s_00 == (void *)0x0) {
      pvVar4 = __s_00;
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"SwlProdCopyFile");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840," cannot allocate memory! size: ");
          dlt_user_log_write_int(auStack_840,0x100000);
          dlt_user_log_write_finish(auStack_840);
        }
LAB_00029050:
        pvVar4 = (void *)0x0;
        goto LAB_00028db4;
      }
      goto LAB_00028db0;
    }
    do {
      memset(__s_00,0,0x100000);
      __n = fread(__s_00,1,0x100000,__stream);
      uVar2 = feof(__stream);
      iVar1 = 1 - uVar2;
      if (1 < uVar2) {
        iVar1 = 0;
      }
      if (__n == 0x100000) {
        iVar1 = 0;
      }
      if (iVar1 != 0) {
        if ((_open != (char *)0x0) && ('\x01' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"SwlProdCopyFile");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840," failed to read from file ");
            dlt_user_log_write_string(auStack_840,param_1);
            dlt_user_log_write_string(auStack_840," [");
            dlt_user_log_write_int(auStack_840,__n);
            dlt_user_log_write_string(auStack_840," vs. ");
            dlt_user_log_write_int(auStack_840,0x100000);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_00029050;
      }
      sVar3 = fwrite(__s_00,1,__n,__s);
      if (sVar3 != __n) {
        if ((_open != (char *)0x0) && ('\x01' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"SwlProdCopyFile");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840," error writing file: ");
            dlt_user_log_write_string(auStack_840,param_2);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        fclose(__s);
        sfi_RemoveFile(param_2);
        __s = (FILE *)0x0;
        goto LAB_00029050;
      }
      _Var5 = _Var5 - sVar3;
    } while (_Var5 != 0);
    pvVar4 = (void *)0x1;
  }
LAB_00028db4:
  fclose(__stream);
LAB_00028dbc:
  if (__s != (FILE *)0x0) {
    sfi_SyncFileToDisk(__s,param_2);
    fclose(__s);
  }
  if (__s_00 != (void *)0x0) {
    free(__s_00);
  }
  if (((pvVar4 == (void *)0x1) && (_open != (char *)0x0)) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
      dlt_user_log_write_string(auStack_840,"SwlProdCopyFile");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840," all data written with success to file: ");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return pvVar4;
}



//==== dlsImportCRL @ 000292f8 size=1204

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void dlsImportCRL(char *param_1,undefined4 param_2)

{
  int iVar1;
  DIR *pDVar2;
  dirent *pdVar3;
  char acStack_d44 [512];
  char acStack_b44 [772];
  undefined1 auStack_840 [2076];
  
  memset(acStack_d44,0,0x200);
  memset(acStack_b44,0,0x301);
  pkim_crlMgrInit();
  if (param_1 == (char *)0x0) {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsImportCRL");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"NULL input paramater");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else {
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsImportCRL");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"called for folder:");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar1 = dlsGetParamsFromOpenSSLConfig(3,acStack_b44,0x301);
    if (iVar1 == 1) {
      pDVar2 = opendir(acStack_b44);
      if (pDVar2 == (DIR *)0x0) {
        if ((_open != (char *)0x0) && ('\x02' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsImportCRL");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840,"Failed to open CRL directory: ");
            dlt_user_log_write_string(auStack_840,acStack_b44);
            dlt_user_log_write_string(auStack_840,". Try to create it!");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar1 = sfi_createFolderStructure(acStack_b44,0,0x1f9);
        if (iVar1 != 1) goto LAB_00029534;
      }
      else {
        closedir(pDVar2);
      }
      pDVar2 = opendir(param_1);
      if (pDVar2 != (DIR *)0x0) {
        while( true ) {
          pdVar3 = readdir(pDVar2);
          if (pdVar3 == (dirent *)0x0) break;
          if (((pdVar3->d_type & 0xfd) == 8) && (iVar1 = FUN_00026c10(pdVar3->d_name), iVar1 == 1))
          {
            iVar1 = snprintf(acStack_d44,0x200,"%s/%s",param_1,pdVar3->d_name);
            if (iVar1 < 0x200) {
              pkim_crlCopyToStore(acStack_d44,param_1,param_2);
            }
            else if (((_open != (char *)0x0) && ('\x01' < *_open)) &&
                    (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2), 0 < iVar1)) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
              dlt_user_log_write_string(auStack_840,"dlsImportCRL");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840," snprintf fails! pstrCertificatesPath:");
              dlt_user_log_write_string(auStack_840,param_1);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        if ((_open != (char *)0x0) && ('\x04' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,5);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsImportCRL");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840,"No (more) entries available!");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        closedir(pDVar2);
        pkim_crlMgrDeinit();
        return;
      }
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsImportCRL");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"Failed to open directory:");
          dlt_user_log_write_string(auStack_840,param_1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
  }
LAB_00029534:
  pkim_crlMgrDeinit();
  return;
}



//==== dlsCheckFileForMIMEHeader @ 0002981c size=896

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 dlsCheckFileForMIMEHeader(char *param_1)

{
  int iVar1;
  ssize_t sVar2;
  int *piVar3;
  char *pcVar4;
  char local_840 [4];
  char acStack_83c [4];
  char acStack_838 [4];
  undefined1 local_834;
  undefined1 auStack_830 [2076];
  
  local_840[0] = 'M';
  local_840[1] = 'I';
  local_840[2] = 'M';
  local_840[3] = 'E';
  acStack_83c[0] = '-';
  acStack_83c[1] = 'V';
  acStack_83c[2] = 'e';
  acStack_83c[3] = 'r';
  acStack_838[0] = 's';
  acStack_838[1] = 'i';
  acStack_838[2] = 'o';
  acStack_838[3] = 'n';
  local_834 = 0;
  if ((_open != (char *)0x0) && ('\x04' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"SWL:PDXT_S: ");
      dlt_user_log_write_string(auStack_830,"dlsCheckFileForMIMEHeader");
      dlt_user_log_write_string(auStack_830,": ");
      dlt_user_log_write_string(auStack_830,"...called");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  if (param_1 == (char *)0x0) {
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_830,"dlsCheckFileForMIMEHeader");
        dlt_user_log_write_string(auStack_830,": ");
        dlt_user_log_write_string(auStack_830,"pstrFilePathName -> NULL");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    iVar1 = open(param_1,0);
    if (iVar1 == -1) {
      if ((_open != (char *)0x0) && ('\x01' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_830,"dlsCheckFileForMIMEHeader");
          dlt_user_log_write_string(auStack_830,": ");
          dlt_user_log_write_string(auStack_830,"Cannot open input file: ");
          dlt_user_log_write_string(auStack_830,param_1);
          dlt_user_log_write_finish(auStack_830);
        }
      }
    }
    else {
      sVar2 = read(iVar1,local_840,0xc);
      close(iVar1);
      if (sVar2 < 1) {
        if ((_open != (char *)0x0) && ('\x01' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_830,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_830,"dlsCheckFileForMIMEHeader");
            dlt_user_log_write_string(auStack_830,": ");
            dlt_user_log_write_string(auStack_830,"Cannot read bytes from input file! errno: ");
            piVar3 = __errno_location();
            pcVar4 = strerror(*piVar3);
            dlt_user_log_write_string(auStack_830,pcVar4);
            dlt_user_log_write_finish(auStack_830);
          }
        }
      }
      else {
        local_840[sVar2] = '\0';
        iVar1 = strcmp(local_840,"MIME-Version");
        if (iVar1 == 0) {
          return 1;
        }
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_830,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_830,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_830,"dlsCheckFileForMIMEHeader");
            dlt_user_log_write_string(auStack_830,": ");
            dlt_user_log_write_string(auStack_830,"Invalid header found: ");
            dlt_user_log_write_string(auStack_830,local_840);
            dlt_user_log_write_finish(auStack_830);
          }
        }
      }
    }
  }
  return 0;
}



//==== dlsVerifyDecrypt @ 00029bfc size=1940

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

bool dlsVerifyDecrypt(int param_1,char *param_2,uint param_3,undefined4 param_4,undefined4 param_5,
                     undefined4 param_6)

{
  int iVar1;
  uint uVar2;
  char *pcVar3;
  bool bVar4;
  char acStack_b44 [772];
  undefined1 auStack_840 [2076];
  
  memset(acStack_b44,0,0x301);
  if (param_2 == (char *)0x0 || param_1 == 0) {
    if (_open == (char *)0x0) {
      return false;
    }
    if (*_open < '\x02') {
      return false;
    }
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
      dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840," Invalid input pointers");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else {
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"...called for file: ");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar1 = dlsCheckFileForMIMEHeader(param_1);
    uVar2 = 0x301;
    if (param_3 < 0x301) {
      uVar2 = param_3;
    }
    if (iVar1 == 1) {
      if (((_open != (char *)0x0) && ('\x03' < *_open)) &&
         (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"Check if the file is signed first. Try Verifying...")
        ;
        dlt_user_log_write_finish(auStack_840);
      }
      iVar1 = secVerifySignature(param_1,0,param_5,param_6,acStack_b44,uVar2,0);
      if (iVar1 != 1) {
        if (((_open != (char *)0x0) && ('\x02' < *_open)) &&
           (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,3), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string
                    (auStack_840,"Verify Signature failed in binary mode. Trying text/plain.");
          dlt_user_log_write_finish(auStack_840);
        }
        FUN_00026b2c(3);
        iVar1 = secVerifySignature(param_1,0,param_5,param_6,acStack_b44,uVar2,1);
        if (iVar1 != 1) goto LAB_00029e28;
      }
      iVar1 = dlsCheckFileForMIMEHeader(acStack_b44);
      if (iVar1 == 1) {
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string
                      (auStack_840,"Check if the file is also encrypted? Try Decrypting...");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar1 = secAsymDecryptFile(acStack_b44,param_4,param_2,param_3,0x80);
        bVar4 = iVar1 == 1;
        iVar1 = remove(acStack_b44);
        if (iVar1 == 0) {
          if (_open == (char *)0x0) {
            return bVar4;
          }
          if (*_open < '\x04') {
            return bVar4;
          }
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
          if (iVar1 < 1) goto LAB_00029ccc;
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
          dlt_user_log_write_string(auStack_840,": ");
          pcVar3 = " deleted file: ";
        }
        else {
          if (_open == (char *)0x0) {
            return bVar4;
          }
          if (*_open < '\x03') {
            return bVar4;
          }
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
          if (iVar1 < 1) goto LAB_00029ccc;
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
          dlt_user_log_write_string(auStack_840,": ");
          pcVar3 = " failed to delete file: ";
        }
        dlt_user_log_write_string(auStack_840,pcVar3);
        dlt_user_log_write_string(auStack_840,acStack_b44);
        dlt_user_log_write_finish(auStack_840);
        goto LAB_00029ccc;
      }
      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"File in plain text");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      uVar2 = snprintf(param_2,param_3,"%s",acStack_b44);
      bVar4 = true;
      if (uVar2 < param_3) goto LAB_00029ccc;
      if (_open == (char *)0x0) {
        return false;
      }
      if (*_open < '\x02') {
        return false;
      }
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840," snprintf fails! pstrOutputPlainFilePathName: ");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    else {
      if (_open == (char *)0x0) {
        return false;
      }
      if ('\x04' < *_open) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"File doesn\'t contain a MIME header.");
          dlt_user_log_write_finish(auStack_840);
        }
      }
LAB_00029e28:
      if ((_open == (char *)0x0) || (*_open < '\x04')) {
        return false;
      }
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"File is not encrypted & signed. Return FALSE");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  bVar4 = false;
LAB_00029ccc:
  if (_open == (char *)0x0) {
    return bVar4;
  }
  if (*_open < '\x04') {
    return bVar4;
  }
  iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
  if (iVar1 < 1) {
    return bVar4;
  }
  dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
  dlt_user_log_write_string(auStack_840,"dlsVerifyDecrypt");
  dlt_user_log_write_string(auStack_840,": ");
  dlt_user_log_write_string(auStack_840,".. return ");
  dlt_user_log_write_bool(auStack_840,bVar4);
  dlt_user_log_write_finish(auStack_840);
  return bVar4;
}



//==== dlsDecryptVerify @ 0002a45c size=2484

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

bool dlsDecryptVerify(int param_1,char *param_2,uint param_3,char *param_4,undefined4 param_5,
                     undefined4 param_6)

{
  int iVar1;
  FILE *__stream;
  uint uVar2;
  char *pcVar3;
  char cVar4;
  bool bVar5;
  char acStack_b44 [772];
  undefined1 auStack_840 [2076];
  
  memset(acStack_b44,0,0x301);
  if (param_2 == (char *)0x0 || param_1 == 0) {
    if ((_open == (char *)0x0) || (*_open < '\x02')) {
      return false;
    }
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
      dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840," Invalid input pointers");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else {
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"...called for file: ");
        dlt_user_log_write_string(auStack_840,param_1);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    uVar2 = 0x301;
    if (param_3 < 0x301) {
      uVar2 = param_3;
    }
    cVar4 = '\x05';
    do {
      if (param_4 == (char *)0x0) {
LAB_0002a83c:
        if ((_open != (char *)0x0) && ('\x02' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsWaitEncKeyAvailability");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840,"Encryption key temporarily not accessible! ...");
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      else {
        __stream = fopen(param_4,"r");
        if (__stream != (FILE *)0x0) {
          if ((_open != (char *)0x0) && ('\x03' < *_open)) {
            iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
              dlt_user_log_write_string(auStack_840,"dlsCheckFileAccess");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840," opened file: ");
              dlt_user_log_write_string(auStack_840,param_4);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          fclose(__stream);
          break;
        }
        if ((_open != (char *)0x0) && ('\x01' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsCheckFileAccess");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840," failed to open file ");
            dlt_user_log_write_string(auStack_840,param_4);
            dlt_user_log_write_finish(auStack_840);
          }
          goto LAB_0002a83c;
        }
      }
      cVar4 = cVar4 + -1;
      sleep(5);
    } while (cVar4 != '\0');
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"Check if the file is encrypted. Try Decrypting...");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    iVar1 = secAsymDecryptFile(param_1,param_4,acStack_b44,uVar2,0x80);
    if (iVar1 == 1) {
      iVar1 = dlsCheckFileForMIMEHeader(acStack_b44);
      if (iVar1 == 1) {
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string
                      (auStack_840,"Check if the file is also signed. Try Verifying...");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar1 = secVerifySignature(acStack_b44,0,param_5,param_6,param_2,param_3,0);
        bVar5 = true;
        if (iVar1 != 1) {
          if ((_open != (char *)0x0) && ('\x02' < *_open)) {
            iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
              dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string
                        (auStack_840,"Verify Signature failed in binary mode. Trying text/plain.");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          FUN_00026b2c(3);
          iVar1 = secVerifySignature(acStack_b44,0,param_5,param_6,param_2,param_3,1);
          bVar5 = iVar1 == 1;
        }
        iVar1 = remove(acStack_b44);
        if (iVar1 == 0) {
          if (_open == (char *)0x0) {
            return bVar5;
          }
          if (*_open < '\x04') {
            return bVar5;
          }
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
          if (iVar1 < 1) goto LAB_0002a52c;
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
          dlt_user_log_write_string(auStack_840,": ");
          pcVar3 = " deleted file: ";
        }
        else {
          if (_open == (char *)0x0) {
            return bVar5;
          }
          if (*_open < '\x03') {
            return bVar5;
          }
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
          if (iVar1 < 1) goto LAB_0002a52c;
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
          dlt_user_log_write_string(auStack_840,": ");
          pcVar3 = " failed to delete file: ";
        }
        dlt_user_log_write_string(auStack_840,pcVar3);
        dlt_user_log_write_string(auStack_840,acStack_b44);
        dlt_user_log_write_finish(auStack_840);
        goto LAB_0002a52c;
      }
      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
          dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string(auStack_840,"File in plain text");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      uVar2 = snprintf(param_2,param_3,"%s",acStack_b44);
      if (uVar2 < param_3) {
        bVar5 = true;
        goto LAB_0002a52c;
      }
      if (_open == (char *)0x0) {
        return false;
      }
      if (*_open < '\x02') {
        return false;
      }
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840," snprintf fails! pstrOutputPlainFilePathName: ");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    else {
      if (iVar1 == -2) {
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string(auStack_840," delete file: ");
            dlt_user_log_write_string(auStack_840,param_4);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        sfi_RemoveFile(param_4);
      }
      if (_open == (char *)0x0) {
        return false;
      }
      if (*_open < '\x04') {
        return false;
      }
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"File is not signed & encrypted. Return FALSE");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  bVar5 = false;
LAB_0002a52c:
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
      dlt_user_log_write_string(auStack_840,"dlsDecryptVerify");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,".. return ");
      dlt_user_log_write_bool(auStack_840,bVar5);
      dlt_user_log_write_finish(auStack_840);
      return bVar5;
    }
  }
  return bVar5;
}



//==== dlsComputeFileHash @ 0002af10 size=1532

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 dlsComputeFileHash(char *param_1,char *param_2,uint param_3)

{
  int iVar1;
  FILE *__stream;
  size_t len;
  int iVar2;
  char *pcVar3;
  byte *pbVar4;
  uint uVar5;
  undefined4 uVar6;
  bool bVar7;
  byte bStack_d29;
  int local_d28;
  int iStack_d24;
  int iStack_d20;
  int iStack_d1c;
  int iStack_d18;
  int iStack_d14;
  int iStack_d10;
  undefined4 local_d0c;
  stat sStack_d08;
  SHA256_CTX SStack_cb0;
  undefined1 auStack_c40 [1024];
  undefined1 auStack_840 [2076];
  
  if (param_1 == (char *)0x0) {
    if (_open == (char *)0x0) {
      return 0;
    }
    if (*_open < '\x02') {
      return 0;
    }
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (iVar1 < 1) {
      return 0;
    }
    dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
    dlt_user_log_write_string(auStack_840,"dlsComputeFileHash");
    dlt_user_log_write_string(auStack_840,": ");
    dlt_user_log_write_string(auStack_840,"Err @ NULL param: strFileName");
    dlt_user_log_write_finish(auStack_840);
    return 0;
  }
  local_d28 = __xstat(3,param_1,&sStack_d08);
  if (local_d28 != 0) {
    if (_open == (char *)0x0) {
      return 0;
    }
    if (*_open < '\x02') {
      return 0;
    }
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (iVar1 < 1) {
      return 0;
    }
    dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
    dlt_user_log_write_string(auStack_840,"dlsComputeFileHash");
    dlt_user_log_write_string(auStack_840,": ");
    pcVar3 = "Err @ Failed to stat() file:";
LAB_0002b13c:
    dlt_user_log_write_string(auStack_840,pcVar3);
    dlt_user_log_write_string(auStack_840,param_1);
    dlt_user_log_write_finish(auStack_840);
    return 0;
  }
  __stream = fopen(param_1,"r");
  if (__stream == (FILE *)0x0) {
    if (_open == (char *)0x0) {
      return 0;
    }
    if (*_open < '\x02') {
      return 0;
    }
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (iVar1 < 1) {
      return 0;
    }
    dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
    dlt_user_log_write_string(auStack_840,"dlsComputeFileHash");
    dlt_user_log_write_string(auStack_840,": ");
    pcVar3 = "Err @ Failed to read from file:";
    goto LAB_0002b13c;
  }
  iStack_d24 = local_d28;
  iStack_d20 = local_d28;
  iStack_d1c = local_d28;
  iStack_d18 = local_d28;
  iStack_d14 = local_d28;
  iStack_d10 = local_d28;
  local_d0c = local_d28;
  if (param_3 < 0x41) {
    if (_open != (char *)0x0) {
      if (*_open < '\x02') {
        uVar6 = 0;
        goto LAB_0002b0ac;
      }
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
        dlt_user_log_write_string(auStack_840,"dlsComputeHash");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840,"dwHashComputedSize too small: ");
        dlt_user_log_write_uint32(auStack_840,param_3);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else {
    iVar1 = SHA256_Init(&SStack_cb0);
    if (iVar1 != 0) {
      memset(auStack_c40,0,0x400);
      bVar7 = true;
      uVar5 = 0;
      iVar1 = 0;
      do {
        len = fread(auStack_c40,1,0x400,__stream);
        if (len == 0) {
          if ((_open != (char *)0x0) && ('\x03' < *_open)) {
            iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
            if (0 < iVar2) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
              dlt_user_log_write_string(auStack_840,"dlsReadFileHash");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840,"Info @ fread(uReadBytes==0:EOF):uTotalBytes=");
              dlt_user_log_write_uint32(auStack_840,uVar5);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        else {
          uVar5 = uVar5 + len;
          iVar1 = SHA256_Update(&SStack_cb0,auStack_c40,len);
          bVar7 = iVar1 != 0;
        }
        if ((uint)sStack_d08.st_size <= uVar5) {
          if ((iVar1 == 0) || (uVar5 == sStack_d08.st_size)) goto LAB_0002b42c;
          goto LAB_0002b368;
        }
      } while (iVar1 != 0 && len != 0);
      if (iVar1 == 0) {
LAB_0002b42c:
        if (bVar7) {
          iVar1 = SHA256_Final((uchar *)&local_d28,&SStack_cb0);
          if (iVar1 != 0) {
            pbVar4 = &bStack_d29;
            pcVar3 = param_2;
            do {
              pbVar4 = pbVar4 + 1;
              sprintf(pcVar3,"%02x",(uint)*pbVar4);
              pcVar3 = pcVar3 + 2;
            } while (pbVar4 != (byte *)((int)&local_d0c + 3));
            param_2[0x40] = '\0';
            uVar6 = 1;
            goto LAB_0002b0ac;
          }
          if ((_open != (char *)0x0) && ('\x01' < *_open)) {
            iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
              dlt_user_log_write_string(auStack_840,"dlsComputeHash");
              dlt_user_log_write_string(auStack_840,": ");
              dlt_user_log_write_string(auStack_840,"Err @ SHA256_Final()");
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
      }
      else {
LAB_0002b368:
        if ((_open != (char *)0x0) && ('\x01' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"SWL:PDXT_S: ");
            dlt_user_log_write_string(auStack_840,"dlsReadFileHash");
            dlt_user_log_write_string(auStack_840,": ");
            dlt_user_log_write_string
                      (auStack_840,"Failed to read the entire file! Read: uTotalBytes=");
            dlt_user_log_write_uint32(auStack_840,uVar5);
            dlt_user_log_write_string(auStack_840," Expected: sts_buf.st_size=");
            dlt_user_log_write_uint32(auStack_840,sStack_d08.st_size);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
    }
  }
  uVar6 = 0;
LAB_0002b0ac:
  fclose(__stream);
  return uVar6;
}



//==== SwlSearchSubstring @ 0002b590 size=132

undefined1 SwlSearchSubstring(char *param_1,char *param_2,int *param_3)

{
  char cVar1;
  size_t __n;
  int iVar2;
  char cVar3;
  int iVar4;
  
  __n = strlen(param_2);
  iVar4 = 0;
  *param_3 = 0;
  cVar3 = *param_1;
  if (cVar3 != '\0') {
    cVar1 = *param_2;
    do {
      if ((cVar1 == cVar3) && (iVar2 = strncmp(param_1,param_2,__n), iVar2 == 0)) {
        *param_3 = iVar4;
        return 1;
      }
      cVar3 = param_1[1];
      iVar4 = iVar4 + 1;
      param_1 = param_1 + 1;
    } while (cVar3 != '\0');
  }
  return 0;
}



//==== SwlProdCopyBytes @ 0002b614 size=104

undefined4 SwlProdCopyBytes(int param_1,int *param_2,void *param_3,uint param_4,uint *param_5)

{
  if (*param_5 < param_4) {
    return 0;
  }
  if (param_4 == 0) {
    return 1;
  }
  memcpy((void *)(param_1 + *param_2),param_3,param_4);
  *param_2 = *param_2 + param_4;
  *param_5 = *param_5 - param_4;
  return 1;
}



//==== SwlProdStrReplace @ 0002b67c size=456

uint SwlProdStrReplace(char *param_1,char *param_2,char *param_3,char *param_4,size_t param_5)

{
  int iVar1;
  size_t sVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  undefined1 *puVar7;
  char *pcVar8;
  int aiStack_68 [2];
  undefined1 auStack_60 [4];
  uint local_5c;
  int *local_58;
  size_t local_54;
  char *local_50;
  size_t local_4c;
  size_t local_48;
  char *local_44;
  char *local_40;
  char *local_3c;
  int local_34;
  int local_30;
  int local_2c [2];
  
  local_2c[0] = param_5 - 1;
  iVar1 = -(param_5 + 7 & 0xfffffff8);
  puVar7 = auStack_60 + iVar1;
  local_30 = 0;
  local_50 = param_4;
  local_44 = param_2;
  local_40 = param_3;
  local_3c = param_1;
  local_4c = strlen(param_1);
  local_54 = strlen(local_44);
  local_48 = strlen(local_40);
  if (param_5 != 0) {
    uVar5 = SwlSearchSubstring(local_3c,local_44,&local_34);
  }
  else {
    uVar5 = 0;
  }
  uVar4 = (uint)(param_5 != 0);
  local_58 = &local_34;
  iVar6 = 0;
  do {
    pcVar8 = local_3c + iVar6;
    do {
      iVar3 = local_34;
      if (uVar5 != 1 || uVar4 != 1) {
        if (uVar4 == 1) {
          pcVar8 = local_3c + iVar6;
          iVar6 = local_4c - iVar6;
          *(int **)((int)aiStack_68 + iVar1) = local_2c;
          uVar5 = SwlProdCopyBytes(puVar7,&local_30,pcVar8,iVar6);
          puVar7[local_30] = 0;
          snprintf(local_50,param_5,"%s",puVar7);
          return uVar5;
        }
        return uVar4;
      }
      *(int **)((int)aiStack_68 + iVar1) = local_2c;
      uVar4 = SwlProdCopyBytes(puVar7,&local_30,pcVar8,iVar3 - iVar6);
      sVar2 = local_48;
      uVar5 = 1;
    } while (uVar4 != 1);
    *(int **)((int)aiStack_68 + iVar1) = local_2c;
    local_5c = uVar4;
    uVar4 = SwlProdCopyBytes(puVar7,&local_30,local_40,sVar2);
    if (uVar4 == 1) {
      iVar6 = iVar3 + local_54;
      uVar5 = SwlSearchSubstring(local_3c + iVar6,local_44,&local_34);
      local_34 = local_34 + iVar6;
    }
    else {
      uVar5 = local_5c;
      iVar6 = iVar3;
    }
  } while( true );
}



//==== SwlProdPrintOnUART @ 0002b848 size=140

void SwlProdPrintOnUART(char *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  char local_418 [1024];
  undefined4 uStack_c;
  undefined4 uStack_8;
  undefined4 uStack_4;
  
  local_418[0] = '\0';
  local_418[1] = '\0';
  local_418[2] = '\0';
  local_418[3] = '\0';
  uStack_c = param_2;
  uStack_8 = param_3;
  uStack_4 = param_4;
  memset(local_418 + 4,0,0x3fc);
  vsnprintf(local_418,0x400,param_1,&uStack_c);
  printf("pExt: %s\n",local_418);
  fflush(stdout);
  return;
}



//==== FUN_0002b8e0 @ 0002b8e0 size=1332

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0002b8e0(undefined4 param_1,int param_2,int param_3)

{
  ulong e;
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  int local_944;
  ulong local_940;
  undefined4 local_93c;
  char acStack_938 [256];
  undefined1 auStack_838 [2072];
  
  local_944 = 0;
  local_940 = 0;
  local_93c = 0;
  iVar1 = curl_easy_getinfo(param_1,0x200002,&local_944);
  if (((iVar1 == 0) && (local_944 == 200)) && (param_2 == 1)) {
    iVar1 = curl_easy_getinfo(param_1,0x100012,&local_93c);
    if (iVar1 == 0) {
      uVar3 = SWLProcessMIMESrvResponse
                        (local_93c,"/tmp/srvResponse.txt",*(undefined4 *)(param_3 + 0x14));
      return uVar3;
    }
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"SWL:RLK: ");
        dlt_user_log_write_string(auStack_838,"SwlProcessCURLResult");
        dlt_user_log_write_string(auStack_838,": ");
        dlt_user_log_write_string(auStack_838," CURL: HTTP content type cannot be retrieved");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else {
    if ((_open != (char *)0x0) && ('\x01' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"SWL:RLK: ");
        dlt_user_log_write_string(auStack_838,"SwlProcessCURLResult");
        dlt_user_log_write_string(auStack_838,": ");
        dlt_user_log_write_string(auStack_838," Curl cannot be performed! HTTP Response code =[");
        dlt_user_log_write_int(auStack_838,local_944);
        dlt_user_log_write_string(auStack_838,"], curlResult =[");
        dlt_user_log_write_int(auStack_838,iVar1);
        dlt_user_log_write_string(auStack_838,"], bCurlEasyPerformRet =[");
        dlt_user_log_write_bool(auStack_838,param_2);
        dlt_user_log_write_string(auStack_838,"]");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    iVar1 = curl_easy_getinfo(param_1,0x20000d,&local_940);
    if (iVar1 == 0) {
      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"SWL:RLK: ");
          dlt_user_log_write_string(auStack_838,"SwlProcessCURLResult");
          dlt_user_log_write_string(auStack_838,": ");
          dlt_user_log_write_string
                    (auStack_838," curl_easy_getinfo returned CURLINFO_SSL_VERIFYRESULT= ");
          dlt_user_log_write_int(auStack_838,local_940);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      e = local_940;
      if (local_940 == 0x14094415) {
        if ((_open != (char *)0x0) && ('\x03' < *_open)) {
          iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"SWL:RLK: ");
            dlt_user_log_write_string(auStack_838,"SwlCheckBadCertificate");
            dlt_user_log_write_string(auStack_838,": ");
            dlt_user_log_write_string
                      (auStack_838,
                       " License server returned \"sslv3 alert certificate expired\" with ovip_cert.pem. Try to renew ovip certificate! "
                      );
            dlt_user_log_write_finish(auStack_838);
          }
        }
        gb_TryToGetNewOvipCert = 1;
        return 0;
      }
      if (local_940 == 0x14094414) {
        if (_open == (char *)0x0) {
          gb_TryToGetNewOvipCert = 1;
          return 0;
        }
        if (*_open < '\x04') {
          gb_TryToGetNewOvipCert = 1;
          return 0;
        }
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
        if (iVar1 < 1) {
          gb_TryToGetNewOvipCert = 1;
          return 0;
        }
        dlt_user_log_write_string(auStack_838,"SWL:RLK: ");
        dlt_user_log_write_string(auStack_838,"SwlCheckBadCertificate");
        dlt_user_log_write_string(auStack_838,": ");
        dlt_user_log_write_string
                  (auStack_838,
                   " License server returned \"sslv3 alert certificate revoked\" with ovip_cert.pem. Try to renew ovip certificate! "
                  );
        dlt_user_log_write_finish(auStack_838);
        gb_TryToGetNewOvipCert = 1;
        return 0;
      }
      memset(acStack_938,0,0x100);
      ERR_error_string_n(e,acStack_938,0x100);
      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"SWL:RLK: ");
          dlt_user_log_write_string(auStack_838,"SwlCheckBadCertificate");
          dlt_user_log_write_string(auStack_838,": ");
          dlt_user_log_write_string(auStack_838," License server returned: [");
          dlt_user_log_write_string(auStack_838,acStack_938);
          dlt_user_log_write_string(auStack_838,&DAT_0002edf0);
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
    else if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_838,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"SWL:RLK: ");
        dlt_user_log_write_string(auStack_838,"SwlProcessCURLResult");
        dlt_user_log_write_string(auStack_838,": ");
        dlt_user_log_write_string
                  (auStack_838," Cannot curl_easy_getinfo for CURLINFO_SSL_VERIFYRESULT! ");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  return 0;
}



//==== FUN_0002c65c @ 0002c65c size=196

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0002c65c(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  iVar1 = pkim_cmDeactivateConnection(5);
  if (iVar1 == 0) {
    if (((_open != (char *)0x0) && ('\x02' < *_open)) &&
       (iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_820,3), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_820,"SWL:RLK: ");
      dlt_user_log_write_string(auStack_820,"SwlDeactivateInternetConnection");
      dlt_user_log_write_string(auStack_820,": ");
      dlt_user_log_write_string(auStack_820," Failed to deactivate the connection! ");
      dlt_user_log_write_finish(auStack_820);
      pkim_cmDeinit();
      return;
    }
  }
  pkim_cmDeinit();
  return;
}



//==== SwlGetRemoteEncryptionKey @ 0002c738 size=1904

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int SwlGetRemoteEncryptionKey
              (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
              undefined4 param_5,char *param_6)

{
  int iVar1;
  int iVar2;
  char *pcVar3;
  int local_844;
  undefined1 auStack_840 [2072];
  undefined4 local_10;
  undefined4 uStack_c;
  undefined4 uStack_8;
  undefined4 uStack_4;
  
  local_844 = 3;
  local_10 = param_1;
  uStack_c = param_2;
  uStack_8 = param_3;
  uStack_4 = param_4;
  if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
      dlt_user_log_write_string(auStack_840,"SwlGetRemoteEncryptionKey");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"...called ");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar1 = pkim_cmInit();
  if (iVar1 == 0) {
    if (_open == (char *)0x0) {
      return 0;
    }
    if (*_open < '\x03') {
      return 0;
    }
    iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
    if (iVar1 < 1) {
      return 0;
    }
    dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
    dlt_user_log_write_string(auStack_840,"SwlActivateInternetConnection");
    dlt_user_log_write_string(auStack_840,": ");
    dlt_user_log_write_string(auStack_840," Cannot initialize the connection! ");
    dlt_user_log_write_finish(auStack_840);
    return 0;
  }
  if (iVar1 != 1) {
    return iVar1;
  }
  iVar1 = pkim_cmActivateConnection(5);
  if (iVar1 == 0) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
        dlt_user_log_write_string(auStack_840,"SwlActivateInternetConnection");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840," Cannot activate the connection! ");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    pkim_cmDeinit();
    return 0;
  }
  if (iVar1 != 1) {
    return iVar1;
  }
  iVar1 = pkim_cmWaitForLinkUpWithTimeout(0xf);
  if (iVar1 != 0) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
        dlt_user_log_write_string(auStack_840,"SwlActivateInternetConnection");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840," Error during Internet connection! return code =");
        dlt_user_log_write_int(auStack_840,iVar1);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    FUN_0002c65c();
    return 0;
  }
  curl_global_init(3);
  gb_TryToGetNewOvipCert = '\0';
  iVar1 = pkim_ctmDownloadFileFromURL
                    (local_10,"/tmp/srvResponse.txt",param_5,&LAB_0002bea4,FUN_0002b8e0,&local_10);
  if (gb_TryToGetNewOvipCert == '\x01') {
    iVar1 = swl_dcRenewOvipCert(&local_844);
    if ((_open != (char *)0x0) && ('\x03' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
        dlt_user_log_write_string(auStack_840,"SwlGetRemoteEncryptionKey");
        dlt_user_log_write_string(auStack_840,": ");
        dlt_user_log_write_string(auStack_840," swl_dcRenewOvipCert returned [");
        dlt_user_log_write_bool(auStack_840,iVar1);
        dlt_user_log_write_string(auStack_840,"] and download status code= ");
        dlt_user_log_write_int(auStack_840,local_844);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    if ((iVar1 == 1) && (local_844 == 0)) {
      if ((_open != (char *)0x0) && ('\x03' < *_open)) {
        iVar1 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
          dlt_user_log_write_string(auStack_840,"SwlGetRemoteEncryptionKey");
          dlt_user_log_write_string(auStack_840,": ");
          dlt_user_log_write_string
                    (auStack_840,
                     " OVIP certificate retrieved with SUCCESS! Retry to get license.key from server! "
                    );
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar1 = pkim_ctmDownloadFileFromURL
                        (local_10,"/tmp/srvResponse.txt",param_5,&LAB_0002bea4,FUN_0002b8e0,
                         &local_10);
    }
    else {
      iVar1 = 0;
    }
  }
  curl_global_cleanup();
  iVar2 = remove("/tmp/srvResponse.txt");
  if (iVar2 == -1) {
    if ((_open != (char *)0x0) && ('\x02' < *_open)) {
      iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
        dlt_user_log_write_string(auStack_840,"SwlGetRemoteEncryptionKey");
        dlt_user_log_write_string(auStack_840,": ");
        pcVar3 = " failed to remove: ";
        goto LAB_0002cacc;
      }
    }
  }
  else if ((_open != (char *)0x0) && ('\x03' < *_open)) {
    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
      dlt_user_log_write_string(auStack_840,"SwlGetRemoteEncryptionKey");
      dlt_user_log_write_string(auStack_840,": ");
      pcVar3 = " removed: ";
LAB_0002cacc:
      dlt_user_log_write_string(auStack_840,pcVar3);
      dlt_user_log_write_string(auStack_840,"/tmp/srvResponse.txt");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (iVar1 != 0) goto LAB_0002ca54;
  if ((_open != (char *)0x0) && ('\x01' < *_open)) {
    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,2);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
      dlt_user_log_write_string(auStack_840,"SwlGetRemoteEncryptionKey");
      dlt_user_log_write_string(auStack_840,": ");
      dlt_user_log_write_string(auStack_840,"Downloading file from URL: ");
      dlt_user_log_write_string(auStack_840,local_10);
      dlt_user_log_write_string(auStack_840," failed!");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar2 = remove(param_6);
  if (iVar2 == -1) {
    if ((_open == (char *)0x0) || (*_open < '\x03')) goto LAB_0002ca54;
    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,3);
    if (iVar2 < 1) goto LAB_0002ca54;
    dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
    dlt_user_log_write_string(auStack_840,"SwlGetRemoteEncryptionKey");
    dlt_user_log_write_string(auStack_840,": ");
    pcVar3 = " failed to remove: ";
  }
  else {
    if ((_open == (char *)0x0) || (*_open < '\x04')) goto LAB_0002ca54;
    iVar2 = dlt_user_log_write_start(&SwlCtx,auStack_840,4);
    if (iVar2 < 1) goto LAB_0002ca54;
    dlt_user_log_write_string(auStack_840,"SWL:RLK: ");
    dlt_user_log_write_string(auStack_840,"SwlGetRemoteEncryptionKey");
    dlt_user_log_write_string(auStack_840,": ");
    pcVar3 = " removed: ";
  }
  dlt_user_log_write_string(auStack_840,pcVar3);
  dlt_user_log_write_string(auStack_840,param_6);
  dlt_user_log_write_finish(auStack_840);
LAB_0002ca54:
  FUN_0002c65c();
  return iVar1;
}



//==== _fini @ 0002cf88 size=8

void _fini(void)

{
  return;
}



