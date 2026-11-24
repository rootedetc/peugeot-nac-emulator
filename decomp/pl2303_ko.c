// decompiled from: pl2303.ko arch=ARM/little/32/v8
//==== pl2303_carrier_raised @ 00010000 size=24

byte pl2303_carrier_raised(int param_1)

{
  int iVar1;
  
  iVar1 = dev_get_drvdata(param_1 + 400);
  return *(byte *)(iVar1 + 5) & 1;
}



//==== pl2303_tiocmget @ 00010018 size=140

uint pl2303_tiocmget(int param_1)

{
  byte bVar1;
  byte bVar2;
  int iVar3;
  undefined4 uVar4;
  uint uVar5;
  uint uVar6;
  uint uVar7;
  uint uVar8;
  uint uVar9;
  uint uVar10;
  
  iVar3 = dev_get_drvdata(*(int *)(param_1 + 0x178) + 400);
  uVar4 = _raw_spin_lock_irqsave();
  bVar1 = *(byte *)(iVar3 + 4);
  bVar2 = *(byte *)(iVar3 + 5);
  _raw_spin_unlock_irqrestore(iVar3,uVar4);
  if ((bVar1 & 1) == 0) {
    uVar6 = 0;
  }
  else {
    uVar6 = 2;
  }
  if ((bVar1 & 2) == 0) {
    uVar5 = 0;
  }
  else {
    uVar5 = 4;
  }
  if ((bVar2 & 0x80) == 0) {
    uVar7 = 0;
  }
  else {
    uVar7 = 0x20;
  }
  if ((bVar2 & 2) == 0) {
    uVar8 = 0;
  }
  else {
    uVar8 = 0x100;
  }
  if ((bVar2 & 8) == 0) {
    uVar9 = 0;
  }
  else {
    uVar9 = 0x80;
  }
  if ((bVar2 & 1) == 0) {
    uVar10 = 0;
  }
  else {
    uVar10 = 0x40;
  }
  return uVar5 | uVar6 | uVar7 | uVar8 | uVar9 | uVar10;
}



//==== pl2303_process_read_urb @ 000100a4 size=436

void pl2303_process_read_urb(int param_1,undefined4 param_2,undefined4 param_3)

{
  byte bVar1;
  undefined1 uVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  undefined1 uVar7;
  uint uVar8;
  int iVar9;
  undefined4 local_24;
  undefined4 uStack_20;
  
  iVar6 = *(int *)(param_1 + 0x74);
  iVar5 = param_1;
  local_24 = param_2;
  uStack_20 = param_3;
  iVar3 = dev_get_drvdata(iVar6 + 400);
  iVar9 = *(int *)(param_1 + 0x40);
  uVar4 = _raw_spin_lock_irqsave();
  bVar1 = *(byte *)(iVar3 + 5);
  *(byte *)(iVar3 + 5) = bVar1 & 0x8b;
  _raw_spin_unlock_irqrestore(iVar3,uVar4);
  __wake_up(iVar6 + 0x58,1,1,0,iVar5);
  if (*(int *)(param_1 + 0x58) != 0) {
    if ((bVar1 & 4) == 0) {
      if ((bVar1 & 0x20) == 0) {
        if ((bVar1 & 0x10) == 0) {
          uVar7 = 0;
        }
        else {
          uVar7 = 2;
        }
      }
      else {
        uVar7 = 3;
      }
    }
    else {
      uVar7 = 1;
    }
    if ((bVar1 & 0x40) != 0) {
      iVar5 = *(int *)(iVar6 + 0x1c);
      local_24 = CONCAT22((short)((uint)local_24 >> 0x10),0x400);
      if ((iVar5 == 0) || (*(int *)(iVar5 + 0x10) <= *(int *)(iVar5 + 0xc))) {
        tty_insert_flip_string_flags(iVar6 + 4,&local_24,(int)&local_24 + 1,1);
      }
      else {
        *(undefined1 *)(*(int *)(iVar5 + 8) + *(int *)(iVar5 + 0xc)) = 4;
        iVar3 = *(int *)(iVar5 + 0xc);
        *(int *)(iVar5 + 0xc) = iVar3 + 1;
        *(undefined1 *)(*(int *)(iVar5 + 4) + iVar3) = 0;
      }
    }
    if (((*(byte *)(iVar6 + 0x6c) & 1) == 0) || (*(int *)(iVar6 + 0x188) == 0)) {
      tty_insert_flip_string_fixed_flag(iVar6 + 4,iVar9,uVar7,*(undefined4 *)(param_1 + 0x58));
    }
    else {
      for (uVar8 = 0; uVar8 < *(uint *)(param_1 + 0x58); uVar8 = uVar8 + 1) {
        iVar5 = usb_serial_handle_sysrq_char(iVar6,*(undefined1 *)(iVar9 + uVar8));
        if (iVar5 == 0) {
          uVar2 = *(undefined1 *)(iVar9 + uVar8);
          local_24 = CONCAT13(uVar7,CONCAT12(uVar2,(undefined2)local_24));
          iVar5 = *(int *)(iVar6 + 0x1c);
          if ((iVar5 == 0) || (*(int *)(iVar5 + 0x10) <= *(int *)(iVar5 + 0xc))) {
            tty_insert_flip_string_flags(iVar6 + 4,(int)&local_24 + 2,(int)&local_24 + 3,1);
          }
          else {
            *(undefined1 *)(*(int *)(iVar5 + 8) + *(int *)(iVar5 + 0xc)) = uVar7;
            iVar3 = *(int *)(iVar5 + 0xc);
            *(int *)(iVar5 + 0xc) = iVar3 + 1;
            *(undefined1 *)(*(int *)(iVar5 + 4) + iVar3) = uVar2;
          }
        }
      }
    }
    tty_flip_buffer_push(iVar6 + 4);
  }
  return;
}



//==== pl2303_read_int_callback @ 00010258 size=332

void pl2303_read_int_callback(int param_1)

{
  byte bVar1;
  uint uVar2;
  undefined4 uVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  undefined4 *puVar7;
  int iVar8;
  int iVar9;
  uint uVar10;
  bool bVar11;
  
  iVar5 = *(int *)(param_1 + 0x38);
  puVar7 = *(undefined4 **)(param_1 + 0x74);
  iVar9 = *(int *)(param_1 + 0x40);
  uVar10 = *(uint *)(param_1 + 0x58);
  if (iVar5 == -0x68) {
    return;
  }
  if (iVar5 < -0x67) {
    if (iVar5 == -0x6c) {
      return;
    }
  }
  else {
    if (iVar5 == -2) {
      return;
    }
    if (iVar5 == 0) {
      iVar5 = dev_get_drvdata(puVar7 + 100);
      uVar6 = (uint)*(ushort *)(*(int *)*puVar7 + 0x1ca);
      if (*(short *)(*(int *)*puVar7 + 0x1c8) == 0x11f5) {
        uVar4 = uVar6 - 3;
        bVar11 = uVar6 != 1;
        uVar2 = uVar6;
        if (bVar11) {
          uVar2 = uVar4;
        }
        if (uVar2 != 0 && (bVar11 && uVar4 != 1)) {
          uVar6 = 0;
        }
        if (uVar2 == 0 || (!bVar11 || uVar4 == 1)) {
          uVar6 = 1;
        }
        if (uVar6 == 0) {
          uVar6 = 9;
          iVar8 = 8;
        }
        else {
          uVar6 = 1;
          iVar8 = 0;
        }
      }
      else {
        uVar6 = 9;
        iVar8 = 8;
      }
      if (uVar6 <= uVar10) {
        uVar3 = _raw_spin_lock_irqsave(iVar5);
        bVar1 = *(byte *)(iVar5 + 5);
        *(undefined1 *)(iVar5 + 5) = *(undefined1 *)(iVar9 + iVar8);
        _raw_spin_unlock_irqrestore(iVar5,uVar3);
        if ((*(byte *)(iVar5 + 5) & 4) != 0) {
          usb_serial_handle_break(puVar7);
        }
        __wake_up(puVar7 + 0x16,1,1,0);
        iVar9 = tty_port_tty_get(puVar7 + 1);
        if (iVar9 != 0) {
          if (((*(byte *)(iVar5 + 5) ^ bVar1) & 1) != 0) {
            usb_serial_handle_dcd_change(puVar7,iVar9,*(byte *)(iVar5 + 5) & 1);
          }
          tty_kref_put(iVar9);
        }
      }
    }
  }
  iVar5 = usb_submit_urb(param_1,0x20);
  if (iVar5 == 0) {
    return;
  }
  dev_err(puVar7 + 100,"%s - usb_submit_urb failed with result %d\n","pl2303_read_int_callback");
  return;
}



//==== pl2303_break_ctl @ 000103ac size=120

void pl2303_break_ctl(int param_1,int param_2)

{
  int *piVar1;
  int iVar2;
  undefined2 uVar3;
  undefined4 *puVar4;
  
  uVar3 = 0;
  if (param_2 != 0) {
    uVar3 = 0xffff;
  }
  puVar4 = *(undefined4 **)(param_1 + 0x178);
  piVar1 = *(int **)*puVar4;
  iVar2 = usb_control_msg(piVar1,*piVar1 << 8 | 0x80000000,0x23,0x21,uVar3,0,0,0,100);
  if (iVar2 == 0) {
    return;
  }
  dev_err(puVar4 + 100,"error sending break = %d\n");
  return;
}



//==== pl2303_tiocmiwait @ 00010428 size=244

undefined4 pl2303_tiocmiwait(int param_1,uint param_2,undefined4 param_3)

{
  byte bVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  int *piVar5;
  int iStack_30;
  uint local_2c;
  undefined4 uStack_28;
  
  piVar5 = *(int **)(param_1 + 0x178);
  iStack_30 = param_1;
  local_2c = param_2;
  uStack_28 = param_3;
  iVar2 = dev_get_drvdata(piVar5 + 100);
  uVar3 = _raw_spin_lock_irqsave();
  bVar1 = *(byte *)(iVar2 + 5);
  _raw_spin_unlock_irqrestore(iVar2,uVar3);
  uVar4 = (uint)bVar1;
  while( true ) {
    interruptible_sleep_on(piVar5 + 0x16);
    if ((**(uint **)(*(int *)(((uint)&iStack_30 & 0xffffe000) + 0x10) + 8) & 1) != 0) {
      return 0xfffffe00;
    }
    if ((*(byte *)(*piVar5 + 0xc) & 1) != 0) {
      return 0xfffffffb;
    }
    uVar3 = _raw_spin_lock_irqsave(iVar2);
    local_2c = (uint)*(byte *)(iVar2 + 5);
    _raw_spin_unlock_irqrestore(iVar2,uVar3);
    uVar4 = uVar4 ^ local_2c;
    if (((param_2 & 0x80) != 0) && ((uVar4 & 8) != 0)) {
      return 0;
    }
    if (((param_2 & 0x100) != 0) && ((uVar4 & 2) != 0)) break;
    if (((param_2 & 0x40) != 0) && ((uVar4 & 1) != 0)) {
      return 0;
    }
    if (((param_2 & 0x20) != 0) && ((uVar4 & 0x80) != 0)) {
      return 0;
    }
    uVar4 = local_2c;
  }
  return 0;
}



//==== pl2303_port_remove @ 00010520 size=24

undefined4 pl2303_port_remove(int param_1)

{
  dev_get_drvdata(param_1 + 400);
  kfree();
  return 0;
}



//==== pl2303_release @ 00010538 size=8

void pl2303_release(int param_1)

{
  kfree(*(undefined4 *)(param_1 + 0x50));
  return;
}



//==== pl2303_ioctl @ 00010540 size=160

undefined4 pl2303_ioctl(int param_1,int param_2,uint param_3)

{
  undefined4 uVar1;
  int iVar2;
  uint uVar3;
  int *piVar4;
  undefined1 auStack_50 [4];
  undefined4 local_4c;
  uint local_48;
  uint local_44;
  undefined4 local_30;
  
  piVar4 = *(int **)(param_1 + 0x178);
  if (param_2 == 0x541e) {
    __memzero(&local_4c,0x3c);
    local_4c = 0xb;
    local_48 = (uint)*(byte *)(*piVar4 + 0xd);
    local_44 = (uint)*(byte *)(piVar4 + 0x2e);
    local_30 = 0x70800;
    uVar3 = *(uint *)(((uint)auStack_50 & 0xffffe000) + 0xc);
    if (param_3 < 0xffffffc4 && param_3 + 0x3c <= uVar3) {
      uVar3 = 0;
    }
    if ((uVar3 == 0) && (iVar2 = __copy_to_user(param_3,&local_4c,0x3c), iVar2 == 0)) {
      return 0;
    }
    uVar1 = 0xfffffff2;
  }
  else {
    uVar1 = 0xfffffdfd;
  }
  return uVar1;
}



//==== pl2303_close @ 000105e8 size=24

void pl2303_close(int param_1)

{
  usb_serial_generic_close();
  usb_kill_urb(*(undefined4 *)(param_1 + 0xc0));
  return;
}



//==== pl2303_port_probe @ 00010600 size=64

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 pl2303_port_probe(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  
  puVar1 = (undefined4 *)kmem_cache_alloc(_DAT_000130a0,0x80d0,param_3,&kmalloc_caches,param_4);
  if (puVar1 == (undefined4 *)0x0) {
    return 0xfffffff4;
  }
  *puVar1 = 0;
  dev_set_drvdata(param_1 + 400);
  return 0;
}



//==== pl2303_set_control_lines.isra.8 @ 00010644 size=68

void pl2303_set_control_lines_isra_8(undefined4 *param_1,undefined4 param_2)

{
  usb_control_msg((int *)*param_1,*(int *)*param_1 << 8 | 0x80000000,0x22,0x21,param_2,0,0,0,100);
  return;
}



//==== pl2303_dtr_rts @ 00010688 size=80

void pl2303_dtr_rts(undefined4 *param_1,int param_2)

{
  undefined1 uVar1;
  int iVar2;
  undefined4 uVar3;
  byte bVar4;
  
  iVar2 = dev_get_drvdata(param_1 + 100);
  uVar3 = _raw_spin_lock_irqsave();
  if (param_2 == 0) {
    bVar4 = *(byte *)(iVar2 + 4) & 0xfc;
  }
  else {
    bVar4 = *(byte *)(iVar2 + 4) | 3;
  }
  *(byte *)(iVar2 + 4) = bVar4;
  uVar1 = *(undefined1 *)(iVar2 + 4);
  _raw_spin_unlock_irqrestore(iVar2,uVar3);
  pl2303_set_control_lines_isra_8(*param_1,uVar1);
  return;
}



//==== pl2303_tiocmset @ 000106d8 size=160

int pl2303_tiocmset(int param_1,uint param_2,uint param_3)

{
  undefined1 uVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 *puVar4;
  
  puVar4 = *(undefined4 **)(param_1 + 0x178);
  iVar2 = dev_get_drvdata(puVar4 + 100);
  uVar3 = _raw_spin_lock_irqsave();
  if ((param_2 & 4) != 0) {
    *(byte *)(iVar2 + 4) = *(byte *)(iVar2 + 4) | 2;
  }
  if ((param_2 & 2) != 0) {
    *(byte *)(iVar2 + 4) = *(byte *)(iVar2 + 4) | 1;
  }
  if ((param_3 & 4) != 0) {
    *(byte *)(iVar2 + 4) = *(byte *)(iVar2 + 4) & 0xfd;
  }
  if ((param_3 & 2) != 0) {
    *(byte *)(iVar2 + 4) = *(byte *)(iVar2 + 4) & 0xfe;
  }
  uVar1 = *(undefined1 *)(iVar2 + 4);
  _raw_spin_unlock_irqrestore(iVar2,uVar3);
  iVar2 = pl2303_set_control_lines_isra_8(*puVar4,uVar1);
  if (iVar2 == 0) {
    return 0;
  }
  if (iVar2 == -0x13) {
    return -0x13;
  }
  if (iVar2 == -0xc) {
    return -0xc;
  }
  if (iVar2 != -0x5f) {
    iVar2 = -5;
  }
  return iVar2;
}



//==== pl2303_vendor_write.isra.9 @ 00010778 size=64

void pl2303_vendor_write_isra_9(undefined4 param_1,undefined4 param_2,int *param_3)

{
  usb_control_msg(param_3,*param_3 << 8 | 0x80000000,1,0x40,param_1,param_2,0,0,100);
  return;
}



//==== pl2303_set_termios @ 000107b8 size=1100

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void pl2303_set_termios(int param_1,undefined4 *param_2,undefined4 *param_3)

{
  byte bVar1;
  int iVar2;
  undefined1 *__s1;
  int iVar3;
  int iVar4;
  uint uVar5;
  int *piVar6;
  undefined4 uVar7;
  int extraout_r1;
  int extraout_r1_00;
  byte bVar8;
  undefined4 uVar9;
  uint uVar10;
  undefined1 uVar11;
  undefined4 uVar12;
  int iVar13;
  uint uVar14;
  undefined4 *puVar15;
  int iVar16;
  int local_90 [27];
  
  puVar15 = (undefined4 *)*param_2;
  piVar6 = (int *)puVar15[0x14];
  iVar2 = dev_get_drvdata(param_2 + 100);
  memcpy(local_90 + 1,&DAT_00010f9c,100);
  if ((param_3 != (undefined4 *)0x0) &&
     (iVar13 = tty_termios_hw_change(param_1 + 0x80,param_3), iVar13 == 0)) {
    return;
  }
  uVar14 = *(uint *)(param_1 + 0x88);
  __s1 = (undefined1 *)kmem_cache_alloc(_DAT_000130a0,0x80d0);
  if (__s1 == (undefined1 *)0x0) {
    dev_err(param_2 + 100,"%s - out of memory.\n","pl2303_set_termios");
    if (param_3 == (undefined4 *)0x0) {
      return;
    }
    uVar7 = param_3[1];
    uVar9 = param_3[2];
    uVar12 = param_3[3];
    *(undefined4 *)(param_1 + 0x80) = *param_3;
    *(undefined4 *)(param_1 + 0x84) = uVar7;
    *(undefined4 *)(param_1 + 0x88) = uVar9;
    *(undefined4 *)(param_1 + 0x8c) = uVar12;
    uVar7 = param_3[5];
    uVar9 = param_3[6];
    uVar12 = param_3[7];
    *(undefined4 *)(param_1 + 0x90) = param_3[4];
    *(undefined4 *)(param_1 + 0x94) = uVar7;
    *(undefined4 *)(param_1 + 0x98) = uVar9;
    *(undefined4 *)(param_1 + 0x9c) = uVar12;
    uVar7 = param_3[9];
    uVar9 = param_3[10];
    *(undefined4 *)(param_1 + 0xa0) = param_3[8];
    *(undefined4 *)(param_1 + 0xa4) = uVar7;
    *(undefined4 *)(param_1 + 0xa8) = uVar9;
    return;
  }
  usb_control_msg((int *)*puVar15,*(int *)*puVar15 << 8 | 0x80000080,0x21,0xa1,0,0,__s1,7,100);
  uVar10 = uVar14 & 0x30;
  if (uVar10 == 0x10) {
    uVar11 = 6;
LAB_000108dc:
    __s1[6] = uVar11;
  }
  else {
    if (uVar10 != 0x20) {
      if (uVar10 == 0) {
        uVar11 = 5;
      }
      else {
        uVar11 = 8;
      }
      goto LAB_000108dc;
    }
    __s1[6] = 7;
  }
  iVar3 = tty_termios_baud_rate(param_1 + 0x80);
  iVar13 = iVar3;
  if (iVar3 != 0) {
    iVar16 = 0;
    do {
      iVar13 = local_90[iVar16 + 1];
      iVar4 = __aeabi_idiv(iVar13,iVar3);
      if (iVar4 != 0) {
        if (iVar16 != 0) {
          __aeabi_idivmod(iVar13,iVar3);
          iVar16 = local_90[iVar16];
          __aeabi_idivmod(iVar3,iVar16);
          if (extraout_r1_00 < extraout_r1) {
            iVar13 = iVar16;
          }
        }
        goto LAB_0001095c;
      }
      iVar16 = iVar16 + 1;
    } while (iVar16 != 0x19);
    iVar13 = iVar3;
LAB_0001095c:
    if (iVar13 < 0x12c001) {
      if (iVar13 < 0x1c201) {
        *__s1 = (char)iVar13;
        __s1[1] = (char)((uint)iVar13 >> 8);
        __s1[2] = (char)((uint)iVar13 >> 0x10);
        __s1[3] = (char)((uint)iVar13 >> 0x18);
        goto LAB_00010990;
      }
    }
    else if (*piVar6 == 2) {
      if (5999999 < iVar13) {
        iVar13 = 6000000;
      }
    }
    else {
      iVar13 = 0x12c000;
    }
    uVar5 = __aeabi_idiv(384000000,iVar13);
    __s1[3] = 0x80;
    __s1[2] = 0;
    __s1[1] = 0xff < uVar5;
    for (; 0xff < uVar5; uVar5 = uVar5 >> 2) {
      __s1[1] = __s1[1] << 1;
    }
    *__s1 = (char)uVar5;
  }
LAB_00010990:
  uVar11 = (undefined1)(uVar14 & 0x40);
  if ((uVar14 & 0x40) != 0) {
    if (uVar10 == 0) {
      uVar11 = 1;
    }
    else {
      uVar11 = 2;
    }
  }
  __s1[4] = uVar11;
  uVar11 = 0;
  if ((uVar14 & 0x100) != 0) {
    if ((uVar14 & 0x200) == 0) {
      if ((uVar14 & 0x40000000) == 0) {
        uVar11 = 2;
      }
      else {
        uVar11 = 4;
      }
    }
    else if ((uVar14 & 0x40000000) == 0) {
      uVar11 = 1;
    }
    else {
      uVar11 = 3;
    }
  }
  __s1[5] = uVar11;
  if (((param_3 == (undefined4 *)0x0) || (iVar3 = memcmp(__s1,(void *)(iVar2 + 6),7), iVar3 != 0))
     && (iVar3 = usb_control_msg((int *)*puVar15,*(int *)*puVar15 << 8 | 0x80000000,0x20,0x21,0,0,
                                 __s1,7,100), iVar3 == 7)) {
    memcpy((void *)(iVar2 + 6),__s1,7);
  }
  uVar7 = _raw_spin_lock_irqsave(iVar2);
  bVar1 = *(byte *)(iVar2 + 4);
  if ((uVar14 & 0x100f) == 0) {
    bVar8 = bVar1 & 0xfc;
  }
  else {
    if ((param_3 == (undefined4 *)0x0) || ((param_3[2] & 0x100f) != 0)) goto LAB_00010a98;
    bVar8 = bVar1 | 3;
  }
  *(byte *)(iVar2 + 4) = bVar8;
LAB_00010a98:
  bVar8 = *(byte *)(iVar2 + 4);
  if (bVar1 == bVar8) {
    _raw_spin_unlock_irqrestore(iVar2,uVar7);
  }
  else {
    _raw_spin_unlock_irqrestore(iVar2,uVar7);
    pl2303_set_control_lines_isra_8(*param_2,bVar8);
  }
  __s1[6] = 0;
  __s1[5] = 0;
  __s1[4] = 0;
  __s1[3] = 0;
  __s1[2] = 0;
  __s1[1] = 0;
  *__s1 = 0;
  usb_control_msg((int *)*puVar15,*(int *)*puVar15 << 8 | 0x80000080,0x21,0xa1,0,0,__s1,7,100);
  if ((int)uVar14 < 0) {
    if (*piVar6 == 2) {
      uVar7 = 0x61;
    }
    else {
      uVar7 = 0x41;
    }
  }
  else {
    uVar7 = 0;
  }
  pl2303_vendor_write_isra_9(0,uVar7,*puVar15);
  if (iVar13 != 0) {
    tty_encode_baud_rate(param_1,iVar13,iVar13);
  }
  kfree(__s1);
  return;
}



//==== pl2303_open @ 00010c20 size=212

int pl2303_open(int param_1,undefined4 *param_2)

{
  int iVar1;
  undefined4 *puVar2;
  
  puVar2 = (undefined4 *)*param_2;
  if (*(int *)puVar2[0x14] == 2) {
    pl2303_vendor_write_isra_9(8,0,*puVar2);
    pl2303_vendor_write_isra_9(9,0,*puVar2);
  }
  else {
    usb_clear_halt(*puVar2,*(undefined4 *)(param_2[0x41] + 0x30));
    usb_clear_halt(*puVar2,*(undefined4 *)(param_2[0x38] + 0x30));
  }
  if (param_1 != 0) {
    pl2303_set_termios(param_1,param_2,0);
  }
  iVar1 = usb_submit_urb(param_2[0x30],0xd0);
  if (iVar1 == 0) {
    iVar1 = usb_serial_generic_open(param_1,param_2);
    if (iVar1 == 0) {
      param_2[0x2b] = 0x100;
    }
    else {
      usb_kill_urb(param_2[0x30]);
    }
  }
  else {
    dev_err(param_2 + 100,"%s - failed submitting interrupt urb, error %d\n","pl2303_open",iVar1);
  }
  return iVar1;
}



//==== pl2303_vendor_read.isra.10.constprop.11 @ 00010cfc size=68

void pl2303_vendor_read_isra_10_constprop_11(undefined4 param_1,int *param_2,undefined4 param_3)

{
  usb_control_msg(param_2,*param_2 << 8 | 0x80000080,1,0xc0,param_1,0,param_3,1,100);
  return;
}



//==== pl2303_startup @ 00010d40 size=340

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 pl2303_startup(int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  char cVar1;
  int *piVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  
  piVar2 = (int *)kmem_cache_alloc(_DAT_000130a0,0x80d0,param_3,param_4,param_4);
  if (piVar2 != (int *)0x0) {
    iVar3 = kmem_cache_alloc(_DAT_000130a0,0xd0);
    if (iVar3 != 0) {
      cVar1 = *(char *)(*param_1 + 0x1c4);
      if (cVar1 == '\x02') {
        iVar5 = 0;
      }
      else if (*(char *)(*param_1 + 0x1c7) == '@') {
        iVar5 = 2;
      }
      else if ((byte)(cVar1 - 1U) < 0xfe) {
        iVar5 = 0;
      }
      else {
        iVar5 = 1;
      }
      *piVar2 = iVar5;
      param_1[0x14] = (int)piVar2;
      pl2303_vendor_read_isra_10_constprop_11(0x8484,*param_1,iVar3);
      pl2303_vendor_write_isra_9(0x404,0,*param_1);
      pl2303_vendor_read_isra_10_constprop_11(0x8484,*param_1,iVar3);
      pl2303_vendor_read_isra_10_constprop_11(0x8383,*param_1,iVar3);
      pl2303_vendor_read_isra_10_constprop_11(0x8484,*param_1,iVar3);
      pl2303_vendor_write_isra_9(0x404,1,*param_1);
      pl2303_vendor_read_isra_10_constprop_11(0x8484,*param_1,iVar3);
      pl2303_vendor_read_isra_10_constprop_11(0x8383,*param_1,iVar3);
      pl2303_vendor_write_isra_9(0,1,*param_1);
      pl2303_vendor_write_isra_9(1,0,*param_1);
      if (iVar5 == 2) {
        uVar4 = 0x44;
      }
      else {
        uVar4 = 0x24;
      }
      pl2303_vendor_write_isra_9(2,uVar4,*param_1);
      kfree(iVar3);
      return 0;
    }
    kfree(piVar2);
  }
  return 0xfffffff4;
}



//==== init_module @ 00010e98 size=20

void init_module(void)

{
  usb_serial_register_drivers(&serial_drivers,"pl2303",id_table);
  return;
}



//==== cleanup_module @ 00010eb4 size=8

void cleanup_module(void)

{
  usb_serial_deregister_drivers(&serial_drivers);
  return;
}



