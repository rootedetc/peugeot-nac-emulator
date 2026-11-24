// decompiled from: usbserial.ko arch=ARM/little/32/v8
//==== serial_port_shutdown @ 0001012c size=40

void serial_port_shutdown(int param_1)

{
  code *pcVar1;
  
  pcVar1 = *(code **)(*(int *)(*(int *)(param_1 + -4) + 4) + 0x94);
  if (pcVar1 == (code *)0x0) {
    return;
  }
  (*pcVar1)(param_1 + -4);
  return;
}



//==== serial_write @ 00010154 size=96

int serial_write(int param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  int *piVar2;
  
  piVar2 = (int *)**(undefined4 **)(param_1 + 0x178);
  if (*(int *)(*piVar2 + 0x18) == 0) {
    return -0x13;
  }
  iVar1 = (**(code **)(piVar2[1] + 0x98))(param_1,*(undefined4 **)(param_1 + 0x178),param_2,param_3)
  ;
  if (-1 < iVar1) {
    return iVar1;
  }
  if (iVar1 == -0x13) {
    return -0x13;
  }
  if (iVar1 == -0xc) {
    return -0xc;
  }
  if (iVar1 != -0x5f) {
    iVar1 = -5;
  }
  return iVar1;
}



//==== serial_write_room @ 000101b4 size=28

void serial_write_room(int param_1)

{
  (**(code **)(*(int *)(**(int **)(param_1 + 0x178) + 4) + 0x9c))();
  return;
}



//==== serial_chars_in_buffer @ 000101d0 size=48

undefined4 serial_chars_in_buffer(int param_1)

{
  undefined4 uVar1;
  
  if ((*(byte *)(**(int **)(param_1 + 0x178) + 0xc) & 1) == 0) {
    uVar1 = (**(code **)(*(int *)(**(int **)(param_1 + 0x178) + 4) + 0xac))();
    return uVar1;
  }
  return 0;
}



//==== serial_throttle @ 00010200 size=36

void serial_throttle(int param_1)

{
  code *pcVar1;
  
  pcVar1 = *(code **)(*(int *)(**(int **)(param_1 + 0x178) + 4) + 0xb8);
  if (pcVar1 == (code *)0x0) {
    return;
  }
  (*pcVar1)();
  return;
}



//==== serial_unthrottle @ 00010224 size=36

void serial_unthrottle(int param_1)

{
  code *pcVar1;
  
  pcVar1 = *(code **)(*(int *)(**(int **)(param_1 + 0x178) + 4) + 0xbc);
  if (pcVar1 == (code *)0x0) {
    return;
  }
  (*pcVar1)();
  return;
}



//==== serial_ioctl @ 00010248 size=80

undefined4 serial_ioctl(int param_1,int param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  code *pcVar3;
  
  iVar2 = *(int *)(**(int **)(param_1 + 0x178) + 4);
  if (param_2 == 0x545c) {
    pcVar3 = *(code **)(iVar2 + 200);
    if (pcVar3 != (code *)0x0) {
      uVar1 = (*pcVar3)(param_1,param_3);
      return uVar1;
    }
  }
  else {
    pcVar3 = *(code **)(iVar2 + 0xa0);
    if (pcVar3 != (code *)0x0) {
      uVar1 = (*pcVar3)();
      return uVar1;
    }
  }
  return 0xfffffdfd;
}



//==== serial_break @ 0001029c size=40

undefined4 serial_break(int param_1)

{
  code *pcVar1;
  
  pcVar1 = *(code **)(*(int *)(**(int **)(param_1 + 0x178) + 4) + 0xa8);
  if (pcVar1 != (code *)0x0) {
    (*pcVar1)();
  }
  return 0;
}



//==== serial_tiocmget @ 000102c4 size=44

undefined4 serial_tiocmget(int param_1)

{
  undefined4 uVar1;
  code *pcVar2;
  
  pcVar2 = *(code **)(*(int *)(**(int **)(param_1 + 0x178) + 4) + 0xc0);
  if (pcVar2 == (code *)0x0) {
    return 0xffffffea;
  }
  uVar1 = (*pcVar2)();
  return uVar1;
}



//==== serial_tiocmset @ 000102f0 size=44

undefined4 serial_tiocmset(int param_1)

{
  undefined4 uVar1;
  code *pcVar2;
  
  pcVar2 = *(code **)(*(int *)(**(int **)(param_1 + 0x178) + 4) + 0xc4);
  if (pcVar2 == (code *)0x0) {
    return 0xffffffea;
  }
  uVar1 = (*pcVar2)();
  return uVar1;
}



//==== serial_get_icount @ 0001031c size=44

undefined4 serial_get_icount(int param_1)

{
  undefined4 uVar1;
  code *pcVar2;
  
  pcVar2 = *(code **)(*(int *)(**(int **)(param_1 + 0x178) + 4) + 0xcc);
  if (pcVar2 == (code *)0x0) {
    return 0xffffffea;
  }
  uVar1 = (*pcVar2)();
  return uVar1;
}



//==== serial_port_carrier_raised @ 00010348 size=48

undefined4 serial_port_carrier_raised(int param_1)

{
  undefined4 uVar1;
  code *pcVar2;
  
  pcVar2 = *(code **)(*(int *)(*(int *)(param_1 + -4) + 4) + 0xd4);
  if (pcVar2 == (code *)0x0) {
    return 1;
  }
  uVar1 = (*pcVar2)(param_1 + -4);
  return uVar1;
}



//==== serial_port_activate @ 00010378 size=120

int serial_port_activate(int param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  
  iVar2 = *(int *)(param_1 + -4);
  iVar1 = iVar2 + 0x38;
  mutex_lock(iVar1);
  if ((*(byte *)(iVar2 + 0xc) & 1) == 0) {
    iVar2 = (**(code **)(*(int *)(*(int *)(param_1 + -4) + 4) + 0x90))(param_2);
  }
  else {
    iVar2 = -0x13;
  }
  mutex_unlock(iVar1);
  if ((((iVar2 < 0) && (iVar2 != -0x13)) && (iVar2 != -0xc)) && (iVar2 != -0x5f)) {
    iVar2 = -5;
  }
  return iVar2;
}



//==== serial_port_dtr_rts @ 000103f0 size=84

void serial_port_dtr_rts(int param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  
  iVar1 = *(int *)(param_1 + -4);
  iVar2 = *(int *)(iVar1 + 4);
  if (*(int *)(iVar2 + 0xd0) == 0) {
    return;
  }
  mutex_lock(iVar1 + 0x38);
  if ((*(byte *)(iVar1 + 0xc) & 1) == 0) {
    (**(code **)(iVar2 + 0xd0))(param_1 + -4,param_2);
  }
  mutex_unlock(iVar1 + 0x38);
  return;
}



//==== serial_wait_until_sent @ 00010444 size=96

void serial_wait_until_sent(int param_1,undefined4 param_2)

{
  int iVar1;
  int *piVar2;
  
  piVar2 = *(int **)(param_1 + 0x178);
  iVar1 = *piVar2;
  if (*(int *)(*(int *)(iVar1 + 4) + 0xb0) == 0) {
    return;
  }
  mutex_lock(iVar1 + 0x38);
  if ((*(byte *)(iVar1 + 0xc) & 1) == 0) {
    (**(code **)(*(int *)(*piVar2 + 4) + 0xb0))(param_1,param_2);
  }
  mutex_unlock(iVar1 + 0x38);
  return;
}



//==== destroy_serial @ 000104a4 size=196

void destroy_serial(int param_1)

{
  byte bVar1;
  undefined4 *puVar2;
  int iVar3;
  code *pcVar4;
  int iVar5;
  
  iVar5 = param_1 + -0x34;
  if (*(char *)(param_1 + -0x27) != -1) {
    mutex_lock(&table_lock);
    bVar1 = *(byte *)(param_1 + -0x26);
    for (iVar3 = 0; iVar3 < (int)(uint)bVar1; iVar3 = iVar3 + 1) {
      (&serial_table)[(uint)*(byte *)(param_1 + -0x27) + iVar3] = 0;
    }
    mutex_unlock(&table_lock);
  }
  if (((*(byte *)(param_1 + -0x28) & 4) != 0) &&
     (pcVar4 = *(code **)(*(int *)(param_1 + -0x30) + 0x78), pcVar4 != (code *)0x0)) {
    (*pcVar4)(iVar5);
  }
  for (iVar3 = 0; iVar3 < (int)(uint)*(byte *)(param_1 + -0x25); iVar3 = iVar3 + 1) {
    puVar2 = *(undefined4 **)(iVar5 + iVar3 * 4 + 0x14);
    if (puVar2 != (undefined4 *)0x0) {
      *puVar2 = 0;
      put_device(puVar2 + 100);
    }
  }
  usb_put_intf(*(undefined4 *)(param_1 + -0x2c));
  usb_put_dev(*(undefined4 *)(param_1 + -0x34));
  kfree(iVar5);
  return;
}



//==== usb_serial_port_softint @ 00010570 size=20

void usb_serial_port_softint(int param_1)

{
  queue_work_on(4,system_wq,param_1 + 0x174);
  return;
}



//==== usb_serial_port_poison_urbs @ 00010588 size=60

void usb_serial_port_poison_urbs(int param_1)

{
  usb_poison_urb(*(undefined4 *)(param_1 + 0xf0));
  usb_poison_urb(*(undefined4 *)(param_1 + 0xf4));
  usb_poison_urb(*(undefined4 *)(param_1 + 0x124));
  usb_poison_urb(*(undefined4 *)(param_1 + 0x128));
  usb_poison_urb(*(undefined4 *)(param_1 + 0xc0));
  usb_poison_urb(*(undefined4 *)(param_1 + 0xd0));
  return;
}



//==== usb_serial_suspend @ 000105c4 size=136

int usb_serial_suspend(int param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  code *pcVar3;
  int iVar4;
  
  iVar1 = dev_get_drvdata(param_1 + 0x20);
  *(byte *)(iVar1 + 0xc) = *(byte *)(iVar1 + 0xc) | 2;
  pcVar3 = *(code **)(*(int *)(iVar1 + 4) + 0x84);
  if (pcVar3 == (code *)0x0) {
    iVar2 = 0;
  }
  else {
    iVar2 = (*pcVar3)(iVar1,param_2);
    if (iVar2 < 0) {
      *(byte *)(iVar1 + 0xc) = *(byte *)(iVar1 + 0xc) & 0xfd;
      return iVar2;
    }
  }
  for (iVar4 = 0; iVar4 < (int)(uint)*(byte *)(iVar1 + 0xe); iVar4 = iVar4 + 1) {
    if (*(int *)(iVar1 + iVar4 * 4 + 0x14) != 0) {
      usb_serial_port_poison_urbs();
    }
  }
  return iVar2;
}



//==== usb_serial_port_unpoison_urbs @ 0001064c size=60

void usb_serial_port_unpoison_urbs(int param_1)

{
  usb_unpoison_urb(*(undefined4 *)(param_1 + 0xf0));
  usb_unpoison_urb(*(undefined4 *)(param_1 + 0xf4));
  usb_unpoison_urb(*(undefined4 *)(param_1 + 0x124));
  usb_unpoison_urb(*(undefined4 *)(param_1 + 0x128));
  usb_unpoison_urb(*(undefined4 *)(param_1 + 0xc0));
  usb_unpoison_urb(*(undefined4 *)(param_1 + 0xd0));
  return;
}



//==== usb_serial_reset_resume @ 00010688 size=124

undefined4 usb_serial_reset_resume(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  code *pcVar3;
  int iVar4;
  
  iVar1 = dev_get_drvdata(param_1 + 0x20);
  for (iVar4 = 0; iVar4 < (int)(uint)*(byte *)(iVar1 + 0xe); iVar4 = iVar4 + 1) {
    if (*(int *)(iVar1 + iVar4 * 4 + 0x14) != 0) {
      usb_serial_port_unpoison_urbs();
    }
  }
  *(byte *)(iVar1 + 0xc) = *(byte *)(iVar1 + 0xc) & 0xfd;
  pcVar3 = *(code **)(*(int *)(iVar1 + 4) + 0x8c);
  if (pcVar3 == (code *)0x0) {
    *(byte *)(param_1 + 0x18) = *(byte *)(param_1 + 0x18) | 0x20;
    return 0xffffffa1;
  }
  uVar2 = (*pcVar3)(iVar1);
  return uVar2;
}



//==== usb_serial_port_release @ 00010704 size=136

void usb_serial_port_release(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 extraout_r1;
  undefined4 extraout_r2;
  
  usb_free_urb(*(undefined4 *)(param_1 + -0xd0));
  usb_free_urb(*(undefined4 *)(param_1 + -0xc0));
  usb_free_urb(*(undefined4 *)(param_1 + -0xa0));
  kfree(*(undefined4 *)(param_1 + -0xa8));
  usb_free_urb(*(undefined4 *)(param_1 + -0x9c));
  kfree(*(undefined4 *)(param_1 + -0xa4));
  usb_free_urb(*(undefined4 *)(param_1 + -0x6c));
  kfree(*(undefined4 *)(param_1 + -0x74));
  usb_free_urb(*(undefined4 *)(param_1 + -0x68));
  kfree(*(undefined4 *)(param_1 + -0x70));
  __kfifo_free(param_1 + -0x88);
  kfree(*(undefined4 *)(param_1 + -0xd4));
  kfree(*(undefined4 *)(param_1 + -200));
  tty_port_destroy(param_1 + -0x18c);
  kfree(param_1 + -400,extraout_r1,extraout_r2,param_4);
  return;
}



//==== usb_serial_port_work @ 0001078c size=8

void usb_serial_port_work(int param_1)

{
  func_0x000160c8(param_1 + -0x170);
  return;
}



//==== match_dynamic_id @ 00010794 size=100

undefined4 * match_dynamic_id(undefined4 param_1,int param_2)

{
  int iVar1;
  undefined4 *puVar2;
  int iVar3;
  
  iVar3 = param_2 + 0x54;
  _raw_spin_lock(iVar3);
  puVar2 = *(undefined4 **)(param_2 + 0x58);
  while( true ) {
    if (puVar2 == (undefined4 *)(param_2 + 0x58)) {
      _raw_spin_unlock(iVar3);
      return (undefined4 *)0x0;
    }
    iVar1 = usb_match_one_id(param_1,puVar2 + 2);
    if (iVar1 != 0) break;
    puVar2 = (undefined4 *)*puVar2;
  }
  _raw_spin_unlock(iVar3);
  return puVar2 + 2;
}



//==== serial_proc_open @ 000107f8 size=16

void serial_proc_open(undefined4 param_1,undefined4 param_2)

{
  single_open(param_2,serial_proc_show,0);
  return;
}



//==== serial_hangup @ 0001080c size=12

void serial_hangup(int param_1)

{
  tty_port_hangup(*(int *)(param_1 + 0x178) + 4);
  return;
}



//==== serial_set_termios @ 00010818 size=56

void serial_set_termios(int param_1,undefined4 param_2)

{
  code *pcVar1;
  
  pcVar1 = *(code **)(*(int *)(**(int **)(param_1 + 0x178) + 4) + 0xa4);
  if (pcVar1 == (code *)0x0) {
    tty_termios_copy_hw(param_1 + 0x80,param_2,param_2);
    return;
  }
  (*pcVar1)(param_1,*(int **)(param_1 + 0x178));
  return;
}



//==== serial_close @ 00010850 size=24

void serial_close(int param_1,undefined4 param_2)

{
  tty_port_close(*(int *)(param_1 + 0x178) + 4,param_1,param_2);
  return;
}



//==== serial_open @ 00010868 size=24

void serial_open(int param_1,undefined4 param_2)

{
  tty_port_open(*(int *)(param_1 + 0x178) + 4,param_1,param_2);
  return;
}



//==== usb_serial_deregister @ 00010880 size=84

void usb_serial_deregister(undefined4 *param_1)

{
  int iVar1;
  int *piVar2;
  
  printk(&DAT_00012e3e,*param_1);
  mutex_lock(&table_lock);
  piVar2 = (int *)param_1[4];
  iVar1 = param_1[3];
  *(int **)(iVar1 + 4) = piVar2;
  *piVar2 = iVar1;
  param_1[3] = 0x100100;
  param_1[4] = 0x200200;
  mutex_unlock(&table_lock);
  usb_serial_bus_deregister(param_1);
  return;
}



//==== usb_serial_register_drivers @ 000108e4 size=644

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int usb_serial_register_drivers(int *param_1,undefined4 param_2,undefined4 param_3)

{
  int *piVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  int *piVar5;
  int *piVar6;
  int *piVar7;
  int *piVar8;
  
  puVar2 = (undefined4 *)
           kmem_cache_alloc(_DAT_000161bc,0x80d0,param_3,&kmalloc_caches,param_1,param_3,param_3);
  if (puVar2 == (undefined4 *)0x0) {
    iVar3 = -0xc;
  }
  else {
    piVar5 = param_1 + -1;
    *puVar2 = param_2;
    *(byte *)(puVar2 + 0x1d) = *(byte *)(puVar2 + 0x1d) | 3;
    puVar2[4] = usb_serial_suspend;
    puVar2[5] = usb_serial_resume;
    puVar2[1] = usb_serial_probe;
    puVar2[2] = usb_serial_disconnect;
    do {
      piVar5 = piVar5 + 1;
      if (*piVar5 == 0) goto LAB_00010960;
    } while (*(int *)(*piVar5 + 0x8c) == 0);
    puVar2[6] = usb_serial_reset_resume;
LAB_00010960:
    iVar3 = usb_register_driver(puVar2,&__this_module,"usbserial");
    if (iVar3 == 0) {
      piVar5 = param_1;
      do {
        piVar7 = piVar5 + 1;
        if (*piVar5 == 0) {
          puVar2[9] = param_3;
          driver_attach(puVar2 + 0xd);
          return 0;
        }
        *(undefined4 **)(*piVar5 + 0x50) = puVar2;
        piVar8 = (int *)*piVar5;
        iVar3 = usb_disabled();
        if (iVar3 != 0) {
          iVar3 = -0x13;
          piVar8 = piVar5;
          break;
        }
        if (*piVar8 == 0) {
          *piVar8 = piVar8[5];
        }
        if (piVar8[0x14] == 0) {
          iVar3 = -0x16;
          warn_slowpath_fmt("drivers/usb/serial/usb-serial.c",0x542,
                            "Serial driver %s has no usb_driver\n",*piVar8);
          piVar8 = piVar5;
          break;
        }
        if (piVar8[0x24] == 0) {
          piVar8[0x24] = (int)usb_serial_generic_open;
        }
        if (piVar8[0x26] == 0) {
          piVar8[0x26] = (int)usb_serial_generic_write;
        }
        if (piVar8[0x25] == 0) {
          piVar8[0x25] = (int)usb_serial_generic_close;
        }
        if (piVar8[0x27] == 0) {
          piVar8[0x27] = (int)usb_serial_generic_write_room;
        }
        if (piVar8[0x2b] == 0) {
          piVar8[0x2b] = (int)usb_serial_generic_chars_in_buffer;
        }
        if ((piVar8[0x2d] != 0) && (piVar8[0x2c] == 0)) {
          piVar8[0x2c] = (int)usb_serial_generic_wait_until_sent;
        }
        if (piVar8[0x39] == 0) {
          piVar8[0x39] = (int)usb_serial_generic_read_bulk_callback;
        }
        if (piVar8[0x3a] == 0) {
          piVar8[0x3a] = (int)usb_serial_generic_write_bulk_callback;
        }
        if (piVar8[0x3b] == 0) {
          piVar8[0x3b] = (int)usb_serial_generic_process_read_urb;
        }
        if (piVar8[0x3c] == 0) {
          piVar8[0x3c] = (int)usb_serial_generic_prepare_write_buffer;
        }
        mutex_lock(&table_lock);
        piVar1 = (int *)usb_serial_driver_list;
        piVar6 = (int *)usb_serial_driver_list + 1;
        usb_serial_driver_list._0_4_ = piVar8 + 3;
        *piVar6 = (int)(piVar8 + 3);
        piVar8[3] = (int)piVar1;
        piVar8[4] = (int)&usb_serial_driver_list;
        iVar3 = usb_serial_bus_register(piVar8);
        if (iVar3 == 0) {
          printk(&DAT_00012ef1,*piVar8);
          piVar8 = piVar5;
        }
        else {
          printk(&DAT_00012ebd,iVar3,*piVar8);
          piVar6 = (int *)piVar8[4];
          iVar4 = piVar8[3];
          *(int **)(iVar4 + 4) = piVar6;
          *piVar6 = iVar4;
          piVar8[3] = 0x100100;
          piVar8[4] = 0x200200;
          piVar8 = piVar5;
        }
        mutex_unlock(&table_lock);
        piVar5 = piVar7;
      } while (iVar3 == 0);
      while (param_1 < piVar8) {
        piVar8 = piVar8 + -1;
        usb_serial_deregister(*piVar8);
      }
      usb_deregister(puVar2);
    }
  }
  return iVar3;
}



//==== usb_serial_deregister_drivers @ 00010bcc size=56

void usb_serial_deregister_drivers
               (int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 extraout_r1;
  undefined4 extraout_r2;
  int *piVar1;
  undefined4 uVar2;
  
  piVar1 = param_1 + -1;
  uVar2 = *(undefined4 *)(*param_1 + 0x50);
  while( true ) {
    piVar1 = piVar1 + 1;
    if (*piVar1 == 0) break;
    usb_serial_deregister();
  }
  usb_deregister(uVar2);
  kfree(uVar2,extraout_r1,extraout_r2,param_4);
  return;
}



//==== usb_serial_resume @ 00010c04 size=108

void usb_serial_resume(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 extraout_r1;
  undefined4 uVar2;
  undefined4 extraout_r2;
  undefined4 extraout_r2_00;
  undefined4 uVar3;
  code *pcVar4;
  int iVar5;
  undefined8 uVar6;
  
  uVar6 = dev_get_drvdata(param_1 + 0x20);
  uVar2 = (undefined4)((ulonglong)uVar6 >> 0x20);
  iVar1 = (int)uVar6;
  uVar3 = extraout_r2;
  for (iVar5 = 0; iVar5 < (int)(uint)*(byte *)(iVar1 + 0xe); iVar5 = iVar5 + 1) {
    if (*(int *)(iVar1 + iVar5 * 4 + 0x14) != 0) {
      usb_serial_port_unpoison_urbs();
      uVar2 = extraout_r1;
      uVar3 = extraout_r2_00;
    }
  }
  *(byte *)(iVar1 + 0xc) = *(byte *)(iVar1 + 0xc) & 0xfd;
  pcVar4 = *(code **)(*(int *)(iVar1 + 4) + 0x88);
  if (pcVar4 == (code *)0x0) {
    usb_serial_generic_resume(iVar1,uVar2,uVar3,param_4);
    return;
  }
  (*pcVar4)();
  return;
}



//==== usb_serial_get_by_index @ 00010c70 size=164

int usb_serial_get_by_index(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  int *piVar2;
  int iVar3;
  int iVar4;
  
  mutex_lock(&table_lock);
  iVar3 = (&serial_table)[param_1];
  if (iVar3 != 0) {
    iVar4 = iVar3 + 0x38;
    mutex_lock(iVar4);
    if ((*(byte *)(iVar3 + 0xc) & 1) == 0) {
      piVar2 = (int *)(iVar3 + 0x34);
      DataMemoryBarrier(0xf);
      do {
        iVar4 = *piVar2 + 1;
        bVar1 = (bool)hasExclusiveAccess(piVar2);
      } while (!bVar1);
      *piVar2 = iVar4;
      DataMemoryBarrier(0xf);
      if ((iVar4 < 2) && (__warned_9902 == '\0')) {
        warn_slowpath_null("include/linux/kref.h",0x2f,iVar4,0,param_4);
        __warned_9902 = '\x01';
      }
    }
    else {
      iVar3 = 0;
      mutex_unlock(iVar4);
    }
  }
  mutex_unlock(&table_lock);
  return iVar3;
}



//==== usb_serial_put @ 00010d24 size=48

void usb_serial_put(int param_1)

{
  bool bVar1;
  int *piVar2;
  int iVar3;
  
  piVar2 = (int *)(param_1 + 0x34);
  DataMemoryBarrier(0xf);
  do {
    iVar3 = *piVar2;
    bVar1 = (bool)hasExclusiveAccess(piVar2);
  } while (!bVar1);
  *piVar2 = iVar3 + -1;
  DataMemoryBarrier(0xf);
  if (iVar3 + -1 == 0) {
    destroy_serial();
    return;
  }
  return;
}



//==== usb_serial_disconnect @ 00010d54 size=224

void usb_serial_disconnect(int param_1)

{
  int iVar1;
  int iVar2;
  code *pcVar3;
  int iVar4;
  int iVar5;
  
  iVar1 = dev_get_drvdata(param_1 + 0x20);
  mutex_lock(iVar1 + 0x38);
  *(byte *)(iVar1 + 0xc) = *(byte *)(iVar1 + 0xc) | 1;
  mutex_unlock(iVar1 + 0x38);
  for (iVar5 = 0; iVar5 < (int)(uint)*(byte *)(iVar1 + 0xe); iVar5 = iVar5 + 1) {
    iVar4 = *(int *)(iVar1 + iVar5 * 4 + 0x14);
    if (iVar4 != 0) {
      iVar2 = tty_port_tty_get(iVar4 + 4);
      if (iVar2 != 0) {
        tty_vhangup();
        tty_kref_put(iVar2);
      }
      usb_serial_port_poison_urbs(iVar4);
      __wake_up(iVar4 + 0x58,1,1,0);
      cancel_work_sync(iVar4 + 0x174);
      if ((*(byte *)(iVar4 + 0x1b8) & 2) != 0) {
        device_del(iVar4 + 400);
      }
    }
  }
  pcVar3 = *(code **)(*(int *)(iVar1 + 4) + 0x74);
  if (pcVar3 != (code *)0x0) {
    (*pcVar3)(iVar1);
  }
  usb_serial_put(iVar1);
  _dev_info(param_1 + 0x20,"device disconnected\n");
  return;
}



//==== usb_serial_probe @ 00010e38 size=2556

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int usb_serial_probe(int param_1)

{
  byte bVar1;
  ushort uVar2;
  byte bVar3;
  int iVar4;
  undefined4 *puVar5;
  undefined4 uVar6;
  int *piVar7;
  int iVar8;
  uint uVar9;
  int iVar10;
  int iVar11;
  undefined4 *puVar12;
  undefined8 *puVar13;
  int iVar14;
  uint uVar15;
  int iVar16;
  int iVar17;
  int iVar18;
  int iVar19;
  uint uVar20;
  int iVar21;
  int iVar22;
  uint local_c4;
  uint local_bc;
  uint local_b8;
  int local_a8 [8];
  int local_88 [8];
  int local_68 [8];
  int local_48 [9];
  
  iVar16 = *(int *)(param_1 + 0x20);
  iVar17 = param_1 + 0x20;
  iVar18 = iVar16 + -0x68;
  mutex_lock(&table_lock);
  iVar14 = *(int *)(param_1 + 0x70);
  puVar13 = (undefined8 *)usb_serial_driver_list;
LAB_00010e70:
  puVar12 = (undefined4 *)((int)puVar13 + -0xc);
  if (puVar13 == &usb_serial_driver_list) {
LAB_00010ec4:
    mutex_unlock(&table_lock);
    return -0x13;
  }
  if ((*(int *)((int)puVar13 + 0x44) != iVar14 + -0x34) ||
     ((iVar4 = usb_match_id(param_1,*(undefined4 *)(puVar13 + -1)), iVar4 == 0 &&
      (iVar4 = match_dynamic_id(param_1,puVar12), iVar4 == 0)))) {
    puVar13 = *(undefined8 **)puVar13;
    goto LAB_00010e70;
  }
  if (puVar12 == (undefined4 *)0x0) goto LAB_00010ec4;
  iVar14 = try_module_get(*(undefined4 *)(puVar13 + 2));
  if (iVar14 == 0) {
    mutex_unlock(&table_lock);
    dev_err(iVar17,"module get failed, exiting\n");
    return -5;
  }
  mutex_unlock(&table_lock);
  puVar5 = (undefined4 *)kmem_cache_alloc(_DAT_000161bc,0x80d0);
  if (puVar5 == (undefined4 *)0x0) {
    module_put(*(undefined4 *)(puVar13 + 2));
    return -0xc;
  }
  uVar6 = usb_get_dev(iVar18);
  *puVar5 = uVar6;
  puVar5[1] = puVar12;
  uVar6 = usb_get_intf(param_1);
  puVar5[0xd] = 1;
  puVar5[2] = uVar6;
  __mutex_init(puVar5 + 0xe,"&serial->disc_mutex",&usb_serial_tty_driver);
  *(undefined1 *)((int)puVar5 + 0xd) = 0xff;
  if (*(int *)((int)puVar13 + 0x5c) != 0) {
    iVar14 = usb_match_id(param_1,*(undefined4 *)(puVar13 + -1));
    if (iVar14 == 0) {
      iVar14 = match_dynamic_id(param_1,puVar12);
    }
    iVar14 = (**(code **)((int)puVar13 + 0x5c))(puVar5,iVar14);
    if (iVar14 != 0) {
      usb_serial_put(puVar5);
      module_put(*(undefined4 *)(puVar13 + 2));
      return iVar14;
    }
  }
  iVar14 = *(int *)(param_1 + 4);
  uVar15 = 0;
  uVar20 = 0;
  local_bc = 0;
  bVar1 = *(byte *)(iVar14 + 4);
  local_c4 = 0;
  for (iVar4 = 0; iVar4 < (int)(uint)bVar1; iVar4 = iVar4 + 1) {
    iVar10 = iVar4 * 0x2c + *(int *)(iVar14 + 0x14);
    bVar3 = *(byte *)(iVar10 + 3) & 3;
    if (bVar3 == 2) {
      if (*(char *)(iVar10 + 2) < '\0') {
        local_68[uVar20] = iVar10;
        uVar20 = uVar20 + 1;
      }
      else {
        local_48[uVar15] = iVar10;
        uVar15 = uVar15 + 1;
      }
    }
    else if (bVar3 == 3) {
      if (*(char *)(iVar10 + 2) < '\0') {
        local_a8[local_c4] = iVar10;
        local_c4 = local_c4 + 1;
      }
      else {
        local_88[local_bc] = iVar10;
        local_bc = local_bc + 1;
      }
    }
  }
  iVar14 = *(int *)(iVar16 + 0x160);
  if (((iVar14 == 0x20080557 || iVar14 == 0x2303067b) || (iVar14 == -0x68dffa71)) ||
     (iVar14 == 0x511f5)) {
    iVar14 = *(int *)(*(int *)(iVar16 + 0x174) + 0x50);
    if (param_1 != iVar14) {
      iVar14 = *(int *)(iVar14 + 4);
      bVar1 = *(byte *)(iVar14 + 4);
      for (iVar4 = 0; iVar4 < (int)(uint)bVar1; iVar4 = iVar4 + 1) {
        iVar10 = iVar4 * 0x2c + *(int *)(iVar14 + 0x14);
        if (((*(byte *)(iVar10 + 3) & 3) == 3) && (*(char *)(iVar10 + 2) < '\0')) {
          local_a8[local_c4] = iVar10;
          local_c4 = local_c4 + 1;
        }
      }
    }
    if (uVar20 == 0 || uVar15 == 0) {
      _dev_info(iVar17,"PL-2303 hack: descriptors matched but endpoints did not\n");
      usb_serial_put(puVar5);
      module_put(*(undefined4 *)(puVar13 + 2));
      return -0x13;
    }
  }
  if ((*(code **)((int)puVar13 + 100) == (code *)0x0) ||
     (local_b8 = (**(code **)((int)puVar13 + 100))(puVar5), local_b8 == 0)) {
    local_b8 = (uint)*(byte *)((int)puVar13 + -4);
  }
  *(char *)(puVar5 + 4) = (char)local_c4;
  *(char *)((int)puVar5 + 0x11) = (char)local_bc;
  *(char *)((int)puVar5 + 0xe) = (char)local_b8;
  if ((int)uVar15 < (int)uVar20) {
    uVar9 = uVar20;
  }
  else {
    uVar9 = uVar15;
  }
  *(char *)((int)puVar5 + 0x12) = (char)uVar20;
  *(char *)((int)puVar5 + 0x13) = (char)uVar15;
  _dev_info(iVar17,"%s converter detected\n",*puVar12);
  if ((int)uVar9 < (int)(uint)*(byte *)((int)puVar5 + 0xe)) {
    uVar9 = (uint)*(byte *)((int)puVar5 + 0xe);
  }
  if ((int)uVar9 < (int)local_bc) {
    uVar9 = local_bc;
  }
  iVar14 = 0;
  if ((int)uVar9 < (int)local_c4) {
    uVar9 = local_c4;
  }
  *(char *)((int)puVar5 + 0xf) = (char)uVar9;
  for (; iVar14 < (int)uVar9; iVar14 = iVar14 + 1) {
    piVar7 = (int *)kmem_cache_alloc(_DAT_000161c8,0x80d0);
    if (piVar7 == (int *)0x0) goto LAB_000117b8;
    tty_port_init(piVar7 + 1);
    piVar7[0x5d] = -0x20;
    piVar7[0x5e] = (int)(piVar7 + 0x5e);
    piVar7[0x5f] = (int)(piVar7 + 0x5e);
    piVar7[0xc] = (int)&serial_port_ops;
    piVar7[0x2d] = 0;
    *piVar7 = (int)puVar5;
    piVar7[0x60] = (int)usb_serial_port_work;
    puVar5[iVar14 + 5] = piVar7;
    piVar7[0x78] = 0;
    piVar7[0x77] = (int)usb_serial_bus_type;
    piVar7[100] = iVar17;
    piVar7[0xb8] = (int)usb_serial_port_release;
    device_initialize(piVar7 + 100);
  }
  for (iVar14 = 0; iVar14 < (int)uVar20; iVar14 = iVar14 + 1) {
    iVar4 = local_68[iVar14];
    iVar10 = puVar5[iVar14 + 5];
    uVar9 = (uint)*(ushort *)(iVar4 + 4);
    if ((int)(uint)*(ushort *)(iVar4 + 4) < (int)*(uint *)(puVar5[1] + 0x60)) {
      uVar9 = *(uint *)(puVar5[1] + 0x60);
    }
    *(uint *)(iVar10 + 0xdc) = uVar9;
    iVar21 = 0;
    *(undefined1 *)(iVar10 + 0xe4) = *(undefined1 *)(iVar4 + 2);
    iVar19 = iVar10;
    do {
      _set_bit(iVar21,iVar10 + 0xf8);
      iVar8 = usb_alloc_urb(0,0xd0);
      *(int *)(iVar19 + 0xf0) = iVar8;
      if (iVar8 == 0) goto LAB_000117b8;
      iVar8 = __kmalloc(uVar9,0xd0);
      *(int *)(iVar19 + 0xe8) = iVar8;
      if (iVar8 == 0) goto LAB_000117b8;
      bVar1 = *(byte *)(iVar4 + 2);
      iVar21 = iVar21 + 1;
      iVar22 = *(int *)(iVar16 + -0x68);
      iVar11 = *(int *)(iVar19 + 0xf0);
      uVar6 = *(undefined4 *)(puVar5[1] + 0xe4);
      *(int *)(iVar11 + 0x40) = iVar8;
      *(undefined4 *)(iVar11 + 0x78) = uVar6;
      *(uint *)(iVar11 + 0x30) = (uint)bVar1 << 0xf | 0xc0000080 | iVar22 << 8;
      *(uint *)(iVar11 + 0x54) = uVar9;
      *(int *)(iVar11 + 0x28) = iVar18;
      *(int *)(iVar11 + 0x74) = iVar10;
      iVar19 = iVar19 + 4;
    } while (iVar21 != 2);
    *(undefined4 *)(iVar10 + 0xe0) = *(undefined4 *)(iVar10 + 0xf0);
    *(undefined4 *)(iVar10 + 0xd8) = *(undefined4 *)(iVar10 + 0xe8);
  }
  for (iVar14 = 0; iVar14 < (int)uVar15; iVar14 = iVar14 + 1) {
    iVar19 = local_48[iVar14];
    iVar10 = puVar5[iVar14 + 5];
    iVar4 = __kfifo_alloc(iVar10 + 0x108,0x1000,1,0xd0);
    if (iVar4 != 0) goto LAB_000117b8;
    iVar4 = 0;
    uVar20 = *(uint *)(puVar5[1] + 100);
    if (uVar20 == 0) {
      uVar20 = (uint)*(ushort *)(iVar19 + 4);
    }
    *(uint *)(iVar10 + 0x100) = uVar20;
    *(undefined1 *)(iVar10 + 0x130) = *(undefined1 *)(iVar19 + 2);
    iVar21 = iVar10;
    do {
      _set_bit(iVar4,iVar10 + 300);
      iVar8 = usb_alloc_urb(0,0xd0);
      *(int *)(iVar21 + 0x124) = iVar8;
      if (iVar8 == 0) goto LAB_000117b8;
      iVar8 = __kmalloc(uVar20,0xd0);
      *(int *)(iVar21 + 0x11c) = iVar8;
      if (iVar8 == 0) goto LAB_000117b8;
      iVar4 = iVar4 + 1;
      iVar11 = *(int *)(iVar21 + 0x124);
      uVar6 = *(undefined4 *)(puVar5[1] + 0xe8);
      *(uint *)(iVar11 + 0x30) =
           (uint)*(byte *)(iVar19 + 2) << 0xf | 0xc0000000 | *(int *)(iVar16 + -0x68) << 8;
      *(int *)(iVar11 + 0x40) = iVar8;
      *(undefined4 *)(iVar11 + 0x78) = uVar6;
      *(uint *)(iVar11 + 0x54) = uVar20;
      *(int *)(iVar11 + 0x74) = iVar10;
      *(int *)(iVar11 + 0x28) = iVar18;
      iVar21 = iVar21 + 4;
    } while (iVar4 != 2);
    *(undefined4 *)(iVar10 + 0x104) = *(undefined4 *)(iVar10 + 0x124);
    *(undefined4 *)(iVar10 + 0xfc) = *(undefined4 *)(iVar10 + 0x11c);
  }
  if (*(int *)(puVar5[1] + 0xdc) != 0) {
    iVar14 = 0;
    while (iVar14 < (int)local_c4) {
      iVar19 = local_a8[iVar14];
      iVar10 = puVar5[iVar14 + 5];
      iVar4 = usb_alloc_urb(0,0xd0);
      *(int *)(iVar10 + 0xc0) = iVar4;
      if (iVar4 == 0) goto LAB_000117b8;
      uVar2 = *(ushort *)(iVar19 + 4);
      *(undefined1 *)(iVar10 + 0xc4) = *(undefined1 *)(iVar19 + 2);
      iVar4 = __kmalloc((uint)uVar2,0xd0);
      *(int *)(iVar10 + 0xbc) = iVar4;
      if (iVar4 == 0) goto LAB_000117b8;
      bVar1 = *(byte *)(iVar19 + 2);
      iVar14 = iVar14 + 1;
      iVar21 = *(int *)(iVar16 + -0x68);
      uVar15 = (uint)*(byte *)(iVar19 + 6);
      iVar19 = *(int *)(iVar10 + 0xc0);
      uVar6 = *(undefined4 *)(puVar5[1] + 0xdc);
      *(int *)(iVar19 + 0x28) = iVar18;
      *(uint *)(iVar19 + 0x30) = (uint)bVar1 << 0xf | 0x40000080 | iVar21 << 8;
      *(int *)(iVar19 + 0x40) = iVar4;
      *(uint *)(iVar19 + 0x54) = (uint)uVar2;
      *(undefined4 *)(iVar19 + 0x78) = uVar6;
      *(int *)(iVar19 + 0x74) = iVar10;
      iVar4 = *(int *)(iVar16 + -0x4c);
      *(undefined4 *)(iVar19 + 100) = 0xffffffff;
      if (iVar4 == 3 || iVar4 == 5) {
        uVar15 = 1 << (uVar15 - 1 & 0xff);
      }
      *(uint *)(iVar19 + 0x6c) = uVar15;
    }
  }
  if (*(int *)(puVar5[1] + 0xe0) != 0) {
    iVar14 = 0;
    while (iVar14 < (int)local_bc) {
      iVar19 = local_88[iVar14];
      iVar10 = puVar5[iVar14 + 5];
      iVar4 = usb_alloc_urb(0,0xd0);
      *(int *)(iVar10 + 0xd0) = iVar4;
      if (iVar4 == 0) goto LAB_000117b8;
      uVar15 = (uint)*(ushort *)(iVar19 + 4);
      *(uint *)(iVar10 + 0xcc) = uVar15;
      *(undefined1 *)(iVar10 + 0xd4) = *(undefined1 *)(iVar19 + 2);
      iVar4 = __kmalloc(uVar15,0xd0);
      *(int *)(iVar10 + 200) = iVar4;
      if (iVar4 == 0) goto LAB_000117b8;
      bVar1 = *(byte *)(iVar19 + 2);
      iVar14 = iVar14 + 1;
      iVar21 = *(int *)(iVar16 + -0x68);
      uVar20 = (uint)*(byte *)(iVar19 + 6);
      iVar19 = *(int *)(iVar10 + 0xd0);
      uVar6 = *(undefined4 *)(puVar5[1] + 0xe0);
      *(int *)(iVar19 + 0x28) = iVar18;
      *(uint *)(iVar19 + 0x30) = (uint)bVar1 << 0xf | 0x40000000 | iVar21 << 8;
      *(int *)(iVar19 + 0x40) = iVar4;
      *(uint *)(iVar19 + 0x54) = uVar15;
      *(undefined4 *)(iVar19 + 0x78) = uVar6;
      *(int *)(iVar19 + 0x74) = iVar10;
      iVar4 = *(int *)(iVar16 + -0x4c);
      *(undefined4 *)(iVar19 + 100) = 0xffffffff;
      if (iVar4 == 3 || iVar4 == 5) {
        uVar20 = 1 << (uVar20 - 1 & 0xff);
      }
      *(uint *)(iVar19 + 0x6c) = uVar20;
    }
  }
  dev_set_drvdata(iVar17,puVar5);
  if (*(code **)(puVar13 + 0xc) == (code *)0x0) {
    *(byte *)(puVar5 + 3) = *(byte *)(puVar5 + 3) | 4;
  }
  else {
    iVar14 = (**(code **)(puVar13 + 0xc))(puVar5);
    if (iVar14 < 0) goto LAB_000117b8;
    *(byte *)(puVar5 + 3) = *(byte *)(puVar5 + 3) | 4;
    if (iVar14 != 0) {
      *(undefined1 *)((int)puVar5 + 0xe) = 0;
LAB_000117a8:
      module_put(*(undefined4 *)(puVar13 + 2));
      return 0;
    }
  }
  *(byte *)(puVar5 + 3) = *(byte *)(puVar5 + 3) | 1;
  mutex_lock(&table_lock);
  uVar15 = 0;
  do {
    if ((&serial_table)[uVar15] == 0) {
      uVar20 = 1;
      while( true ) {
        if (local_b8 - 1 < uVar20) {
          iVar14 = 0;
          for (uVar20 = uVar15; (uVar20 < uVar15 + local_b8 && (uVar20 < 0xfe)); uVar20 = uVar20 + 1
              ) {
            *(undefined4 **)((int)&serial_table + iVar14 + uVar15 * 4) = puVar5;
            *(char *)(*(int *)((int)puVar5 + iVar14 + 0x14) + 0xb8) = (char)uVar20;
            iVar14 = iVar14 + 4;
          }
          mutex_unlock(&table_lock);
          *(char *)((int)puVar5 + 0xd) = (char)uVar15;
          for (iVar14 = 0; iVar14 < (int)local_b8; iVar14 = iVar14 + 1) {
            iVar16 = puVar5[iVar14 + 5];
            dev_set_name(iVar16 + 400,"ttyUSB%d",*(undefined1 *)(iVar16 + 0xb8));
            if ((*(byte *)(iVar16 + 0x1ec) & 4) == 0) {
              *(byte *)(iVar16 + 0x1ec) = *(byte *)(iVar16 + 0x1ec) | 2;
            }
            iVar16 = device_add(iVar16 + 400);
            if (iVar16 != 0) {
              dev_err(iVar17,"Error registering port device, continuing\n");
            }
          }
          *(byte *)(puVar5 + 3) = *(byte *)(puVar5 + 3) & 0xfe;
          goto LAB_000117a8;
        }
        uVar9 = uVar20 + uVar15;
        if ((0xfd < uVar9) || ((&serial_table)[uVar15 + uVar20] != 0)) break;
        uVar20 = uVar20 + 1;
      }
    }
    else {
      uVar9 = uVar15;
    }
    uVar15 = uVar9 + 1;
  } while (uVar15 < 0xfe);
  mutex_unlock(&table_lock);
  dev_err(iVar17,"No more free serial devices\n");
LAB_000117b8:
  usb_serial_put(puVar5);
  module_put(*(undefined4 *)(puVar13 + 2));
  return -5;
}



//==== serial_proc_show @ 00011880 size=280

undefined4 serial_proc_show(undefined4 param_1)

{
  int *piVar1;
  int iVar2;
  char acStack_38 [40];
  
  seq_puts(param_1,"usbserinfo:1.0 driver:2.0\n");
  iVar2 = 0;
  do {
    piVar1 = (int *)usb_serial_get_by_index(iVar2);
    if (piVar1 != (int *)0x0) {
      seq_printf(param_1,&DAT_0001303a,iVar2);
      if (*(int *)(piVar1[1] + 0x1c) != 0) {
        seq_printf(param_1," module:%s",*(int *)(piVar1[1] + 0x1c) + 0xc);
      }
      seq_printf(param_1," name:\"%s\"",*(undefined4 *)piVar1[1]);
      seq_printf(param_1," vendor:%04x product:%04x",*(undefined2 *)(*piVar1 + 0x1c8),
                 *(undefined2 *)(*piVar1 + 0x1ca));
      seq_printf(param_1," num_ports:%d",*(undefined1 *)((int)piVar1 + 0xe));
      seq_printf(param_1," port:%d",(iVar2 - (uint)*(byte *)((int)piVar1 + 0xd)) + 1);
      snprintf(acStack_38,0x28,"usb-%s-%s",*(char **)(*(int *)(*piVar1 + 0x34) + 8),
               (char *)(*piVar1 + 4));
      seq_printf(param_1," path:%s",acStack_38);
      seq_putc(param_1,10);
      usb_serial_put(piVar1);
      mutex_unlock(piVar1 + 0xe);
    }
    iVar2 = iVar2 + 1;
  } while (iVar2 != 0xfe);
  return 0;
}



//==== serial_cleanup @ 000119bc size=96

void serial_cleanup(int param_1)

{
  byte bVar1;
  int *piVar2;
  int iVar3;
  undefined4 uVar4;
  
  piVar2 = *(int **)(param_1 + 0x178);
  bVar1 = *(byte *)(piVar2 + 0x1b);
  if ((bVar1 & 1) != 0) {
    return;
  }
  *(uint *)(param_1 + 0x178) = bVar1 & 1;
  iVar3 = *piVar2;
  uVar4 = *(undefined4 *)(*(int *)(iVar3 + 4) + 0x1c);
  mutex_lock(iVar3 + 0x38);
  if ((*(byte *)(iVar3 + 0xc) & 1) == 0) {
    usb_autopm_put_interface(*(undefined4 *)(iVar3 + 8));
  }
  mutex_unlock(iVar3 + 0x38);
  usb_serial_put(iVar3);
  module_put(uVar4);
  return;
}



//==== serial_install @ 00011a1c size=220

int serial_install(undefined4 param_1,int param_2)

{
  int iVar1;
  code *pcVar2;
  int iVar3;
  int iVar4;
  
  iVar3 = *(int *)(param_2 + 0x14);
  iVar1 = usb_serial_get_by_index(iVar3);
  if (iVar1 == 0) {
    iVar3 = -0x13;
  }
  else {
    iVar4 = *(int *)(iVar1 + (iVar3 - (uint)*(byte *)(iVar1 + 0xd)) * 4 + 0x14);
    if ((iVar4 == 0) ||
       (iVar3 = try_module_get(*(undefined4 *)(*(int *)(iVar1 + 4) + 0x1c)), iVar3 == 0)) {
      iVar3 = -0x13;
    }
    else {
      iVar3 = usb_autopm_get_interface(*(undefined4 *)(iVar1 + 8));
      if (iVar3 == 0) {
        iVar3 = tty_port_install(iVar4 + 4,param_1,param_2);
        if (iVar3 == 0) {
          mutex_unlock(iVar1 + 0x38);
          pcVar2 = *(code **)(*(int *)(iVar1 + 4) + 0xd8);
          if (pcVar2 != (code *)0x0) {
            (*pcVar2)(param_2);
          }
          *(int *)(param_2 + 0x178) = iVar4;
          return 0;
        }
        usb_autopm_put_interface(*(undefined4 *)(iVar1 + 8));
      }
      module_put(*(undefined4 *)(*(int *)(iVar1 + 4) + 0x1c));
    }
    usb_serial_put(iVar1);
    mutex_unlock(iVar1 + 0x38);
  }
  return iVar3;
}



//==== usb_serial_handle_break @ 00011af8 size=48

bool usb_serial_handle_break(int param_1)

{
  bool bVar1;
  
  bVar1 = *(int *)(param_1 + 0x188) == 0;
  if (bVar1) {
    *(int *)(param_1 + 0x188) = jiffies + 0x9c4;
  }
  else {
    *(undefined4 *)(param_1 + 0x188) = 0;
  }
  return bVar1;
}



//==== usb_serial_generic_chars_in_buffer @ 00011b2c size=72

int usb_serial_generic_chars_in_buffer
              (int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 extraout_r2;
  int iVar3;
  int iVar4;
  int iVar5;
  
  iVar5 = *(int *)(param_1 + 0x178);
  if (*(int *)(iVar5 + 0x100) == 0) {
    return 0;
  }
  uVar1 = _raw_spin_lock_irqsave(iVar5 + 0xb4);
  iVar3 = *(int *)(iVar5 + 0x10c);
  iVar2 = *(int *)(iVar5 + 0x160);
  iVar4 = *(int *)(iVar5 + 0x108);
  _raw_spin_unlock_irqrestore(iVar5 + 0xb4,uVar1,extraout_r2,iVar4,param_4);
  return (iVar2 - iVar3) + iVar4;
}



//==== usb_serial_generic_throttle @ 00011b74 size=44

void usb_serial_generic_throttle
               (int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 extraout_r2;
  int iVar2;
  int iVar3;
  
  iVar3 = *(int *)(param_1 + 0x178);
  iVar2 = iVar3 + 0xb4;
  uVar1 = _raw_spin_lock_irqsave(iVar2);
  *(undefined1 *)(iVar3 + 0x185) = 1;
  _raw_spin_unlock_irqrestore(iVar2,uVar1,extraout_r2,param_4);
  return;
}



//==== usb_serial_generic_msr_changed @ 00011ba0 size=276

bool usb_serial_generic_msr_changed(int param_1,uint param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  int iVar9;
  int iVar10;
  int iVar11;
  int iVar12;
  int iVar13;
  bool bVar14;
  
  iVar10 = *(int *)(param_1 + 0x178);
  if (((*(uint *)(param_1 + 0x124) & 0x200000) == 0) && (*(int *)(iVar10 + 100) < 0)) {
    uVar1 = _raw_spin_lock_irqsave(iVar10 + 0xb4);
    iVar13 = *(int *)(iVar10 + 0x134);
    iVar12 = *(int *)(iVar10 + 0x138);
    iVar11 = *(int *)(iVar10 + 0x13c);
    iVar2 = *(int *)(iVar10 + 0x144);
    iVar4 = *(int *)(iVar10 + 0x148);
    iVar6 = *(int *)(iVar10 + 0x14c);
    iVar8 = *(int *)(iVar10 + 0x150);
    iVar3 = *(int *)(iVar10 + 0x154);
    iVar5 = *(int *)(iVar10 + 0x158);
    iVar7 = *(int *)(iVar10 + 0x15c);
    iVar9 = *(int *)(iVar10 + 0x140);
    _raw_spin_unlock_irqrestore(iVar10 + 0xb4,uVar1);
    if (((((param_2 & 0x80) == 0) || (iVar11 == param_3[2])) &&
        (((param_2 & 0x100) == 0 || (iVar12 == param_3[1])))) &&
       (((param_2 & 0x40) == 0 || (iVar9 == param_3[3])))) {
      bVar14 = false;
      if ((param_2 & 0x20) != 0) {
        bVar14 = iVar13 != *param_3;
      }
    }
    else {
      bVar14 = true;
    }
    *param_3 = iVar13;
    param_3[1] = iVar12;
    param_3[2] = iVar11;
    param_3[3] = iVar9;
    param_3[4] = iVar2;
    param_3[5] = iVar4;
    param_3[6] = iVar6;
    param_3[7] = iVar8;
    param_3[8] = iVar3;
    param_3[9] = iVar5;
    param_3[10] = iVar7;
  }
  else {
    bVar14 = true;
  }
  return bVar14;
}



//==== usb_serial_generic_get_icount @ 00011cb4 size=176

undefined4 usb_serial_generic_get_icount(int param_1,undefined4 *param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int iVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  undefined4 uVar8;
  undefined4 uVar9;
  undefined4 uVar10;
  undefined4 uVar11;
  undefined4 uVar12;
  undefined4 uVar13;
  
  iVar5 = *(int *)(param_1 + 0x178);
  uVar1 = _raw_spin_lock_irqsave(iVar5 + 0xb4);
  uVar3 = *(undefined4 *)(iVar5 + 0x138);
  uVar4 = *(undefined4 *)(iVar5 + 0x13c);
  uVar12 = *(undefined4 *)(iVar5 + 0x140);
  uVar13 = *(undefined4 *)(iVar5 + 0x134);
  uVar11 = *(undefined4 *)(iVar5 + 0x144);
  uVar10 = *(undefined4 *)(iVar5 + 0x148);
  uVar9 = *(undefined4 *)(iVar5 + 0x14c);
  uVar8 = *(undefined4 *)(iVar5 + 0x150);
  uVar7 = *(undefined4 *)(iVar5 + 0x154);
  uVar2 = *(undefined4 *)(iVar5 + 0x158);
  uVar6 = *(undefined4 *)(iVar5 + 0x15c);
  _raw_spin_unlock_irqrestore(iVar5 + 0xb4,uVar1);
  param_2[2] = uVar4;
  *param_2 = uVar13;
  param_2[1] = uVar3;
  param_2[3] = uVar12;
  param_2[5] = uVar11;
  param_2[4] = uVar10;
  param_2[6] = uVar9;
  param_2[8] = uVar8;
  param_2[7] = uVar7;
  param_2[9] = uVar2;
  param_2[10] = uVar6;
  return 0;
}



//==== usb_serial_generic_write_start @ 00011d64 size=380

int usb_serial_generic_write_start
              (int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  int *piVar5;
  int *piVar6;
  int *piVar7;
  
  piVar6 = param_1 + 0x59;
  iVar1 = _test_and_set_bit(0,piVar6,param_3,param_4,param_4);
  if (iVar1 == 0) {
    piVar5 = param_1 + 0x2d;
    piVar7 = param_1 + 0x4b;
    do {
      uVar2 = _raw_spin_lock_irqsave(piVar5);
      if ((param_1[0x4b] == 0) || (param_1[0x42] == param_1[0x43])) {
        DataMemoryBarrier(0xf);
        _clear_bit(0,piVar6);
        _raw_spin_unlock_irqrestore(piVar5,uVar2);
        return 0;
      }
      iVar3 = _find_first_bit_le(piVar7,2);
      _raw_spin_unlock_irqrestore(piVar5,uVar2);
      iVar1 = param_1[iVar3 + 0x49];
      iVar4 = (**(code **)(*(int *)(*param_1 + 4) + 0xf0))
                        (param_1,*(undefined4 *)(iVar1 + 0x40),param_1[0x40]);
      *(int *)(iVar1 + 0x54) = iVar4;
      uVar2 = _raw_spin_lock_irqsave(piVar5);
      param_1[0x58] = param_1[0x58] + iVar4;
      _raw_spin_unlock_irqrestore(piVar5,uVar2);
      _clear_bit(iVar3,piVar7);
      iVar1 = usb_submit_urb(iVar1,0x20);
    } while (iVar1 == 0);
    if (((*(byte *)(param_1 + 0x1b) & 1) == 0) || (__print_once_25840 == '\0')) {
      __print_once_25840 = '\x01';
      dev_err(param_1 + 100,"%s - error submitting urb: %d\n","usb_serial_generic_write_start",iVar1
             );
    }
    _set_bit(iVar3,piVar7);
    uVar2 = _raw_spin_lock_irqsave(piVar5);
    param_1[0x58] = param_1[0x58] - iVar4;
    _raw_spin_unlock_irqrestore(piVar5,uVar2);
    DataMemoryBarrier(0xf);
    _clear_bit(0,piVar6);
  }
  else {
    iVar1 = 0;
  }
  return iVar1;
}



//==== usb_serial_generic_wait_until_sent @ 00011eec size=168

void usb_serial_generic_wait_until_sent(int param_1,uint param_2)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  int *piVar4;
  undefined1 auStack_98 [128];
  
  piVar4 = *(int **)(param_1 + 0x178);
  iVar1 = tty_termios_baud_rate();
  if (iVar1 == 0) {
    iVar1 = 0x2580;
  }
  uVar2 = __aeabi_uidiv(5000,iVar1);
  iVar1 = param_2 + jiffies;
  if (uVar2 == 0) {
    uVar2 = 1;
  }
  if (uVar2 < param_2) {
    param_2 = uVar2;
  }
  while( true ) {
    iVar3 = (**(code **)(*(int *)(*piVar4 + 4) + 0xb4))(piVar4);
    if (iVar3 != 0) {
      return;
    }
    schedule_timeout_interruptible(param_2);
    if ((**(uint **)(*(int *)(((uint)(auStack_98 + 0x80) & 0xffffe000) + 0x10) + 8) & 1) != 0)
    break;
    if (iVar1 - jiffies < 0) {
      return;
    }
  }
  return;
}



//==== usb_serial_generic_submit_read_urb @ 00011f98 size=120

int usb_serial_generic_submit_read_urb
              (int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  
  iVar1 = _test_and_clear_bit(param_2,param_1 + 0xf8,param_3,param_4,param_4);
  if ((iVar1 == 0) ||
     (iVar1 = usb_submit_urb(*(undefined4 *)(param_1 + (param_2 + 0x3c) * 4),param_3), iVar1 == 0))
  {
    return 0;
  }
  if (iVar1 != -1) {
    dev_err(param_1 + 400,"%s - usb_submit_urb failed: %d\n","usb_serial_generic_submit_read_urb",
            iVar1);
  }
  _set_bit(param_2,param_1 + 0xf8);
  return iVar1;
}



//==== usb_serial_generic_submit_read_urbs @ 00012018 size=104

int usb_serial_generic_submit_read_urbs(int param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  
  iVar1 = usb_serial_generic_submit_read_urb(param_1,0,param_2);
  if (iVar1 == 0) {
    iVar1 = usb_serial_generic_submit_read_urb(param_1,1,param_2);
    if (iVar1 == 0) {
      return 0;
    }
    iVar2 = 1;
  }
  else {
    iVar2 = 0;
  }
  usb_kill_urb(*(undefined4 *)(param_1 + (iVar2 + 0x3c) * 4));
  if (iVar2 != 0) {
    usb_kill_urb(*(undefined4 *)(param_1 + 0xf0));
  }
  return iVar1;
}



//==== usb_serial_generic_resume @ 00012080 size=132

undefined4
usb_serial_generic_resume(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 extraout_r2;
  undefined4 extraout_r2_00;
  int iVar3;
  int iVar4;
  int iVar5;
  
  iVar3 = 0;
  for (iVar5 = 0; iVar5 < (int)(uint)*(byte *)(param_1 + 0xe); iVar5 = iVar5 + 1) {
    iVar4 = *(int *)(param_1 + iVar5 * 4 + 0x14);
    if (*(int *)(iVar4 + 100) < 0) {
      if ((*(int *)(iVar4 + 0xdc) != 0) &&
         (iVar1 = usb_serial_generic_submit_read_urbs
                            (iVar4,0x10,param_3,*(int *)(iVar4 + 0xdc),param_4),
         param_3 = extraout_r2, iVar1 < 0)) {
        iVar3 = iVar3 + 1;
      }
      if ((*(int *)(iVar4 + 0x100) != 0) &&
         (iVar4 = usb_serial_generic_write_start(iVar4), param_3 = extraout_r2_00, iVar4 < 0)) {
        iVar3 = iVar3 + 1;
      }
    }
  }
  if (iVar3 == 0) {
    uVar2 = 0;
  }
  else {
    uVar2 = 0xfffffffb;
  }
  return uVar2;
}



//==== usb_serial_generic_read_bulk_callback @ 00012104 size=160

void usb_serial_generic_read_bulk_callback
               (int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int *piVar2;
  int *piVar3;
  undefined4 uVar4;
  
  piVar2 = *(int **)(param_1 + 0x74);
  if (param_1 == piVar2[0x3c]) {
    uVar4 = 0;
  }
  else if (param_1 == piVar2[0x3d]) {
    uVar4 = 1;
  }
  else {
    uVar4 = 2;
  }
  _set_bit(uVar4,piVar2 + 0x3e);
  if (*(int *)(param_1 + 0x38) != 0) {
    return;
  }
  piVar3 = piVar2 + 0x2d;
  (**(code **)(*(int *)(*piVar2 + 4) + 0xec))(param_1);
  uVar1 = _raw_spin_lock_irqsave(piVar3);
  *(char *)(piVar2 + 0x61) = *(char *)((int)piVar2 + 0x185);
  if (*(char *)((int)piVar2 + 0x185) == '\0') {
    _raw_spin_unlock_irqrestore(piVar3,uVar1);
    usb_serial_generic_submit_read_urb(piVar2,uVar4,0x20,param_4);
    return;
  }
  _raw_spin_unlock_irqrestore(piVar3,uVar1);
  return;
}



//==== usb_serial_generic_write_bulk_callback @ 000121a4 size=168

void usb_serial_generic_write_bulk_callback(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  
  iVar2 = *(int *)(param_1 + 0x74);
  iVar5 = *(int *)(param_1 + 0x38);
  if (*(int *)(iVar2 + 0x124) == param_1) {
    uVar4 = 0;
  }
  else if (*(int *)(iVar2 + 0x128) == param_1) {
    uVar4 = 1;
  }
  else {
    uVar4 = 2;
  }
  iVar3 = iVar2 + 0xb4;
  uVar1 = _raw_spin_lock_irqsave(iVar3);
  *(int *)(iVar2 + 0x160) = *(int *)(iVar2 + 0x160) - *(int *)(param_1 + 0x54);
  _set_bit(uVar4,iVar2 + 300);
  _raw_spin_unlock_irqrestore(iVar3,uVar1);
  if (iVar5 == 0) {
    usb_serial_generic_write_start(iVar2);
  }
  else {
    uVar4 = _raw_spin_lock_irqsave(iVar3);
    *(undefined4 *)(iVar2 + 0x10c) = *(undefined4 *)(iVar2 + 0x108);
    _raw_spin_unlock_irqrestore(iVar3,uVar4);
  }
  usb_serial_port_softint(iVar2);
  return;
}



//==== usb_serial_generic_unthrottle @ 0001224c size=68

void usb_serial_generic_unthrottle(int param_1)

{
  char cVar1;
  int iVar2;
  
  iVar2 = *(int *)(param_1 + 0x178);
  _raw_spin_lock_irq(iVar2 + 0xb4);
  cVar1 = *(char *)(iVar2 + 0x184);
  *(undefined1 *)(iVar2 + 0x185) = 0;
  *(undefined1 *)(iVar2 + 0x184) = 0;
  _raw_spin_unlock_irq(iVar2 + 0xb4);
  if (cVar1 == '\0') {
    return;
  }
  usb_serial_generic_submit_read_urbs(iVar2,0xd0);
  return;
}



//==== usb_serial_generic_tiocmiwait @ 00012290 size=304

int usb_serial_generic_tiocmiwait(int param_1,undefined4 param_2)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined1 auStack_58 [4];
  undefined4 local_54;
  undefined *local_50;
  undefined4 *****local_4c;
  undefined4 *****local_48;
  undefined4 local_44;
  undefined4 uStack_40;
  undefined4 uStack_3c;
  undefined4 uStack_38;
  undefined4 local_34;
  undefined4 uStack_30;
  undefined4 uStack_2c;
  undefined4 uStack_28;
  undefined4 local_24;
  undefined4 uStack_20;
  undefined4 uStack_1c;
  
  iVar3 = *(int *)(param_1 + 0x178);
  uVar1 = _raw_spin_lock_irqsave(iVar3 + 0xb4);
  local_44 = *(undefined4 *)(iVar3 + 0x134);
  uStack_40 = *(undefined4 *)(iVar3 + 0x138);
  uStack_3c = *(undefined4 *)(iVar3 + 0x13c);
  uStack_38 = *(undefined4 *)(iVar3 + 0x140);
  local_34 = *(undefined4 *)(iVar3 + 0x144);
  uStack_30 = *(undefined4 *)(iVar3 + 0x148);
  uStack_2c = *(undefined4 *)(iVar3 + 0x14c);
  uStack_28 = *(undefined4 *)(iVar3 + 0x150);
  local_24 = *(undefined4 *)(iVar3 + 0x154);
  uStack_20 = *(undefined4 *)(iVar3 + 0x158);
  uStack_1c = *(undefined4 *)(iVar3 + 0x15c);
  _raw_spin_unlock_irqrestore(iVar3 + 0xb4,uVar1);
  iVar2 = usb_serial_generic_msr_changed(param_1,param_2,&local_44);
  if (iVar2 == 0) {
    memset(auStack_58,0,0x14);
    local_54 = *(undefined4 *)(((uint)auStack_58 & 0xffffe000) + 0x10);
    local_50 = &autoremove_wake_function;
    local_4c = &local_4c;
    local_48 = local_4c;
    while( true ) {
      prepare_to_wait(iVar3 + 0x58,auStack_58,1);
      iVar2 = usb_serial_generic_msr_changed(param_1,param_2,&local_44);
      if (iVar2 != 0) break;
      if ((**(uint **)(*(int *)(((uint)auStack_58 & 0xffffe000) + 0x10) + 8) & 1) != 0) {
        iVar2 = -0x200;
        goto LAB_000123a0;
      }
      schedule();
    }
    iVar2 = 0;
LAB_000123a0:
    finish_wait(iVar3 + 0x58,auStack_58);
    if (iVar2 != 0) {
      return iVar2;
    }
  }
  iVar2 = 0;
  if ((*(uint *)(param_1 + 0x124) & 0x200000) != 0) {
    iVar2 = -5;
  }
  if (-1 < *(int *)(iVar3 + 100)) {
    iVar2 = -5;
  }
  return iVar2;
}



//==== usb_serial_handle_sysrq_char @ 000123c8 size=104

byte usb_serial_handle_sysrq_char(int param_1,int param_2)

{
  if (*(int *)(param_1 + 0x188) == 0) {
    return 0;
  }
  if ((*(byte *)(param_1 + 0x6c) & 1) == 0) {
    return *(byte *)(param_1 + 0x6c) & 1;
  }
  if (param_2 != 0) {
    if (jiffies - *(int *)(param_1 + 0x188) < 0) {
      handle_sysrq(param_2);
      *(undefined4 *)(param_1 + 0x188) = 0;
      return 1;
    }
  }
  *(undefined4 *)(param_1 + 0x188) = 0;
  return 0;
}



//==== usb_serial_generic_process_read_urb @ 00012434 size=236

void usb_serial_generic_process_read_urb(int param_1,uint param_2)

{
  undefined1 uVar1;
  int iVar2;
  int iVar3;
  int extraout_r2;
  int extraout_r2_00;
  int iVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  undefined4 uStack_1c;
  
  iVar4 = *(int *)(param_1 + 0x74);
  iVar6 = *(int *)(param_1 + 0x40);
  if (*(int *)(param_1 + 0x58) != 0) {
    uStack_1c = param_2;
    if (((*(byte *)(iVar4 + 0x6c) & 1) == 0) || (iVar3 = *(int *)(iVar4 + 0x188), iVar3 == 0)) {
      tty_insert_flip_string_fixed_flag(iVar4 + 4,iVar6,0);
    }
    else {
      iVar7 = param_1;
      for (uVar5 = 0; uVar5 < *(uint *)(param_1 + 0x58); uVar5 = uVar5 + 1) {
        iVar2 = usb_serial_handle_sysrq_char
                          (iVar4,*(undefined1 *)(iVar6 + uVar5),iVar3,*(uint *)(param_1 + 0x58),
                           iVar7);
        iVar3 = extraout_r2;
        if (iVar2 == 0) {
          uVar1 = *(undefined1 *)(iVar6 + uVar5);
          uStack_1c = (uint)CONCAT12(uVar1,(short)uStack_1c);
          iVar2 = *(int *)(iVar4 + 0x1c);
          if ((iVar2 == 0) || (*(int *)(iVar2 + 0x10) <= *(int *)(iVar2 + 0xc))) {
            tty_insert_flip_string_flags(iVar4 + 4,(int)&uStack_1c + 2,(int)&uStack_1c + 3,1);
            iVar3 = extraout_r2_00;
          }
          else {
            *(undefined1 *)(*(int *)(iVar2 + 8) + *(int *)(iVar2 + 0xc)) = 0;
            iVar3 = *(int *)(iVar2 + 0xc);
            *(int *)(iVar2 + 0xc) = iVar3 + 1;
            *(undefined1 *)(*(int *)(iVar2 + 4) + iVar3) = uVar1;
          }
        }
      }
    }
    tty_flip_buffer_push(iVar4 + 4);
  }
  return;
}



//==== usb_serial_generic_close @ 00012520 size=100

void usb_serial_generic_close(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 extraout_r1;
  undefined4 extraout_r2;
  
  if (*(int *)(param_1 + 0x100) != 0) {
    usb_kill_urb(*(undefined4 *)(param_1 + 0x124));
    usb_kill_urb(*(undefined4 *)(param_1 + 0x128));
    uVar1 = _raw_spin_lock_irqsave(param_1 + 0xb4);
    *(undefined4 *)(param_1 + 0x10c) = *(undefined4 *)(param_1 + 0x108);
    _raw_spin_unlock_irqrestore(param_1 + 0xb4,uVar1);
  }
  if (*(int *)(param_1 + 0xdc) == 0) {
    return;
  }
  usb_kill_urb(*(undefined4 *)(param_1 + 0xf0));
  usb_kill_urb(*(undefined4 *)(param_1 + 0xf4),extraout_r1,extraout_r2,param_4);
  return;
}



//==== usb_serial_generic_write @ 00012584 size=120

int usb_serial_generic_write(undefined4 param_1,int param_2,undefined4 param_3,int param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  if (*(int *)(param_2 + 0x100) == 0) {
    return -0x13;
  }
  if (param_4 == 0) {
    return 0;
  }
  uVar1 = _raw_spin_lock_irqsave(param_2 + 0xb4);
  iVar2 = __kfifo_in(param_2 + 0x108,param_3,param_4);
  _raw_spin_unlock_irqrestore(param_2 + 0xb4,uVar1);
  iVar3 = usb_serial_generic_write_start(param_2);
  if (iVar3 == 0) {
    iVar3 = iVar2;
  }
  return iVar3;
}



//==== usb_serial_generic_open @ 000125fc size=72

void usb_serial_generic_open(undefined4 param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 extraout_r2;
  
  uVar1 = _raw_spin_lock_irqsave(param_2 + 0xb4);
  *(undefined1 *)(param_2 + 0x184) = 0;
  *(undefined1 *)(param_2 + 0x185) = 0;
  _raw_spin_unlock_irqrestore(param_2 + 0xb4,uVar1);
  if (*(int *)(param_2 + 0xdc) == 0) {
    return;
  }
  usb_serial_generic_submit_read_urbs(param_2,0xd0,extraout_r2,param_4);
  return;
}



//==== usb_serial_handle_dcd_change @ 00012644 size=56

void usb_serial_handle_dcd_change(int param_1,int param_2,int param_3)

{
  if (param_3 != 0) {
    __wake_up(param_1 + 0x40,1,1,0);
    return;
  }
  if (param_2 == 0) {
    return;
  }
  if ((*(uint *)(param_2 + 0x88) & 0x800) == 0) {
    tty_hangup(param_2);
    return;
  }
  return;
}



//==== usb_serial_generic_register @ 0001267c size=8

undefined4 usb_serial_generic_register(void)

{
  return 0;
}



//==== usb_serial_generic_deregister @ 00012684 size=4

void usb_serial_generic_deregister(void)

{
  return;
}



//==== usb_serial_generic_prepare_write_buffer @ 00012688 size=72

undefined4
usb_serial_generic_prepare_write_buffer(int param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = _raw_spin_lock_irqsave(param_1 + 0xb4);
  uVar2 = __kfifo_out(param_1 + 0x108,param_2,param_3);
  _raw_spin_unlock_irqrestore(param_1 + 0xb4,uVar1);
  return uVar2;
}



//==== usb_serial_generic_write_room @ 000126d0 size=76

int usb_serial_generic_write_room
              (int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  
  iVar5 = *(int *)(param_1 + 0x178);
  if (*(int *)(iVar5 + 0x100) == 0) {
    return 0;
  }
  uVar1 = _raw_spin_lock_irqsave(iVar5 + 0xb4);
  iVar3 = *(int *)(iVar5 + 0x108);
  iVar4 = *(int *)(iVar5 + 0x10c);
  iVar2 = *(int *)(iVar5 + 0x110);
  _raw_spin_unlock_irqrestore(iVar5 + 0xb4,uVar1,iVar3,iVar4,param_4);
  return (iVar2 + 1) - (iVar3 - iVar4);
}



//==== usb_serial_device_match @ 0001271c size=44

bool usb_serial_device_match(int param_1,int param_2)

{
  if (param_1 == 400) {
    return false;
  }
  return *(int *)(*(int *)(param_1 + -400) + 4) == param_2 + -0x14;
}



//==== usb_serial_device_remove @ 00012748 size=156

undefined4
usb_serial_device_remove(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined1 uVar1;
  int iVar2;
  undefined4 uVar3;
  code *pcVar4;
  undefined4 *puVar5;
  
  if (param_1 + -400 == 0) {
    return 0xffffffed;
  }
  iVar2 = usb_autopm_get_interface(*(undefined4 *)(*(int *)(param_1 + -400) + 8));
  uVar1 = *(undefined1 *)(param_1 + -0xd8);
  tty_unregister_device(usb_serial_tty_driver,uVar1);
  device_remove_file(param_1,&dev_attr_port_number);
  puVar5 = *(undefined4 **)(*(int *)(param_1 + -400) + 4);
  pcVar4 = (code *)puVar5[0x20];
  uVar3 = 0;
  if (pcVar4 != (code *)0x0) {
    uVar3 = (*pcVar4)(param_1 + -400);
  }
  _dev_info(param_1,"%s converter now disconnected from ttyUSB%d\n",*puVar5,uVar1,param_4);
  if (iVar2 == 0) {
    usb_autopm_put_interface(*(undefined4 *)(*(int *)(param_1 + -400) + 8));
  }
  return uVar3;
}



//==== show_port_number @ 000127f0 size=28

void show_port_number(int param_1,undefined4 param_2,char *param_3)

{
  sprintf(param_3,"%d\n",
          (uint)*(byte *)(param_1 + -0xd8) - (uint)*(byte *)(*(int *)(param_1 + -400) + 0xd));
  return;
}



//==== usb_serial_device_probe @ 00012810 size=208

int usb_serial_device_probe(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined1 uVar1;
  int iVar2;
  undefined4 *puVar3;
  int iVar4;
  
  iVar4 = param_1 + -400;
  if (iVar4 == 0) {
    iVar2 = -0x13;
  }
  else {
    iVar2 = usb_autopm_get_interface(*(undefined4 *)(*(int *)(param_1 + -400) + 8));
    if (iVar2 == 0) {
      puVar3 = *(undefined4 **)(*(int *)(param_1 + -400) + 4);
      if (((code *)puVar3[0x1f] == (code *)0x0) ||
         (iVar2 = (*(code *)puVar3[0x1f])(iVar4), iVar2 == 0)) {
        iVar2 = device_create_file(param_1,&dev_attr_port_number);
        if (iVar2 == 0) {
          uVar1 = *(undefined1 *)(param_1 + -0xd8);
          tty_register_device(usb_serial_tty_driver,uVar1,param_1,&usb_serial_tty_driver,param_4);
          _dev_info(**(int **)(param_1 + -400) + 0x68,"%s converter now attached to ttyUSB%d\n",
                    *puVar3,uVar1);
        }
        else if ((code *)puVar3[0x20] != (code *)0x0) {
          iVar2 = (*(code *)puVar3[0x20])(iVar4);
        }
      }
      usb_autopm_put_interface(*(undefined4 *)(*(int *)(param_1 + -400) + 8));
    }
  }
  return iVar2;
}



//==== store_new_id @ 000128ec size=80

void store_new_id(int param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  
  iVar1 = usb_store_new_id(param_1 + 0x40,param_1,param_2,param_3);
  if (iVar1 < 0) {
    return;
  }
  iVar1 = *(int *)(param_1 + 0x3c);
  if (iVar1 == 0) {
    return;
  }
  usb_store_new_id(iVar1 + 0x28,iVar1 + 0x34,param_2,param_3);
  return;
}



//==== show_dynids @ 0001293c size=8

void show_dynids(int param_1)

{
  usb_show_dynids(param_1 + 0x40);
  return;
}



//==== usb_serial_bus_register @ 00012944 size=36

void usb_serial_bus_register(int param_1)

{
  *(undefined1 **)(param_1 + 0x18) = usb_serial_bus_type;
  *(undefined4 *)(param_1 + 0x54) = 0;
  *(int *)(param_1 + 0x58) = param_1 + 0x58;
  *(int *)(param_1 + 0x5c) = param_1 + 0x58;
  driver_register();
  return;
}



//==== usb_serial_bus_deregister @ 0001296c size=100

void usb_serial_bus_deregister(int param_1)

{
  int *piVar1;
  int iVar2;
  int *piVar3;
  int *piVar4;
  
  _raw_spin_lock(param_1 + 0x54);
  piVar1 = *(int **)(param_1 + 0x58);
  piVar4 = (int *)*piVar1;
  while (piVar1 != (int *)(param_1 + 0x58)) {
    iVar2 = *piVar1;
    piVar3 = (int *)piVar1[1];
    *(int **)(iVar2 + 4) = piVar3;
    *piVar3 = iVar2;
    *piVar1 = 0x100100;
    piVar1[1] = 0x200200;
    kfree();
    piVar1 = piVar4;
    piVar4 = (int *)*piVar4;
  }
  _raw_spin_unlock(param_1 + 0x54);
  driver_unregister(param_1 + 0x14);
  return;
}



//==== init_module @ 000129d8 size=388

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int init_module(void)

{
  uint uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int iVar5;
  undefined4 *puVar6;
  
  usb_serial_tty_driver = __tty_alloc_driver(0xfe,&__this_module,0);
  if (0xfffff000 < usb_serial_tty_driver) {
    usb_serial_tty_driver = 0;
  }
  if (usb_serial_tty_driver == 0) {
    return -0xc;
  }
  iVar5 = 0;
  do {
    *(undefined4 *)((int)&serial_table + iVar5) = 0;
    iVar5 = iVar5 + 4;
  } while (iVar5 != 0x3f8);
  iVar5 = bus_register(usb_serial_bus_type);
  uVar1 = usb_serial_tty_driver;
  if (iVar5 == 0) {
    puVar6 = (undefined4 *)(usb_serial_tty_driver + 0x2c);
    *(char **)(usb_serial_tty_driver + 0x14) = "ttyUSB";
    *(undefined4 *)(uVar1 + 0x20) = 0;
    *(undefined4 *)(uVar1 + 0x1c) = 0xbc;
    *(char **)(uVar1 + 0x10) = "usbserial";
    *(undefined2 *)(uVar1 + 0x28) = 3;
    *(undefined2 *)(uVar1 + 0x2a) = 1;
    *(undefined4 *)(uVar1 + 0x58) = 0xc;
    uVar4 = __dev_info;
    uVar3 = _usb_submit_urb;
    uVar2 = _kmem_cache_alloc;
    *puVar6 = tty_std_termios;
    *(undefined4 *)(uVar1 + 0x30) = uVar2;
    *(undefined4 *)(uVar1 + 0x34) = uVar3;
    *(undefined4 *)(uVar1 + 0x38) = uVar4;
    uVar4 = _device_create_file;
    uVar3 = SUB_000160c8;
    uVar2 = _module_put;
    *(undefined4 *)(uVar1 + 0x3c) = _tty_unregister_device;
    *(undefined4 *)(uVar1 + 0x40) = uVar2;
    *(undefined4 *)(uVar1 + 0x44) = uVar3;
    *(undefined4 *)(uVar1 + 0x48) = uVar4;
    uVar3 = _tty_insert_flip_string_flags;
    uVar2 = _usb_match_id;
    *(undefined4 *)(uVar1 + 0x4c) = _tty_register_device;
    *(undefined4 *)(uVar1 + 0x50) = uVar2;
    *(undefined4 *)(uVar1 + 0x54) = uVar3;
    *(undefined4 *)(uVar1 + 0x34) = 0xcbd;
    *(undefined4 *)(uVar1 + 0x50) = 0x2580;
    *(undefined4 *)(uVar1 + 0x54) = 0x2580;
    tty_set_operations(uVar1,serial_ops);
    iVar5 = tty_register_driver(usb_serial_tty_driver);
    if (iVar5 == 0) {
      iVar5 = usb_register_driver(&usb_serial_driver,&__this_module,"usbserial");
      if (iVar5 < 0) {
        printk(&DAT_000130fe,"usb_serial_init");
      }
      else {
        iVar5 = usb_serial_generic_register();
        if (-1 < iVar5) {
          return iVar5;
        }
        printk(&DAT_00013125,"usb_serial_init");
        usb_deregister(&usb_serial_driver);
      }
      tty_unregister_driver(usb_serial_tty_driver);
    }
    else {
      printk(&DAT_000130d0,"usb_serial_init");
    }
    bus_unregister(usb_serial_bus_type);
  }
  else {
    printk(&DAT_00013098,"usb_serial_init");
  }
  printk(&DAT_0001315a,"usb_serial_init",iVar5);
  put_tty_driver(usb_serial_tty_driver);
  return iVar5;
}



//==== cleanup_module @ 00012b94 size=48

void cleanup_module(void)

{
  usb_serial_generic_deregister();
  usb_deregister(&usb_serial_driver);
  tty_unregister_driver(usb_serial_tty_driver);
  put_tty_driver(usb_serial_tty_driver);
  bus_unregister(usb_serial_bus_type);
  return;
}



