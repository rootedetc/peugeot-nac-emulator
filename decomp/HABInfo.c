// decompiled from: HABInfo arch=ARM/little/32/v8
//==== _init @ 00008838 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_00008c10();
  return iVar1;
}



//==== entry @ 00008bd4 size=48

void processEntry entry(undefined4 param_1,undefined4 param_2,undefined1 param_3)

{
  __libc_start_main(&LAB_00008930,param_2,&param_3,FUN_0000909c,&DAT_00009100,param_1);
                    /* WARNING: Subroutine does not return */
  abort();
}



//==== FUN_00008c10 @ 00008c10 size=40

/* WARNING: Removing unreachable block (ram,0x00008c24) */

void FUN_00008c10(void)

{
  __gmon_start__();
  return;
}



//==== FUN_00008c34 @ 00008c34 size=52

/* WARNING: Removing unreachable block (ram,0x00008c60) */
/* WARNING: Removing unreachable block (ram,0x00008c50) */

void FUN_00008c34(void)

{
  return;
}



//==== _FINI_0 @ 00008cac size=40

void _FINI_0(void)

{
  if (__bss_start__ == '\0') {
    FUN_00008c34();
    __bss_start__ = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 00008cd4 size=116

/* WARNING: Removing unreachable block (ram,0x00008c94) */
/* WARNING: Removing unreachable block (ram,0x00008ca0) */
/* WARNING: Removing unreachable block (ram,0x00008cfc) */
/* WARNING: Removing unreachable block (ram,0x00008ca4) */

void _INIT_0(void)

{
  return;
}



//==== FUN_00008d08 @ 00008d08 size=916

void FUN_00008d08(char *param_1)

{
  FILE *__stream;
  __ssize_t _Var1;
  int iVar2;
  int *piVar3;
  int iVar4;
  char *local_838;
  size_t local_834;
  undefined1 auStack_830 [2072];
  
  local_838 = (char *)0x0;
  local_834 = 0;
  if (param_1 == (char *)0x0) {
    if (((DAT_00011554 != (char *)0x0) && ('\x01' < *DAT_00011554)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_0001154c,auStack_830,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_830,"[HABI]");
      dlt_user_log_write_string(auStack_830,"PrintFileContent");
      dlt_user_log_write_string(auStack_830,&DAT_0000914c);
      dlt_user_log_write_string(auStack_830," Invalid input parameter!");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    __stream = fopen(param_1,"r");
    if (__stream != (FILE *)0x0) {
      if (((DAT_00011554 != (char *)0x0) && ('\x03' < *DAT_00011554)) &&
         (iVar4 = dlt_user_log_write_start(&DAT_0001154c,auStack_830,4), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_830,"[HABI]");
        dlt_user_log_write_string(auStack_830,"PrintFileContent");
        dlt_user_log_write_string(auStack_830,&DAT_0000914c);
        dlt_user_log_write_string(auStack_830," Content of file: ");
        dlt_user_log_write_string(auStack_830,param_1);
        dlt_user_log_write_finish(auStack_830);
      }
      iVar4 = 1;
      while (_Var1 = getline(&local_838,&local_834,__stream), _Var1 != -1) {
        if ((DAT_00011554 != (char *)0x0) && ('\x03' < *DAT_00011554)) {
          iVar2 = dlt_user_log_write_start(&DAT_0001154c,auStack_830,4);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_830,"[HABI]");
            dlt_user_log_write_string(auStack_830,"PrintFileContent");
            dlt_user_log_write_string(auStack_830,&DAT_0000914c);
            dlt_user_log_write_string(auStack_830," Line  ");
            dlt_user_log_write_uint(auStack_830,iVar4);
            dlt_user_log_write_string(auStack_830," is: ");
            dlt_user_log_write_string(auStack_830,local_838);
            dlt_user_log_write_finish(auStack_830);
          }
        }
        iVar4 = iVar4 + 1;
      }
      if ((((iVar4 == 1) && (DAT_00011554 != (char *)0x0)) && ('\x03' < *DAT_00011554)) &&
         (iVar4 = dlt_user_log_write_start(&DAT_0001154c,auStack_830,4), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_830,"[HABI]");
        dlt_user_log_write_string(auStack_830,"PrintFileContent");
        dlt_user_log_write_string(auStack_830,&DAT_0000914c);
        dlt_user_log_write_string(auStack_830," File ");
        dlt_user_log_write_string(auStack_830,param_1);
        dlt_user_log_write_string(auStack_830," is empty!");
        dlt_user_log_write_finish(auStack_830);
      }
      goto LAB_00008e2c;
    }
    if ((DAT_00011554 != (char *)0x0) && ('\x01' < *DAT_00011554)) {
      iVar4 = dlt_user_log_write_start(&DAT_0001154c,auStack_830,2);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_830,"[HABI]");
        dlt_user_log_write_string(auStack_830,"PrintFileContent");
        dlt_user_log_write_string(auStack_830,&DAT_0000914c);
        dlt_user_log_write_string(auStack_830," Cannot open file: ");
        dlt_user_log_write_string(auStack_830,param_1);
        dlt_user_log_write_string(auStack_830," error:  ");
        piVar3 = __errno_location();
        dlt_user_log_write_int(auStack_830,*piVar3);
        dlt_user_log_write_finish(auStack_830);
      }
      goto LAB_00008e2c;
    }
  }
  __stream = (FILE *)0x0;
LAB_00008e2c:
  if (local_838 != (char *)0x0) {
    free(local_838);
    local_838 = (char *)0x0;
  }
  if (__stream != (FILE *)0x0) {
    fclose(__stream);
  }
  return;
}



//==== FUN_0000909c @ 0000909c size=92

/* WARNING: Removing unreachable block (ram,0x000090c8) */

void FUN_0000909c(EVP_PKEY_CTX *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 *puVar2;
  
  _init(param_1);
  puVar2 = (undefined4 *)0x113e0;
  iVar1 = 0;
  do {
    iVar1 = iVar1 + 1;
    puVar2 = puVar2 + 1;
    (*(code *)*puVar2)(param_1,param_2,param_3,(code *)*puVar2,param_4);
  } while (iVar1 != 1);
  return;
}



//==== _fini @ 00009104 size=8

void _fini(void)

{
  return;
}



