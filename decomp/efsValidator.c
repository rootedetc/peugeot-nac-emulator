// decompiled from: efsValidator arch=ARM/little/32/v8
//==== _init @ 0000aa0c size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_0000bad8();
  return iVar1;
}



//==== entry @ 0000ba9c size=48

void processEntry entry(undefined4 param_1,undefined4 param_2,undefined1 param_3)

{
  __libc_start_main(&LAB_0000b1b8,param_2,&param_3,FUN_00011534,&DAT_00011598,param_1);
                    /* WARNING: Subroutine does not return */
  abort();
}



//==== FUN_0000bad8 @ 0000bad8 size=40

/* WARNING: Removing unreachable block (ram,0x0000baec) */

void FUN_0000bad8(void)

{
  __gmon_start__();
  return;
}



//==== FUN_0000bafc @ 0000bafc size=52

/* WARNING: Removing unreachable block (ram,0x0000bb28) */
/* WARNING: Removing unreachable block (ram,0x0000bb18) */

void FUN_0000bafc(void)

{
  return;
}



//==== _FINI_0 @ 0000bb74 size=40

void _FINI_0(void)

{
  if (DAT_0001af18 == '\0') {
    FUN_0000bafc();
    DAT_0001af18 = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 0000bb9c size=116

/* WARNING: Removing unreachable block (ram,0x0000bb5c) */
/* WARNING: Removing unreachable block (ram,0x0000bb68) */
/* WARNING: Removing unreachable block (ram,0x0000bbc4) */
/* WARNING: Removing unreachable block (ram,0x0000bb6c) */

void _INIT_0(void)

{
  return;
}



//==== FUN_0000bbfc @ 0000bbfc size=112

void FUN_0000bbfc(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-diag-dtc-state-changed",*param_1,2,8,g_signal_accumulator_true_handled,0,
               g_cclosure_marshal_generic,0x14,3,uVar1,0x10,0x10);
  return;
}



//==== FUN_0000bc6c @ 0000bc6c size=128

void FUN_0000bc6c(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_0001af1c = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_0000c03c;
  *(undefined **)(iVar1 + 0x10) = &DAT_0000bbd0;
  *(undefined **)(iVar1 + 0xc) = &DAT_0000bbd4;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(code **)(iVar1 + 0x48) = FUN_0000c300;
  *(code **)(iVar1 + 0x44) = FUN_0000c7f4;
  return;
}



//==== FUN_0000bcec @ 0000bcec size=28

void FUN_0000bcec(int param_1)

{
  g_value_unset(param_1 + 8);
  g_free(param_1);
  return;
}



//==== FUN_0000bd08 @ 0000bd08 size=128

void FUN_0000bd08(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_0001af20 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_0000d6b8;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_0000bbdc;
  *(code **)(iVar1 + 0x4c) = FUN_0000bd88;
  *(undefined **)(iVar1 + 0x50) = &DAT_0000bbf4;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_0000bbe8;
  return;
}



//==== FUN_0000bd88 @ 0000bd88 size=344

void FUN_0000bd88(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_58;
  int local_54;
  int local_50;
  
  iVar4 = DAT_0001af24;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af24 == 0) && (iVar2 = g_once_init_enter(&DAT_0001af24), iVar2 != 0)) {
    uVar1 = g_dbus_interface_skeleton_get_type();
    uVar3 = g_intern_static_string("DiagDTCRouterSkeleton");
    uVar1 = g_type_register_static_simple(uVar1,uVar3,0x98,FUN_0000bd08,0x14,FUN_0000c190,0);
    local_54 = iVar4;
    local_50 = iVar4;
    local_58 = &DAT_0000bbf8;
    DataMemoryBarrier(0xf);
    if ((DAT_0001af28 == 0) && (iVar4 = g_once_init_enter(&DAT_0001af28), iVar4 != 0)) {
      uVar3 = g_intern_static_string("DiagDTCRouter");
      uVar3 = g_type_register_static_simple(8,uVar3,0xc,FUN_0000bbfc,0,0,0);
      g_type_interface_add_prerequisite(uVar3,0x50);
      g_once_init_leave(&DAT_0001af28,uVar3);
    }
    g_type_add_interface_static(uVar1,DAT_0001af28,&local_58);
    g_once_init_leave(&DAT_0001af24,uVar1);
  }
  g_type_check_instance_cast(param_1,DAT_0001af24);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(&local_58,uVar1);
  g_variant_builder_end(&local_58);
  return;
}



//==== FUN_0000bee4 @ 0000bee4 size=340

void FUN_0000bee4(int param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  undefined *local_24;
  int local_20;
  int local_1c;
  
  iVar4 = DAT_0001af2c;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af2c == 0) && (iVar3 = g_once_init_enter(&DAT_0001af2c), iVar3 != 0)) {
    uVar1 = g_dbus_proxy_get_type();
    uVar2 = g_intern_static_string("DiagDTCRouterProxy");
    uVar2 = g_type_register_static_simple(uVar1,uVar2,0xcc,FUN_0000bc6c,0x14,FUN_0000bee4,0);
    local_20 = iVar4;
    local_1c = iVar4;
    local_24 = &DAT_0000bbd8;
    DataMemoryBarrier(0xf);
    if ((DAT_0001af28 == 0) && (iVar4 = g_once_init_enter(&DAT_0001af28), iVar4 != 0)) {
      uVar5 = g_intern_static_string("DiagDTCRouter");
      uVar5 = g_type_register_static_simple(8,uVar5,0xc,FUN_0000bbfc,0,0,0);
      g_type_interface_add_prerequisite(uVar5,0x50);
      g_once_init_leave(&DAT_0001af28,uVar5);
    }
    g_type_add_interface_static(uVar2,DAT_0001af28,&local_24);
    g_once_init_leave(&DAT_0001af2c,uVar2);
  }
  else {
    uVar1 = g_dbus_proxy_get_type();
  }
  uVar2 = g_type_instance_get_private(param_1,DAT_0001af2c);
  *(undefined4 *)(param_1 + 0x10) = uVar2;
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  g_dbus_proxy_set_interface_info(uVar1,&DAT_000115b0);
  return;
}



//==== FUN_0000c03c @ 0000c03c size=336

void FUN_0000c03c(undefined4 param_1)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined *local_24;
  int local_20;
  int local_1c;
  
  iVar1 = DAT_0001af2c;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af2c == 0) && (iVar2 = g_once_init_enter(&DAT_0001af2c), iVar2 != 0)) {
    uVar3 = g_dbus_proxy_get_type();
    uVar4 = g_intern_static_string("DiagDTCRouterProxy");
    uVar3 = g_type_register_static_simple(uVar3,uVar4,0xcc,FUN_0000bc6c,0x14,FUN_0000bee4,0);
    local_20 = iVar1;
    local_1c = iVar1;
    local_24 = &DAT_0000bbd8;
    DataMemoryBarrier(0xf);
    if ((DAT_0001af28 == 0) && (iVar1 = g_once_init_enter(&DAT_0001af28), iVar1 != 0)) {
      uVar4 = g_intern_static_string("DiagDTCRouter");
      uVar4 = g_type_register_static_simple(8,uVar4,0xc,FUN_0000bbfc,0,0,0);
      g_type_interface_add_prerequisite(uVar4,0x50);
      g_once_init_leave(&DAT_0001af28,uVar4);
    }
    g_type_add_interface_static(uVar3,DAT_0001af28,&local_24);
    g_once_init_leave(&DAT_0001af2c,uVar3);
  }
  iVar1 = g_type_check_instance_cast(param_1,DAT_0001af2c);
  g_datalist_clear(*(undefined4 *)(iVar1 + 0x10));
  iVar1 = g_type_check_class_cast(DAT_0001af1c,0x50);
  (**(code **)(iVar1 + 0x18))(param_1);
  return;
}



//==== FUN_0000c190 @ 0000c190 size=364

void FUN_0000c190(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_24;
  int local_20;
  int local_1c;
  
  iVar1 = DAT_0001af24;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af24 == 0) && (iVar4 = g_once_init_enter(&DAT_0001af24), iVar4 != 0)) {
    uVar2 = g_dbus_interface_skeleton_get_type();
    uVar3 = g_intern_static_string("DiagDTCRouterSkeleton");
    uVar2 = g_type_register_static_simple(uVar2,uVar3,0x98,FUN_0000bd08,0x14,FUN_0000c190,0);
    local_20 = iVar1;
    local_1c = iVar1;
    local_24 = &DAT_0000bbf8;
    DataMemoryBarrier(0xf);
    if ((DAT_0001af28 == 0) && (iVar1 = g_once_init_enter(&DAT_0001af28), iVar1 != 0)) {
      uVar3 = g_intern_static_string("DiagDTCRouter");
      uVar3 = g_type_register_static_simple(8,uVar3,0xc,FUN_0000bbfc,0,0,0);
      g_type_interface_add_prerequisite(uVar3,0x50);
      g_once_init_leave(&DAT_0001af28,uVar3);
    }
    g_type_add_interface_static(uVar2,DAT_0001af28,&local_24);
    g_once_init_leave(&DAT_0001af24,uVar2);
  }
  iVar1 = g_type_instance_get_private(param_1,DAT_0001af24);
  uVar2 = g_thread_functions_for_glib_use._0_4_;
  *(int *)(param_1 + 0x10) = iVar1;
  uVar2 = (*(code *)uVar2)();
  iVar4 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar1 + 0x10) = uVar2;
  uVar2 = g_main_context_get_thread_default();
  iVar1 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar4 + 0xc) = uVar2;
  if (*(int *)(iVar1 + 0xc) != 0) {
    g_main_context_ref();
  }
  return;
}



//==== FUN_0000c300 @ 0000c300 size=412

void FUN_0000c300(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  int iVar7;
  int iVar8;
  undefined1 auStack_68 [68];
  
  iVar2 = g_dbus_interface_info_lookup_signal(&DAT_000115b0,param_3);
  if (iVar2 != 0) {
    iVar3 = g_variant_n_children(param_4);
    iVar3 = iVar3 + 1;
    iVar4 = g_malloc0_n(iVar3,0x18);
    DataMemoryBarrier(0xf);
    if ((DAT_0001af28 == 0) && (iVar7 = g_once_init_enter(&DAT_0001af28), iVar7 != 0)) {
      uVar6 = g_intern_static_string("DiagDTCRouter");
      uVar6 = g_type_register_static_simple(8,uVar6,0xc,FUN_0000bbfc,0,0,0);
      g_type_interface_add_prerequisite(uVar6,0x50);
      g_once_init_leave(&DAT_0001af28,uVar6);
    }
    iVar1 = DAT_0001af28;
    iVar8 = 0;
    g_value_init(iVar4,DAT_0001af28);
    g_value_set_object(iVar4,param_1);
    g_variant_iter_init(auStack_68,param_4);
    iVar7 = iVar4;
    while( true ) {
      iVar7 = iVar7 + 0x18;
      iVar5 = g_variant_iter_next_value(auStack_68);
      if (iVar5 == 0) break;
      if (*(int *)(*(int *)(*(int *)(iVar2 + 8) + iVar8) + 0x10) == 0) {
        g_dbus_gvariant_to_gvalue(iVar5,iVar7);
      }
      else {
        g_value_init(iVar7,0x54);
        g_value_set_variant(iVar7,iVar5);
      }
      iVar8 = iVar8 + 4;
      g_variant_unref(iVar5);
    }
    uVar6 = g_signal_lookup(*(undefined4 *)(iVar2 + 0x10),iVar1);
    g_signal_emitv(iVar4,uVar6,0,0);
    if (iVar3 != 0) {
      iVar2 = 0;
      iVar7 = iVar4;
      do {
        iVar2 = iVar2 + 1;
        g_value_unset(iVar7);
        iVar7 = iVar7 + 0x18;
      } while (iVar3 != iVar2);
    }
    g_free(iVar4);
  }
  return;
}



//==== FUN_0000c4b0 @ 0000c4b0 size=136

int FUN_0000c4b0(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if ((DAT_0001af28 == 0) && (iVar1 = g_once_init_enter(&DAT_0001af28), iVar1 != 0)) {
    uVar2 = g_intern_static_string("DiagDTCRouter");
    uVar2 = g_type_register_static_simple(8,uVar2,0xc,FUN_0000bbfc,0,0,0);
    g_type_interface_add_prerequisite(uVar2,0x50);
    g_once_init_leave(&DAT_0001af28,uVar2);
  }
  return DAT_0001af28;
}



//==== FUN_0000c538 @ 0000c538 size=124

void FUN_0000c538(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0001174c,param_2,param_3);
  g_dbus_proxy_call(uVar1,"diag_dtc_state_changed",uVar2,0,0xffffffff,param_4,param_5,param_6);
  return;
}



//==== FUN_0000c5b4 @ 0000c5b4 size=84

bool FUN_0000c5b4(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_2,param_3);
  if (iVar2 != 0) {
    g_variant_get(iVar2,&DAT_0001176c);
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== FUN_0000c608 @ 0000c608 size=152

bool FUN_0000c608(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new(&DAT_0001174c,param_2,param_3);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"diag_dtc_state_changed",uVar2,0,0xffffffff,param_4,param_5);
  if (iVar3 != 0) {
    g_variant_get(iVar3,&DAT_0001176c);
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== FUN_0000c6a0 @ 0000c6a0 size=48

void FUN_0000c6a0(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new(&DAT_0001176c);
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== FUN_0000c6c4 @ 0000c6c4 size=300

int FUN_0000c6c4(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  iVar4 = DAT_0001af2c;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af2c != 0) || (iVar1 = g_once_init_enter(&DAT_0001af2c), iVar1 == 0)) {
    return DAT_0001af2c;
  }
  uVar2 = g_dbus_proxy_get_type();
  uVar3 = g_intern_static_string("DiagDTCRouterProxy");
  uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_0000bc6c,0x14,FUN_0000bee4,0);
  local_18 = iVar4;
  local_14 = iVar4;
  local_1c = &DAT_0000bbd8;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af28 == 0) && (iVar4 = g_once_init_enter(&DAT_0001af28), iVar4 != 0)) {
    uVar3 = g_intern_static_string("DiagDTCRouter");
    uVar3 = g_type_register_static_simple(8,uVar3,0xc,FUN_0000bbfc,0,0,0);
    g_type_interface_add_prerequisite(uVar3,0x50);
    g_once_init_leave(&DAT_0001af28,uVar3);
  }
  g_type_add_interface_static(uVar2,DAT_0001af28,&local_1c);
  g_once_init_leave(&DAT_0001af2c,uVar2);
  return DAT_0001af2c;
}



//==== FUN_0000c7f4 @ 0000c7f4 size=304

void FUN_0000c7f4(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_28 [2];
  undefined4 local_20 [2];
  
  uVar1 = FUN_0000c6c4();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",local_20);
  while (iVar3 = g_variant_iter_next(local_20[0],"{&sv}",local_28,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_000115b0,local_28[0]);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_28[0]);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_20[0]);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_000115b0);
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



//==== FUN_0000c924 @ 0000c924 size=428

void FUN_0000c924(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_34;
  int local_30;
  int local_2c;
  
  iVar4 = DAT_0001af2c;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af2c == 0) && (iVar1 = g_once_init_enter(&DAT_0001af2c), iVar1 != 0)) {
    uVar2 = g_dbus_proxy_get_type();
    uVar3 = g_intern_static_string("DiagDTCRouterProxy");
    uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_0000bc6c,0x14,FUN_0000bee4,0);
    local_30 = iVar4;
    local_2c = iVar4;
    local_34 = &DAT_0000bbd8;
    DataMemoryBarrier(0xf);
    if ((DAT_0001af28 == 0) && (iVar4 = g_once_init_enter(&DAT_0001af28), iVar4 != 0)) {
      uVar3 = g_intern_static_string("DiagDTCRouter");
      uVar3 = g_type_register_static_simple(8,uVar3,0xc,FUN_0000bbfc,0,0,0);
      g_type_interface_add_prerequisite(uVar3,0x50);
      g_once_init_leave(&DAT_0001af28,uVar3);
    }
    g_type_add_interface_static(uVar2,DAT_0001af28,&local_34);
    g_once_init_leave(&DAT_0001af2c,uVar2);
  }
  g_async_initable_new_async
            (DAT_0001af2c,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,
             "g-connection",param_1,"g-object-path",param_4,"g-interface-name",
             "com.contiautomotive.ssw.diag.diagDTCRouter",0);
  return;
}



//==== FUN_0000cad4 @ 0000cad4 size=220

undefined4 FUN_0000cad4(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  DataMemoryBarrier(0xf);
  if ((DAT_0001af28 == 0) && (iVar4 = g_once_init_enter(&DAT_0001af28), iVar4 != 0)) {
    uVar1 = g_intern_static_string("DiagDTCRouter");
    uVar1 = g_type_register_static_simple(8,uVar1,0xc,FUN_0000bbfc,0,0,0);
    g_type_interface_add_prerequisite(uVar1,0x50);
    g_once_init_leave(&DAT_0001af28,uVar1);
  }
  uVar1 = g_type_check_instance_cast(iVar3,DAT_0001af28);
  return uVar1;
}



//==== FUN_0000cbb0 @ 0000cbb0 size=292

void FUN_0000cbb0(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = FUN_0000c6c4();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "com.contiautomotive.ssw.diag.diagDTCRouter",0);
  if (iVar2 == 0) {
    return;
  }
  DataMemoryBarrier(0xf);
  if ((DAT_0001af28 == 0) && (iVar3 = g_once_init_enter(&DAT_0001af28), iVar3 != 0)) {
    uVar1 = g_intern_static_string("DiagDTCRouter");
    uVar1 = g_type_register_static_simple(8,uVar1,0xc,FUN_0000bbfc,0,0,0);
    g_type_interface_add_prerequisite(uVar1,0x50);
    g_once_init_leave(&DAT_0001af28,uVar1);
  }
  g_type_check_instance_cast(iVar2,DAT_0001af28);
  return;
}



//==== FUN_0000ccd4 @ 0000ccd4 size=428

void FUN_0000ccd4(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_34;
  int local_30;
  int local_2c;
  
  iVar4 = DAT_0001af2c;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af2c == 0) && (iVar1 = g_once_init_enter(&DAT_0001af2c), iVar1 != 0)) {
    uVar2 = g_dbus_proxy_get_type();
    uVar3 = g_intern_static_string("DiagDTCRouterProxy");
    uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_0000bc6c,0x14,FUN_0000bee4,0);
    local_30 = iVar4;
    local_2c = iVar4;
    local_34 = &DAT_0000bbd8;
    DataMemoryBarrier(0xf);
    if ((DAT_0001af28 == 0) && (iVar4 = g_once_init_enter(&DAT_0001af28), iVar4 != 0)) {
      uVar3 = g_intern_static_string("DiagDTCRouter");
      uVar3 = g_type_register_static_simple(8,uVar3,0xc,FUN_0000bbfc,0,0,0);
      g_type_interface_add_prerequisite(uVar3,0x50);
      g_once_init_leave(&DAT_0001af28,uVar3);
    }
    g_type_add_interface_static(uVar2,DAT_0001af28,&local_34);
    g_once_init_leave(&DAT_0001af2c,uVar2);
  }
  g_async_initable_new_async
            (DAT_0001af2c,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",
             param_1,"g-object-path",param_4,"g-interface-name",
             "com.contiautomotive.ssw.diag.diagDTCRouter",0);
  return;
}



//==== FUN_0000ce84 @ 0000ce84 size=220

undefined4 FUN_0000ce84(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  DataMemoryBarrier(0xf);
  if ((DAT_0001af28 == 0) && (iVar4 = g_once_init_enter(&DAT_0001af28), iVar4 != 0)) {
    uVar1 = g_intern_static_string("DiagDTCRouter");
    uVar1 = g_type_register_static_simple(8,uVar1,0xc,FUN_0000bbfc,0,0,0);
    g_type_interface_add_prerequisite(uVar1,0x50);
    g_once_init_leave(&DAT_0001af28,uVar1);
  }
  uVar1 = g_type_check_instance_cast(iVar3,DAT_0001af28);
  return uVar1;
}



//==== FUN_0000cf60 @ 0000cf60 size=292

void FUN_0000cf60(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = FUN_0000c6c4();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "com.contiautomotive.ssw.diag.diagDTCRouter",0);
  if (iVar2 == 0) {
    return;
  }
  DataMemoryBarrier(0xf);
  if ((DAT_0001af28 == 0) && (iVar3 = g_once_init_enter(&DAT_0001af28), iVar3 != 0)) {
    uVar1 = g_intern_static_string("DiagDTCRouter");
    uVar1 = g_type_register_static_simple(8,uVar1,0xc,FUN_0000bbfc,0,0,0);
    g_type_interface_add_prerequisite(uVar1,0x50);
    g_once_init_leave(&DAT_0001af28,uVar1);
  }
  g_type_check_instance_cast(iVar2,DAT_0001af28);
  return;
}



//==== FUN_0000d084 @ 0000d084 size=300

int FUN_0000d084(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  iVar4 = DAT_0001af24;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af24 != 0) || (iVar1 = g_once_init_enter(&DAT_0001af24), iVar1 == 0)) {
    return DAT_0001af24;
  }
  uVar2 = g_dbus_interface_skeleton_get_type();
  uVar3 = g_intern_static_string("DiagDTCRouterSkeleton");
  uVar2 = g_type_register_static_simple(uVar2,uVar3,0x98,FUN_0000bd08,0x14,FUN_0000c190,0);
  local_18 = iVar4;
  local_14 = iVar4;
  local_1c = &DAT_0000bbf8;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af28 == 0) && (iVar4 = g_once_init_enter(&DAT_0001af28), iVar4 != 0)) {
    uVar3 = g_intern_static_string("DiagDTCRouter");
    uVar3 = g_type_register_static_simple(8,uVar3,0xc,FUN_0000bbfc,0,0,0);
    g_type_interface_add_prerequisite(uVar3,0x50);
    g_once_init_leave(&DAT_0001af28,uVar3);
  }
  g_type_add_interface_static(uVar2,DAT_0001af28,&local_1c);
  g_once_init_leave(&DAT_0001af24,uVar2);
  return DAT_0001af24;
}



//==== FUN_0000d1b4 @ 0000d1b4 size=268

undefined4 FUN_0000d1b4(void)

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
  
  uVar1 = FUN_0000d084();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_000115b0,in_stack_00000000);
  if (iVar3 == 0) {
    g_assertion_message_expr
              (0,"../src/generated/diagDTCRouter.c",0x37b,
               "_diag_dtcrouter_skeleton_handle_set_property","info != NULL");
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



//==== FUN_0000d2c4 @ 0000d2c4 size=260

undefined4 FUN_0000d2c4(void)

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
  
  uVar1 = FUN_0000d084();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_000115b0,in_stack_00000000);
  if (iVar3 == 0) {
    g_assertion_message_expr
              (0,"../src/generated/diagDTCRouter.c",0x359,
               "_diag_dtcrouter_skeleton_handle_get_property","info != NULL");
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



//==== FUN_0000d3cc @ 0000d3cc size=744

void FUN_0000d3cc(void)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined4 in_r3;
  int unaff_r5;
  int iVar5;
  undefined4 unaff_r6;
  int unaff_r8;
  int unaff_r9;
  undefined4 *unaff_r11;
  undefined4 uVar6;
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
  
  uVar1 = FUN_0000d084();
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
              (0,"../src/generated/diagDTCRouter.c",0x31e,
               "_diag_dtcrouter_skeleton_handle_method_call","info != NULL");
  }
  else {
    iVar3 = g_variant_n_children(in_stack_00000004);
    if (*(int *)(iVar2 + 0x18) == 0) {
      unaff_r8 = iVar3 + 2;
      unaff_r5 = 2;
    }
    else {
      unaff_r5 = 3;
      unaff_r8 = iVar3 + 3;
    }
    unaff_r9 = g_malloc0_n(unaff_r8,0x18);
    unaff_r11 = &DAT_0001af1c;
    DataMemoryBarrier(0xf);
    unaff_r6 = 0;
    if (DAT_0001af28 != 0) goto LAB_0000d464;
  }
  iVar3 = g_once_init_enter(unaff_r11 + 3);
  if (iVar3 != 0) {
    uVar6 = g_intern_static_string("DiagDTCRouter");
    uVar6 = g_type_register_static_simple(8,uVar6,0xc,FUN_0000bbfc,unaff_r6,unaff_r6,unaff_r6);
    g_type_interface_add_prerequisite(uVar6,0x50);
    g_once_init_leave(unaff_r11 + 3,uVar6);
  }
LAB_0000d464:
  uVar6 = unaff_r11[3];
  g_value_init(unaff_r9,uVar6);
  g_value_set_object(unaff_r9,uVar1);
  uVar1 = g_dbus_method_invocation_get_type();
  g_value_init(unaff_r9 + 0x18,uVar1);
  g_value_set_object(unaff_r9 + 0x18,in_stack_00000008);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar3 = 2;
  }
  else {
    uVar1 = g_unix_fd_list_get_type();
    iVar3 = 3;
    g_value_init(unaff_r9 + 0x30,uVar1);
    g_dbus_method_invocation_get_message(in_stack_00000008);
    uVar1 = g_dbus_message_get_unix_fd_list();
    g_value_set_object(unaff_r9 + 0x30,uVar1);
  }
  g_variant_iter_init(auStack_68,in_stack_00000004);
  iVar5 = (iVar3 - unaff_r5) * 4;
  iVar3 = unaff_r9 + iVar3 * 0x18;
  while (iVar4 = g_variant_iter_next_value(auStack_68), iVar4 != 0) {
    if (*(int *)(*(int *)(*(int *)(iVar2 + 8) + iVar5) + 0x10) == 0) {
      g_dbus_gvariant_to_gvalue(iVar4,iVar3);
    }
    else {
      g_value_init(iVar3,0x54);
      g_value_set_variant(iVar3,iVar4);
    }
    iVar3 = iVar3 + 0x18;
    g_variant_unref(iVar4);
    iVar5 = iVar5 + 4;
  }
  uVar1 = g_signal_lookup(*(undefined4 *)(iVar2 + 0x14),uVar6);
  g_value_init(&local_80,0x14);
  g_signal_emitv(unaff_r9,uVar1,0,&local_80);
  iVar2 = g_value_get_boolean(&local_80);
  if (iVar2 == 0) {
    uVar1 = g_dbus_error_quark();
    g_dbus_method_invocation_return_error
              (in_stack_00000008,uVar1,0x13,"Method %s is not implemented on interface %s",
               in_stack_00000000,in_r3);
  }
  g_value_unset(&local_80);
  if (unaff_r8 != 0) {
    iVar3 = 0;
    iVar2 = unaff_r9;
    do {
      iVar3 = iVar3 + 1;
      g_value_unset(iVar2);
      iVar2 = iVar2 + 0x18;
    } while (iVar3 != unaff_r8);
  }
  g_free(unaff_r9);
  return;
}



//==== FUN_0000d6b8 @ 0000d6b8 size=184

void FUN_0000d6b8(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = FUN_0000d084();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_foreach(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),FUN_0000bcec,0,*(int *)(iVar2 + 0x10),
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
  iVar2 = g_type_check_class_cast(DAT_0001af20,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== FUN_0000d770 @ 0000d770 size=424

void FUN_0000d770(void)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  iVar3 = DAT_0001af24;
  DataMemoryBarrier(0xf);
  if ((DAT_0001af24 == 0) && (iVar2 = g_once_init_enter(&DAT_0001af24), iVar2 != 0)) {
    uVar1 = g_dbus_interface_skeleton_get_type();
    uVar4 = g_intern_static_string("DiagDTCRouterSkeleton");
    uVar1 = g_type_register_static_simple(uVar1,uVar4,0x98,FUN_0000bd08,0x14,FUN_0000c190,0);
    local_18 = iVar3;
    local_14 = iVar3;
    local_1c = &DAT_0000bbf8;
    DataMemoryBarrier(0xf);
    if ((DAT_0001af28 == 0) && (iVar3 = g_once_init_enter(&DAT_0001af28), iVar3 != 0)) {
      uVar4 = g_intern_static_string("DiagDTCRouter");
      uVar4 = g_type_register_static_simple(8,uVar4,0xc,FUN_0000bbfc,0,0,0);
      g_type_interface_add_prerequisite(uVar4,0x50);
      g_once_init_leave(&DAT_0001af28,uVar4);
    }
    g_type_add_interface_static(uVar1,DAT_0001af28,&local_1c);
    g_once_init_leave(&DAT_0001af24,uVar1);
  }
  uVar1 = g_object_new(DAT_0001af24,0);
  DataMemoryBarrier(0xf);
  if ((DAT_0001af28 == 0) && (iVar3 = g_once_init_enter(&DAT_0001af28), iVar3 != 0)) {
    uVar4 = g_intern_static_string("DiagDTCRouter");
    uVar4 = g_type_register_static_simple(8,uVar4,0xc,FUN_0000bbfc,0,0,0);
    g_type_interface_add_prerequisite(uVar4,0x50);
    g_once_init_leave(&DAT_0001af28,uVar4);
  }
  g_type_check_instance_cast(uVar1,DAT_0001af28);
  return;
}



//==== FUN_0000dc10 @ 0000dc10 size=1232

void FUN_0000dc10(char *param_1)

{
  bool bVar1;
  EVP_MD *type;
  FILE *__stream;
  int iVar2;
  size_t cnt;
  int iVar3;
  bool bVar4;
  uint local_c98 [2];
  EVP_MD_CTX EStack_c90;
  uchar auStack_c78 [64];
  undefined1 auStack_c38 [1024];
  undefined1 auStack_838 [2076];
  
  local_c98[0] = 0;
  if (param_1 == (char *)0x0) {
    if (DAT_0001af54 == (char *)0x0) {
      return;
    }
    if (*DAT_0001af54 < '\x02') {
      return;
    }
    iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,2);
    if (iVar2 < 1) {
      return;
    }
    dlt_user_log_write_string(auStack_838,"[EFS]");
    dlt_user_log_write_string(auStack_838,"efsCalculateHash");
    dlt_user_log_write_string(auStack_838,&DAT_00011a70);
    dlt_user_log_write_string(auStack_838," invalid input parameter!");
    dlt_user_log_write_finish(auStack_838);
    return;
  }
  memset(auStack_c38,0,0x400);
  memset(auStack_c78,0,0x40);
  OpenSSL_add_all_digests();
  type = EVP_get_digestbyname("SHA256");
  if (type == (EVP_MD *)0x0) {
    if (DAT_0001af54 == (char *)0x0) {
      return;
    }
    if (*DAT_0001af54 < '\x02') {
      return;
    }
    iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,2);
    if (iVar2 < 1) {
      return;
    }
    dlt_user_log_write_string(auStack_838,"[EFS]");
    dlt_user_log_write_string(auStack_838,"efsCalculateHash");
    dlt_user_log_write_string(auStack_838,&DAT_00011a70);
    dlt_user_log_write_string(auStack_838," failed to init ");
    dlt_user_log_write_string(auStack_838,"SHA256");
    dlt_user_log_write_string(auStack_838," digest!");
    dlt_user_log_write_finish(auStack_838);
    return;
  }
  __stream = fopen(param_1,"rb");
  if (__stream == (FILE *)0x0) {
    if (DAT_0001af54 == (char *)0x0) {
      return;
    }
    if (('\x01' < *DAT_0001af54) &&
       (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"[EFS]");
      dlt_user_log_write_string(auStack_838,"efsCalculateHash");
      dlt_user_log_write_string(auStack_838,&DAT_00011a70);
      dlt_user_log_write_string(auStack_838," failed to open file ");
      dlt_user_log_write_string(auStack_838,param_1);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  else {
    iVar2 = sfi_GetFileSize(param_1);
    EVP_MD_CTX_init(&EStack_c90);
    EVP_DigestInit_ex(&EStack_c90,type,(ENGINE *)0x0);
    bVar1 = true;
    while( true ) {
      bVar4 = bVar1;
      if (iVar2 < 1) {
        bVar4 = false;
      }
      if (!bVar4) break;
      cnt = fread(auStack_c38,1,0x400,__stream);
      if ((cnt == 0x400) || (iVar3 = feof(__stream), iVar3 != 0)) {
        iVar2 = iVar2 - cnt;
        EVP_DigestUpdate(&EStack_c90,auStack_c38,cnt);
        bVar1 = true;
      }
      else if (DAT_0001af54 == (char *)0x0) {
LAB_0000ddb0:
        bVar1 = false;
      }
      else {
        if ('\x01' < *DAT_0001af54) {
          iVar3 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_838,"[EFS]");
            dlt_user_log_write_string(auStack_838,"efsCalculateHash");
            dlt_user_log_write_string(auStack_838,&DAT_00011a70);
            dlt_user_log_write_string(auStack_838," failed to read from file ");
            dlt_user_log_write_string(auStack_838,param_1);
            dlt_user_log_write_string(auStack_838,&DAT_00011b8c);
            dlt_user_log_write_int(auStack_838,cnt);
            dlt_user_log_write_string(auStack_838," vs. ");
            dlt_user_log_write_int(auStack_838,0x400);
            dlt_user_log_write_finish(auStack_838);
          }
          goto LAB_0000ddb0;
        }
        bVar1 = false;
      }
    }
    EVP_DigestFinal_ex(&EStack_c90,auStack_c78,local_c98);
    EVP_MD_CTX_cleanup(&EStack_c90);
    fclose(__stream);
    if (bVar1) {
      if (DAT_0001af54 == (char *)0x0) {
        return;
      }
      if (*DAT_0001af54 < '\x04') {
        return;
      }
      iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,4);
      if (iVar2 < 1) {
        return;
      }
      dlt_user_log_write_string(auStack_838,"[EFS]");
      dlt_user_log_write_string(auStack_838,"efsCalculateHash");
      dlt_user_log_write_string(auStack_838,&DAT_00011a70);
      dlt_user_log_write_string(auStack_838," Digest is: ");
      dlt_user_log_write_raw(auStack_838,auStack_c78,local_c98[0] & 0xffff);
      dlt_user_log_write_finish(auStack_838);
      return;
    }
  }
  if (((DAT_0001af54 == (char *)0x0) || (*DAT_0001af54 < '\x02')) ||
     (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,2), iVar2 < 1)) {
    return;
  }
  dlt_user_log_write_string(auStack_838,"[EFS]");
  dlt_user_log_write_string(auStack_838,"efsCalculateHash");
  dlt_user_log_write_string(auStack_838,&DAT_00011a70);
  dlt_user_log_write_string(auStack_838," Digest unavailable! ");
  dlt_user_log_write_string(auStack_838,"length: ");
  dlt_user_log_write_int(auStack_838,local_c98[0]);
  dlt_user_log_write_finish(auStack_838);
  return;
}



//==== FUN_0000e0e4 @ 0000e0e4 size=1328

undefined4 FUN_0000e0e4(int *param_1)

{
  pthread_mutex_t *__mutex;
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  bool bVar5;
  undefined1 auStack_838 [2076];
  
  if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
     (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_838,"[EFS]");
    dlt_user_log_write_string(auStack_838,"efsWorkerThread");
    dlt_user_log_write_string(auStack_838,&DAT_00011a70);
    dlt_user_log_write_string(auStack_838," Begin validation...");
    dlt_user_log_write_finish(auStack_838);
  }
  if (param_1 == (int *)0x0) {
    return 0;
  }
  if ((char)param_1[3] == '\x01') {
    pthread_setcancelstate(0,(int *)0x0);
    pthread_setcanceltype(1,(int *)0x0);
  }
  DAT_0001af3c = g_main_context_new();
  if (DAT_0001af3c == 0) {
    if ((DAT_0001af54 != (char *)0x0) && ('\x02' < *DAT_0001af54)) {
      iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,3);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"[EFS]");
        dlt_user_log_write_string(auStack_838,"efsWorkerThread");
        dlt_user_log_write_string(auStack_838,&DAT_00011a70);
        dlt_user_log_write_string
                  (auStack_838," Unable to create thread default context, using default one");
        dlt_user_log_write_finish(auStack_838);
      }
      goto LAB_0000e144;
    }
    iVar3 = param_1[4];
    iVar4 = param_1[5];
    iVar2 = param_1[6];
  }
  else {
    g_main_context_push_thread_default();
LAB_0000e144:
    iVar3 = param_1[4];
    iVar4 = param_1[5];
    iVar2 = param_1[6];
    if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"[EFS]");
      dlt_user_log_write_string(auStack_838,"efsAccessVerify");
      dlt_user_log_write_string(auStack_838,&DAT_00011a70);
      dlt_user_log_write_string(auStack_838," Checking Encryption Key and Restore status ...");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  iVar3 = sfiCheckEncKeyRestoreStatus(iVar3);
  if (iVar3 != -2) {
    if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
       (iVar3 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,4), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_838,"[EFS]");
      dlt_user_log_write_string(auStack_838,"efsAccessVerify");
      dlt_user_log_write_string(auStack_838,&DAT_00011a70);
      dlt_user_log_write_string(auStack_838," Checking for CA file...");
      dlt_user_log_write_finish(auStack_838);
    }
    iVar3 = sfi_checkFileAccess(iVar4);
    if (iVar3 != 0) {
      if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
         (iVar3 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,4), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_838,"[EFS]");
        dlt_user_log_write_string(auStack_838,"efsAccessVerify");
        dlt_user_log_write_string(auStack_838,&DAT_00011a70);
        dlt_user_log_write_string(auStack_838," Checking for Private key file...");
        dlt_user_log_write_finish(auStack_838);
      }
      iVar3 = sfi_checkFileAccess(iVar2);
      if (iVar3 != 0) {
        if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
           (iVar3 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,4), 0 < iVar3)) {
          dlt_user_log_write_string(auStack_838,"[EFS]");
          dlt_user_log_write_string(auStack_838,"efsAccessVerify");
          dlt_user_log_write_string(auStack_838,&DAT_00011a70);
          dlt_user_log_write_string(auStack_838," Checking RSA Key consistency ...");
          dlt_user_log_write_finish(auStack_838);
        }
        iVar2 = sfi_CheckRsaConsistency(iVar2);
        bVar5 = iVar2 != 0;
        goto LAB_0000e254;
      }
    }
  }
  bVar5 = false;
LAB_0000e254:
  iVar2 = DAT_0001af3c;
  *(bool *)(param_1 + 7) = bVar5;
  if (iVar2 != 0) {
    g_main_context_pop_thread_default();
    g_main_context_unref(DAT_0001af3c);
    DAT_0001af3c = 0;
  }
  if ((((char)param_1[3] == '\x01') && (*param_1 != 0)) &&
     (__mutex = (pthread_mutex_t *)param_1[2], __mutex != (pthread_mutex_t *)0x0)) {
    if ((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) {
      iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"[EFS]");
        dlt_user_log_write_string(auStack_838,"efsWorkerThread");
        dlt_user_log_write_string(auStack_838,&DAT_00011a70);
        dlt_user_log_write_string(auStack_838," Set condition from worker thread");
        dlt_user_log_write_finish(auStack_838);
      }
      __mutex = (pthread_mutex_t *)param_1[2];
    }
    pthread_mutex_lock(__mutex);
    *(undefined1 *)(param_1 + 1) = 1;
    pthread_cond_signal((pthread_cond_t *)*param_1);
    pthread_mutex_unlock((pthread_mutex_t *)param_1[2]);
  }
  else if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
          (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_838,2), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_838,"[EFS]");
    dlt_user_log_write_string(auStack_838,"efsWorkerThread");
    dlt_user_log_write_string(auStack_838,&DAT_00011a70);
    dlt_user_log_write_string(auStack_838,"Invalid parameters. Fail to do sync with main thread");
    dlt_user_log_write_finish(auStack_838);
    return 0;
  }
  return 0;
}



//==== FUN_0000e61c @ 0000e61c size=640

undefined4 FUN_0000e61c(void)

{
  int iVar1;
  char *pcVar2;
  uint uVar3;
  int iVar4;
  char acStack_8e8 [100];
  char acStack_884 [100];
  undefined1 auStack_820 [2072];
  
  memset(acStack_8e8,0,100);
  memset(acStack_884,0,100);
  iVar1 = sfi_ReadCnfValue("/usr/lib/ssl/openssl.cnf",&DAT_00011d2c,"cafile",acStack_884,100);
  if (iVar1 == 0) {
    if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_820,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_820,"[EFS]");
      dlt_user_log_write_string(auStack_820,"efsSetDTCRootCA");
      dlt_user_log_write_string(auStack_820,&DAT_00011a70);
      dlt_user_log_write_string(auStack_820," Could not read openssl.cnf values!");
      dlt_user_log_write_finish(auStack_820);
    }
  }
  else {
    pcVar2 = strrchr(acStack_884,0x2f);
    if (pcVar2 != (char *)0x0) {
      *pcVar2 = '\0';
    }
    uVar3 = snprintf(acStack_8e8,100,"%s/%s",acStack_884,".rootCA.dtc");
    if (uVar3 < 100) {
      iVar1 = sfi_checkFileAccess(acStack_8e8);
      FUN_0000c538(DAT_0001af30,0xb,iVar1 == 1,0,FUN_0000edec,0);
      if (DAT_0001af54 == (char *)0x0) {
        return 0;
      }
      if (*DAT_0001af54 < '\x04') {
        return 0;
      }
      iVar4 = dlt_user_log_write_start(&DAT_0001af4c,auStack_820,4);
      if (iVar4 < 1) {
        return 0;
      }
      dlt_user_log_write_string(auStack_820,"[EFS]");
      dlt_user_log_write_string(auStack_820,"efsSetDTCRootCA");
      dlt_user_log_write_string(auStack_820,&DAT_00011a70);
      dlt_user_log_write_string(auStack_820,"Setting DTC CACert to value: ");
      dlt_user_log_write_int(auStack_820,iVar1 == 1);
      dlt_user_log_write_finish(auStack_820);
      return 0;
    }
    if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_820,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_820,"[EFS]");
      dlt_user_log_write_string(auStack_820,"efsSetDTCRootCA");
      dlt_user_log_write_string(auStack_820,&DAT_00011a70);
      dlt_user_log_write_string(auStack_820," Could not create Root CA DTC file path!");
      dlt_user_log_write_finish(auStack_820);
    }
  }
  g_idle_add(FUN_0000e8a0,0);
  return 0;
}



//==== FUN_0000e8a0 @ 0000e8a0 size=640

undefined4 FUN_0000e8a0(void)

{
  int iVar1;
  char *pcVar2;
  uint uVar3;
  int iVar4;
  char acStack_8e8 [100];
  char acStack_884 [100];
  undefined1 auStack_820 [2072];
  
  memset(acStack_8e8,0,100);
  memset(acStack_884,0,100);
  iVar1 = sfi_ReadCnfValue("/usr/lib/ssl/openssl.cnf",&DAT_00011d2c,"cafile",acStack_884,100);
  if (iVar1 == 0) {
    if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_820,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_820,"[EFS]");
      dlt_user_log_write_string(auStack_820,"efsSetDTCBackupRestore");
      dlt_user_log_write_string(auStack_820,&DAT_00011a70);
      dlt_user_log_write_string(auStack_820," Could not read openssl.cnf values!");
      dlt_user_log_write_finish(auStack_820);
    }
  }
  else {
    pcVar2 = strrchr(acStack_884,0x2f);
    if (pcVar2 != (char *)0x0) {
      *pcVar2 = '\0';
    }
    uVar3 = snprintf(acStack_8e8,100,"%s/%s",acStack_884,".backupRestore.dtc");
    if (uVar3 < 100) {
      iVar1 = sfi_checkFileAccess(acStack_8e8);
      FUN_0000c538(DAT_0001af30,10,iVar1 == 1,0,FUN_0000f810,0);
      if (DAT_0001af54 == (char *)0x0) {
        return 0;
      }
      if (*DAT_0001af54 < '\x04') {
        return 0;
      }
      iVar4 = dlt_user_log_write_start(&DAT_0001af4c,auStack_820,4);
      if (iVar4 < 1) {
        return 0;
      }
      dlt_user_log_write_string(auStack_820,"[EFS]");
      dlt_user_log_write_string(auStack_820,"efsSetDTCBackupRestore");
      dlt_user_log_write_string(auStack_820,&DAT_00011a70);
      dlt_user_log_write_string(auStack_820,"Setting DTC BackupRestore to value: ");
      dlt_user_log_write_int(auStack_820,iVar1 == 1);
      dlt_user_log_write_finish(auStack_820);
      return 0;
    }
    if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_820,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_820,"[EFS]");
      dlt_user_log_write_string(auStack_820,"efsSetDTCBackupRestore");
      dlt_user_log_write_string(auStack_820,&DAT_00011a70);
      dlt_user_log_write_string(auStack_820," Could not create BackupRestore DTC file path!");
      dlt_user_log_write_finish(auStack_820);
    }
  }
  g_idle_add(&DAT_000100c8,0);
  return 0;
}



//==== FUN_0000eb24 @ 0000eb24 size=708

void FUN_0000eb24(undefined4 param_1,int param_2)

{
  int iVar1;
  code *pcVar2;
  int local_830 [2];
  undefined1 auStack_828 [2076];
  
  local_830[0] = 0;
  if ((param_2 == 0) || (DAT_0001af30 == 0)) {
    if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"[EFS]");
      dlt_user_log_write_string(auStack_828,"efsDTCEfsAccess_callback");
      dlt_user_log_write_string(auStack_828,&DAT_00011a70);
      dlt_user_log_write_string(auStack_828,": invalid preconditions. pRes=");
      dlt_user_log_write_int(auStack_828,param_2);
      dlt_user_log_write_string(auStack_828," g_pLCProxy=");
      dlt_user_log_write_int(auStack_828,DAT_0001af30);
      dlt_user_log_write_finish(auStack_828);
    }
    DAT_0001af38 = 3;
    g_idle_add(&DAT_000100c8,0);
    return;
  }
  iVar1 = FUN_0000c5b4(DAT_0001af30,param_2,local_830);
  if (iVar1 == 1) {
    if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"[EFS]");
      dlt_user_log_write_string(auStack_828,"efsDTCEfsAccess_callback");
      dlt_user_log_write_string(auStack_828,&DAT_00011a70);
      dlt_user_log_write_string(auStack_828,"DTC for EFS Access has been successfully changed!");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    if (local_830[0] == 0) {
      if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"[EFS]");
        dlt_user_log_write_string(auStack_828,"efsDTCEfsAccess_callback");
        dlt_user_log_write_string(auStack_828,&DAT_00011a70);
        dlt_user_log_write_string(auStack_828,": call failed. pError is NULL");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"[EFS]");
        dlt_user_log_write_string(auStack_828,"efsDTCEfsAccess_callback");
        dlt_user_log_write_string(auStack_828,&DAT_00011a70);
        dlt_user_log_write_string(auStack_828,": call failed. Error: ");
        dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_830[0] + 8));
        dlt_user_log_write_finish(auStack_828);
      }
      g_clear_error(local_830);
    }
    DAT_0001af38 = 2;
  }
  if (DAT_0001af34 == '\x01') {
    pcVar2 = FUN_0000e61c;
  }
  else {
    pcVar2 = (code *)&DAT_000100c8;
  }
  g_idle_add(pcVar2,0);
  return;
}



//==== FUN_0000edec @ 0000edec size=688

void FUN_0000edec(undefined4 param_1,int param_2)

{
  int iVar1;
  int local_830 [2];
  undefined1 auStack_828 [2076];
  
  local_830[0] = 0;
  if ((param_2 == 0) || (DAT_0001af30 == 0)) {
    if ((DAT_0001af54 != (char *)0x0) &&
       (('\x01' < *DAT_0001af54 &&
        (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar1)))) {
      dlt_user_log_write_string(auStack_828,"[EFS]");
      dlt_user_log_write_string(auStack_828,"efsDTCRootCA_callback");
      dlt_user_log_write_string(auStack_828,&DAT_00011a70);
      dlt_user_log_write_string(auStack_828,": invalid preconditions. pRes=");
      dlt_user_log_write_int(auStack_828,param_2);
      dlt_user_log_write_string(auStack_828," g_pLCProxy=");
      dlt_user_log_write_int(auStack_828,DAT_0001af30);
      dlt_user_log_write_finish(auStack_828);
    }
    DAT_0001af38 = 3;
    g_idle_add(&DAT_000100c8,0);
    return;
  }
  iVar1 = FUN_0000c5b4(DAT_0001af30,param_2,local_830);
  if (iVar1 == 1) {
    if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"[EFS]");
      dlt_user_log_write_string(auStack_828,"efsDTCRootCA_callback");
      dlt_user_log_write_string(auStack_828,&DAT_00011a70);
      dlt_user_log_write_string(auStack_828,"DTC for Root CA has been successfully changed!");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    if (local_830[0] == 0) {
      if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"[EFS]");
        dlt_user_log_write_string(auStack_828,"efsDTCRootCA_callback");
        dlt_user_log_write_string(auStack_828,&DAT_00011a70);
        dlt_user_log_write_string(auStack_828,": call failed. pError is NULL");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"[EFS]");
        dlt_user_log_write_string(auStack_828,"efsDTCRootCA_callback");
        dlt_user_log_write_string(auStack_828,&DAT_00011a70);
        dlt_user_log_write_string(auStack_828,": call failed. Error: ");
        dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_830[0] + 8));
        dlt_user_log_write_finish(auStack_828);
      }
      g_clear_error(local_830);
    }
    DAT_0001af38 = 2;
  }
  g_idle_add(FUN_0000e8a0,0);
  return;
}



//==== FUN_0000f0a0 @ 0000f0a0 size=1080

undefined4 FUN_0000f0a0(int param_1)

{
  uint uVar1;
  int iVar2;
  DIR *__dirp;
  char *pcVar3;
  char acStack_88c [100];
  undefined1 auStack_828 [2076];
  
  if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
     (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_828,"[EFS]");
    dlt_user_log_write_string(auStack_828,"efsAccessWorkerThread");
    dlt_user_log_write_string(auStack_828,&DAT_00011a70);
    dlt_user_log_write_string(auStack_828," Begin validation of EFS accessibility...");
    dlt_user_log_write_finish(auStack_828);
  }
  if (param_1 != 0) {
    pthread_setcancelstate(0,(int *)0x0);
    pthread_setcanceltype(1,(int *)0x0);
    memset(acStack_88c,0,100);
    *(undefined1 *)(param_1 + 0x1c) = 0;
    if (*(char **)(param_1 + 0x10) == (char *)0x0) {
      if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_828,"[EFS]");
        dlt_user_log_write_string(auStack_828,"efsAccessWorkerThread");
        dlt_user_log_write_string(auStack_828,&DAT_00011a70);
        dlt_user_log_write_string(auStack_828," EFS folder is NULL !");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      uVar1 = snprintf(acStack_88c,100,"%s/%s",*(char **)(param_1 + 0x10),"SecurityFwkInstaller");
      if (uVar1 < 100) {
        if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_828,"[EFS]");
          dlt_user_log_write_string(auStack_828,"efsAccessWorkerThread");
          dlt_user_log_write_string(auStack_828,&DAT_00011a70);
          dlt_user_log_write_string(auStack_828," Check EFS accessibility via presence of folder: ")
          ;
          dlt_user_log_write_string(auStack_828,acStack_88c);
          dlt_user_log_write_finish(auStack_828);
        }
        __dirp = opendir(acStack_88c);
        if (__dirp == (DIR *)0x0) {
          if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_828,"[EFS]");
            dlt_user_log_write_string(auStack_828,"efsAccessWorkerThread");
            dlt_user_log_write_string(auStack_828,&DAT_00011a70);
            dlt_user_log_write_string(auStack_828," Cannot access EFS!");
            dlt_user_log_write_finish(auStack_828);
          }
          pcVar3 = DAT_0001af54;
          *(undefined1 *)(param_1 + 0x1c) = 0;
        }
        else {
          closedir(__dirp);
          if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,4), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_828,"[EFS]");
            dlt_user_log_write_string(auStack_828,"efsAccessWorkerThread");
            dlt_user_log_write_string(auStack_828,&DAT_00011a70);
            dlt_user_log_write_string(auStack_828," EFS can be accessed");
            dlt_user_log_write_finish(auStack_828);
          }
          pcVar3 = DAT_0001af54;
          *(undefined1 *)(param_1 + 0x1c) = 1;
        }
        if (((pcVar3 != (char *)0x0) && ('\x03' < *pcVar3)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_828,"[EFS]");
          dlt_user_log_write_string(auStack_828,"efsAccessWorkerThread");
          dlt_user_log_write_string(auStack_828,&DAT_00011a70);
          dlt_user_log_write_string(auStack_828," Post semaphore from worker thread");
          dlt_user_log_write_finish(auStack_828);
        }
        secOsal_SemaphorePost(param_1 + 0x20);
        return 0;
      }
      if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_828,"[EFS]");
        dlt_user_log_write_string(auStack_828,"efsAccessWorkerThread");
        dlt_user_log_write_string(auStack_828,&DAT_00011a70);
        dlt_user_log_write_string(auStack_828," Could not create encrypted folder path !");
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  return 0;
}



//==== FUN_0000f4dc @ 0000f4dc size=816

void FUN_0000f4dc(undefined4 param_1,int param_2)

{
  int iVar1;
  int local_838 [2];
  int local_830 [2];
  undefined1 auStack_828 [2076];
  
  if ((param_2 == 0) || (DAT_0001af40 == 0)) {
    if ((DAT_0001af54 != (char *)0x0) &&
       (('\x01' < *DAT_0001af54 &&
        (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar1)))) {
      dlt_user_log_write_string(auStack_828,"[EFS]");
      dlt_user_log_write_string(auStack_828,"efsRequestNodeRestart_callback");
      dlt_user_log_write_string(auStack_828,&DAT_00011a70);
      dlt_user_log_write_string(auStack_828," invalid preconditions. pRes=");
      dlt_user_log_write_int(auStack_828,param_2);
      dlt_user_log_write_string(auStack_828," g_pLCProxy=");
      dlt_user_log_write_int(auStack_828,DAT_0001af40);
      dlt_user_log_write_finish(auStack_828);
    }
    DAT_0001af38 = 3;
  }
  else {
    local_838[0] = 0;
    local_830[0] = 0;
    iVar1 = lifecycle_control_call_request_node_restart_finish
                      (DAT_0001af40,local_830,param_2,local_838);
    if (iVar1 == 1) {
      if (local_830[0] == 1) {
        if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,4), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_828,"[EFS]");
          dlt_user_log_write_string(auStack_828,"efsRequestNodeRestart_callback");
          dlt_user_log_write_string(auStack_828,&DAT_00011a70);
          dlt_user_log_write_string(auStack_828,": Restart successful. ");
          dlt_user_log_write_finish(auStack_828);
        }
      }
      else if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
              (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"[EFS]");
        dlt_user_log_write_string(auStack_828,"efsRequestNodeRestart_callback");
        dlt_user_log_write_string(auStack_828,&DAT_00011a70);
        dlt_user_log_write_string(auStack_828,": returned error: ");
        dlt_user_log_write_int(auStack_828,local_830[0]);
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      if (local_838[0] == 0) {
        if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_828,"[EFS]");
          dlt_user_log_write_string(auStack_828,"efsRequestNodeRestart_callback");
          dlt_user_log_write_string(auStack_828,&DAT_00011a70);
          dlt_user_log_write_string(auStack_828,": call failed. pError is NULL");
          dlt_user_log_write_finish(auStack_828);
        }
      }
      else {
        if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_828,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_828,"[EFS]");
          dlt_user_log_write_string(auStack_828,"efsRequestNodeRestart_callback");
          dlt_user_log_write_string(auStack_828,&DAT_00011a70);
          dlt_user_log_write_string(auStack_828,": call failed. Error: ");
          dlt_user_log_write_string(auStack_828,*(undefined4 *)(local_838[0] + 8));
          dlt_user_log_write_finish(auStack_828);
        }
        g_clear_error(local_838);
      }
      DAT_0001af38 = 2;
    }
  }
  if (DAT_0001af44 != 0) {
    g_main_loop_quit();
  }
  return;
}



//==== FUN_0000f810 @ 0000f810 size=988

void FUN_0000f810(undefined4 param_1,int param_2,char *param_3)

{
  int iVar1;
  char cVar2;
  int local_838 [2];
  undefined1 auStack_830 [2076];
  
  local_838[0] = 0;
  if (param_3 == (char *)0x0) {
    if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_830,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"[EFS]");
      dlt_user_log_write_string(auStack_830,"efsDTCBackupRestore_callback");
      dlt_user_log_write_string(auStack_830,&DAT_00011a70);
      dlt_user_log_write_string(auStack_830,"gpUserData param is not set");
      dlt_user_log_write_finish(auStack_830);
    }
    cVar2 = '\x01';
  }
  else {
    cVar2 = *param_3;
  }
  if ((param_2 == 0) || (DAT_0001af30 == 0)) {
    if ((DAT_0001af54 != (char *)0x0) &&
       (('\x01' < *DAT_0001af54 &&
        (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_830,2), 0 < iVar1)))) {
      dlt_user_log_write_string(auStack_830,"[EFS]");
      dlt_user_log_write_string(auStack_830,"efsDTCBackupRestore_callback");
      dlt_user_log_write_string(auStack_830,&DAT_00011a70);
      dlt_user_log_write_string(auStack_830,": invalid preconditions. pRes=");
      dlt_user_log_write_int(auStack_830,param_2);
      dlt_user_log_write_string(auStack_830," g_pLCProxy=");
      dlt_user_log_write_int(auStack_830,DAT_0001af30);
      dlt_user_log_write_finish(auStack_830);
    }
    DAT_0001af38 = 3;
  }
  else {
    iVar1 = FUN_0000c5b4(DAT_0001af30,param_2,local_838);
    if (iVar1 == 1) {
      if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_830,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"[EFS]");
        dlt_user_log_write_string(auStack_830,"efsDTCBackupRestore_callback");
        dlt_user_log_write_string(auStack_830,&DAT_00011a70);
        dlt_user_log_write_string
                  (auStack_830,"DTC for Backup Restore has been successfully changed!");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    else {
      if (local_838[0] == 0) {
        if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_830,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_830,"[EFS]");
          dlt_user_log_write_string(auStack_830,"efsDTCBackupRestore_callback");
          dlt_user_log_write_string(auStack_830,&DAT_00011a70);
          dlt_user_log_write_string(auStack_830,": call failed. pError is NULL");
          dlt_user_log_write_finish(auStack_830);
        }
      }
      else {
        if (((DAT_0001af54 != (char *)0x0) && ('\x01' < *DAT_0001af54)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_830,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_830,"[EFS]");
          dlt_user_log_write_string(auStack_830,"efsDTCBackupRestore_callback");
          dlt_user_log_write_string(auStack_830,&DAT_00011a70);
          dlt_user_log_write_string(auStack_830,": call failed. Error: ");
          dlt_user_log_write_string(auStack_830,*(undefined4 *)(local_838[0] + 8));
          dlt_user_log_write_finish(auStack_830);
        }
        g_clear_error(local_838);
      }
      DAT_0001af38 = 2;
    }
  }
  if (cVar2 == '\x01') {
    g_idle_add(&DAT_000100c8,0);
  }
  else {
    if (((DAT_0001af54 != (char *)0x0) && ('\x03' < *DAT_0001af54)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_0001af4c,auStack_830,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"[EFS]");
      dlt_user_log_write_string(auStack_830,"efsDTCBackupRestore_callback");
      dlt_user_log_write_string(auStack_830,&DAT_00011a70);
      dlt_user_log_write_string(auStack_830,"No issues found, exit successfully!!");
      dlt_user_log_write_finish(auStack_830);
    }
    if (DAT_0001af44 != 0) {
      g_main_loop_quit();
    }
  }
  return;
}



//==== FUN_00011534 @ 00011534 size=92

/* WARNING: Removing unreachable block (ram,0x00011560) */

void FUN_00011534(EVP_PKEY_CTX *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 *puVar2;
  
  _init(param_1);
  puVar2 = (undefined4 *)0x1aad0;
  iVar1 = 0;
  do {
    iVar1 = iVar1 + 1;
    puVar2 = puVar2 + 1;
    (*(code *)*puVar2)(param_1,param_2,param_3,(code *)*puVar2,param_4);
  } while (iVar1 != 1);
  return;
}



//==== _fini @ 0001159c size=8

void _fini(void)

{
  return;
}



