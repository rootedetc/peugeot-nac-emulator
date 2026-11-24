// decompiled from: libDisplayConfigurationLib.so arch=ARM/little/32/v8
//==== _init @ 00010618 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = entry();
  return iVar1;
}



//==== entry @ 00010698 size=40

/* WARNING: Removing unreachable block (ram,0x000106ac) */

void processEntry entry(void)

{
  __gmon_start__();
  return;
}



//==== FUN_000106bc @ 000106bc size=68

/* WARNING: Removing unreachable block (ram,0x000106e8) */
/* WARNING: Removing unreachable block (ram,0x000106f4) */
/* WARNING: Removing unreachable block (ram,0x000106f8) */

void FUN_000106bc(void)

{
  return;
}



//==== _FINI_0 @ 0001076c size=84

void _FINI_0(void)

{
  if (__bss_start__ == '\0') {
    __cxa_finalize(DAT_00018c64);
    FUN_000106bc();
    __bss_start__ = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 000107d4 size=136

/* WARNING: Removing unreachable block (ram,0x00010740) */
/* WARNING: Removing unreachable block (ram,0x0001074c) */
/* WARNING: Removing unreachable block (ram,0x00010750) */

void _INIT_0(void)

{
  if (DAT_00018b20 != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



//==== InstallCodingData @ 0001081c size=356

undefined4 InstallCodingData(void)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_828 [2076];
  
  dlt_register_context(&DAT_00018c6c,&DAT_000109ac,"[OVIP][SSW] display configuration lib");
  if (((DAT_00018c74 != (char *)0x0) && ('\x03' < *DAT_00018c74)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00018c6c,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"DIAG PLUGIN: Start Display Configuration Service");
    dlt_user_log_write_finish(auStack_828);
  }
  iVar1 = system("systemctl start ovip-core-ssw-display-config.service");
  if (iVar1 == -1) {
    if (((DAT_00018c74 != (char *)0x0) && ('\x01' < *DAT_00018c74)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00018c6c,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_828,"DIAG PLUGIN: Failed to start Display Configuration Service");
      dlt_user_log_write_finish(auStack_828);
      return 0;
    }
  }
  else if (((DAT_00018c74 != (char *)0x0) && ('\x03' < *DAT_00018c74)) &&
          (iVar2 = dlt_user_log_write_start(&DAT_00018c6c,auStack_828,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_828,"DIAG PLUGIN: system call returned: ");
    dlt_user_log_write_int(auStack_828,iVar1);
    dlt_user_log_write_finish(auStack_828);
    return 0;
  }
  return 0;
}



//==== _fini @ 000109a4 size=8

void _fini(void)

{
  return;
}



