// decompiled from: pers_admin_svc arch=ARM/little/32/v8
//==== _init @ 0000ac98 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_0000b574();
  return iVar1;
}



//==== FUN_0000b4e0 @ 0000b4e0 size=88

undefined4 FUN_0000b4e0(void)

{
  int iVar1;
  undefined4 uVar2;
  
  setlogmask(0xff);
  openlog("PAS",1,8);
  iVar1 = FUN_00028b84();
  if (iVar1 == 1) {
    syslog(6,"PAS >> PAS process is already running! Only one instance allowed!");
    uVar2 = 1;
  }
  else {
    uVar2 = FUN_0002930c();
  }
  closelog();
  return uVar2;
}



//==== entry @ 0000b538 size=48

void processEntry entry(undefined4 param_1,undefined4 param_2,undefined1 param_3)

{
  __libc_start_main(FUN_0000b4e0,param_2,&param_3,FUN_0002e254,&DAT_0002e2b8,param_1);
                    /* WARNING: Subroutine does not return */
  abort();
}



//==== FUN_0000b574 @ 0000b574 size=40

/* WARNING: Removing unreachable block (ram,0x0000b588) */

void FUN_0000b574(void)

{
  __gmon_start__();
  return;
}



//==== FUN_0000b598 @ 0000b598 size=52

/* WARNING: Removing unreachable block (ram,0x0000b5c4) */
/* WARNING: Removing unreachable block (ram,0x0000b5b4) */

void FUN_0000b598(void)

{
  return;
}



//==== _FINI_0 @ 0000b610 size=40

void _FINI_0(void)

{
  if (DAT_0003e678 == '\0') {
    FUN_0000b598();
    DAT_0003e678 = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 0000b638 size=116

/* WARNING: Removing unreachable block (ram,0x0000b5f8) */
/* WARNING: Removing unreachable block (ram,0x0000b604) */
/* WARNING: Removing unreachable block (ram,0x0000b660) */
/* WARNING: Removing unreachable block (ram,0x0000b608) */

void _INIT_0(void)

{
  return;
}



//==== FUN_0000b66c @ 0000b66c size=924

int FUN_0000b66c(char *param_1,char *param_2,int param_3,int param_4)

{
  int iVar1;
  int iVar2;
  char acStack_c38 [512];
  char acStack_a38 [512];
  undefined1 auStack_838 [2076];
  
  memset(acStack_c38,0,0x200);
  memset(acStack_a38,0,0x200);
  if (param_3 == -1 && param_4 == -1) {
    snprintf(acStack_c38,0x200,"%s%s%s",param_1,param_2,gUser);
  }
  if (param_3 != -1 && param_4 == -1) {
    snprintf(acStack_c38,0x200,"%s%s%s%d",param_1,param_2,gUser,param_3);
  }
  if (param_3 != -1 && param_4 != -1) {
    snprintf(acStack_c38,0x200,"%s%s%s%d%s%d",param_1,param_2,gUser,param_3,gSeat,param_4);
  }
  iVar1 = FUN_000144bc(acStack_c38,1);
  if (iVar1 == 0) {
    snprintf(acStack_a38,0x200,"%s%s","/tmp/PAS/bkup",acStack_c38);
    iVar1 = FUN_00015c34(acStack_c38,acStack_a38,0,1);
    if (iVar1 < 0) {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_838,&DAT_0002e564);
        dlt_user_log_write_string(auStack_838,"persadmin_priv_data_backup_create_user");
        dlt_user_log_write_string(auStack_838,"- persadmin_copy_folder");
        dlt_user_log_write_string(auStack_838,acStack_c38);
        dlt_user_log_write_string(auStack_838,"ERR");
        dlt_user_log_write_int(auStack_838,iVar1);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    else if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
            (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,&DAT_0002e564);
      dlt_user_log_write_string(auStack_838,"persadmin_priv_data_backup_create_user");
      dlt_user_log_write_string(auStack_838,"- backed up");
      dlt_user_log_write_string(auStack_838,acStack_c38);
      dlt_user_log_write_string(auStack_838,&DAT_0002e594);
      dlt_user_log_write_string(auStack_838,acStack_a38);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  else if (DAT_00040268 == (char *)0x0) {
    iVar1 = 0;
  }
  else {
    if (('\x03' < *DAT_00040268) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,&DAT_0002e564);
      dlt_user_log_write_string(auStack_838,"persadmin_priv_data_backup_create_user");
      dlt_user_log_write_string(auStack_838,"-");
      dlt_user_log_write_string(auStack_838,acStack_c38);
      dlt_user_log_write_string(auStack_838,"does not exist");
      dlt_user_log_write_finish(auStack_838);
    }
    iVar1 = 0;
  }
  return iVar1;
}



//==== FUN_0000ba08 @ 0000ba08 size=764

int FUN_0000ba08(undefined4 param_1,int param_2,uint param_3,undefined4 param_4,undefined4 param_5)

{
  bool bVar1;
  int iVar2;
  size_t sVar3;
  int iVar4;
  char *param4;
  char acStack_1238 [512];
  char local_1038 [2048];
  undefined1 auStack_838 [2072];
  
  memset(local_1038,0,0x800);
  if (param_2 == 0 || 2 < param_3) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,&DAT_0002e564);
      dlt_user_log_write_string(auStack_838,"persadmin_priv_data_backup_create_databases");
      dlt_user_log_write_string(auStack_838,"- invalid input parameters");
      dlt_user_log_write_finish(auStack_838);
    }
    iVar2 = -0x130001;
  }
  else {
    iVar2 = FUN_000118f4("",param_2,param_3,local_1038,0x800);
    if (iVar2 < 0) {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_838,&DAT_0002e564);
        dlt_user_log_write_string(auStack_838,"persadmin_priv_data_backup_create_databases");
        dlt_user_log_write_string(auStack_838,"- persadmin_get_all_db_paths_with_names");
        dlt_user_log_write_string(auStack_838,param_2);
        dlt_user_log_write_string(auStack_838,"ERR");
        dlt_user_log_write_int(auStack_838,iVar2);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    else {
      param4 = local_1038;
      bVar1 = true;
      while ((*param4 != '\0' && (bVar1))) {
        memset(acStack_1238,0,0x200);
        snprintf(acStack_1238,0x200,"%s%s","/tmp/PAS/bkup",param4);
        iVar2 = FUN_00012040(param_1,acStack_1238,param4,param_4,param_5);
        if (iVar2 < 0) {
          if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
            iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2);
            if (0 < iVar4) {
              dlt_user_log_write_string(auStack_838,&DAT_0002e564);
              dlt_user_log_write_string(auStack_838,"persadmin_priv_data_backup_create_databases");
              dlt_user_log_write_string(auStack_838,"- persadmin_get_all_db_paths_with_names");
              dlt_user_log_write_string(auStack_838,acStack_1238);
              dlt_user_log_write_string(auStack_838,"ERR");
              dlt_user_log_write_int(auStack_838,iVar2);
              dlt_user_log_write_finish(auStack_838);
            }
          }
          bVar1 = false;
        }
        else {
          sVar3 = strlen(param4);
          param4 = param4 + sVar3 + 1;
        }
      }
    }
  }
  return iVar2;
}



//==== FUN_0000bd08 @ 0000bd08 size=6588

undefined1 * FUN_0000bd08(uint param_1,int param_2,char *param_3,uint param_4,uint param_5)

{
  undefined4 uVar1;
  int iVar2;
  size_t sVar3;
  undefined1 *__size;
  char *pcVar4;
  char *pcVar5;
  char *pcVar6;
  undefined1 *unaff_r10;
  undefined1 *puVar7;
  bool bVar8;
  bool bVar9;
  bool bVar10;
  char *pcVar11;
  char *local_104c;
  int local_1048;
  char acStack_1040 [256];
  char acStack_f40 [256];
  char acStack_e40 [512];
  char acStack_c40 [512];
  char acStack_a40 [512];
  undefined1 auStack_840 [2076];
  
  if (param_2 == 0 || 2 < param_1) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,&DAT_0002e564);
      dlt_user_log_write_string(auStack_840,"persadmin_data_backup_create");
      dlt_user_log_write_string(auStack_840,"- invalid input parameters");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else {
    puVar7 = (undefined1 *)FUN_0001486c("/tmp/PAS/bkup");
    if (((int)puVar7 < 0) || (puVar7 = (undefined1 *)FUN_00016328("/tmp/PAS/bkup"), (int)puVar7 < 0)
       ) goto LAB_0000bdac;
    if (param_1 == 1) {
      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,&DAT_0002e564);
        dlt_user_log_write_string(auStack_840,"persadmin_data_backup_create");
        dlt_user_log_write_string(auStack_840,"- User");
        dlt_user_log_write_finish(auStack_840);
      }
      bVar10 = 0xfffffffe < param_4;
      if (param_4 != 0xffffffff) {
        bVar10 = 2 < param_4 - 1;
      }
      if (!bVar10 || (param_4 == 0xffffffff || param_4 - 1 == 3)) {
        bVar10 = 0xfffffffe < param_5;
        bVar8 = param_5 == 0xffffffff;
        if (!bVar8) {
          bVar10 = 2 < param_5 - 1;
        }
        bVar9 = param_5 - 1 != 3;
        if (!bVar10 || (bVar8 || !bVar9)) {
          unaff_r10 = (undefined1 *)0x0;
        }
        if (bVar10 && (!bVar8 && bVar9)) {
          unaff_r10 = (undefined1 *)0x1;
        }
        if (!bVar10 || (bVar8 || !bVar9)) {
          puVar7 = (undefined1 *)FUN_0000e9b4("");
          if ((int)puVar7 < 1) {
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
              dlt_user_log_write_string(auStack_840,&DAT_0002e564);
              dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_create_user_all");
              param_3 = "- persadmin_list_application_folders_get_size";
              goto LAB_0000c1c0;
            }
            goto LAB_0000be90;
          }
          pcVar4 = malloc((size_t)puVar7);
          if (pcVar4 == (char *)0x0) {
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
              dlt_user_log_write_string(auStack_840,&DAT_0002e564);
              dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_create_user_all");
              dlt_user_log_write_string(auStack_840,"- can not allocate");
              dlt_user_log_write_int(auStack_840,&DAT_ffec0001);
              dlt_user_log_write_string(auStack_840,"bytes");
              dlt_user_log_write_finish(auStack_840);
            }
            puVar7 = &DAT_ffec0001;
            goto LAB_0000bdac;
          }
          puVar7 = (undefined1 *)FUN_0000e834("",pcVar4,puVar7);
          if ((int)puVar7 < 0) {
            if (((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) ||
               (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), iVar2 < 1))
            goto LAB_0000cd14;
            dlt_user_log_write_string(auStack_840,&DAT_0002e564);
            dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_create_user_all");
            pcVar6 = "- persadmin_list_application_folders";
LAB_0000ccec:
            dlt_user_log_write_string(auStack_840,pcVar6);
            dlt_user_log_write_string(auStack_840,"ERR");
            dlt_user_log_write_int(auStack_840,puVar7);
            dlt_user_log_write_finish(auStack_840);
          }
          else {
            memset(acStack_1040,(int)unaff_r10,0xff);
            pcVar11 = "";
            snprintf(acStack_1040,0xff,gLocalWtPath,"","");
            bVar10 = true;
            pcVar6 = pcVar4;
            while (*pcVar6 != '\0') {
              while( true ) {
                if (!bVar10) goto LAB_0000c49c;
                unaff_r10 = (undefined1 *)FUN_0000b66c(acStack_1040,pcVar6,param_4,param_5);
                if ((int)unaff_r10 < 0) {
                  if (((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) ||
                     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), iVar2 < 1))
                  goto LAB_0000c920;
                  dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                  dlt_user_log_write_string
                            (auStack_840,"persadmin_data_backup_create_user_all_local_for_storage");
                  dlt_user_log_write_string(auStack_840," - persadmin_priv_data_backup_create_user")
                  ;
                  dlt_user_log_write_string(auStack_840,acStack_1040);
                  pcVar5 = pcVar6;
                  goto LAB_0000c8f8;
                }
                memset(acStack_c40,0,0x200);
                snprintf(acStack_c40,0x200,"%s%s%s",acStack_1040,pcVar6,gResTableCfg);
                memset(acStack_a40,0,0x200);
                pcVar11 = acStack_c40;
                snprintf(acStack_a40,0x200,"%s%s","/tmp/PAS/bkup",acStack_c40);
                unaff_r10 = (undefined1 *)FUN_000151e0(acStack_c40,acStack_a40);
                if ((int)unaff_r10 < 0) {
                  if (((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) ||
                     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), iVar2 < 1))
                  goto LAB_0000c920;
                  dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                  dlt_user_log_write_string
                            (auStack_840,"persadmin_data_backup_create_user_all_local_for_storage");
                  pcVar5 = " - persadmin_copy_file";
                  goto LAB_0000cb74;
                }
                memset(acStack_c40,0,0x200);
                memset(acStack_a40,0,0x200);
                snprintf(acStack_c40,0x200,"%s%s",acStack_1040,pcVar6);
                pcVar11 = acStack_c40;
                snprintf(acStack_a40,0x200,"%s%s","/tmp/PAS/bkup",acStack_c40);
                unaff_r10 = (undefined1 *)FUN_0000d6f0(acStack_c40,acStack_a40);
                if ((int)unaff_r10 < 0) break;
                sVar3 = strlen(pcVar6);
                pcVar6 = pcVar6 + sVar3 + 1;
                if (*pcVar6 == '\0') goto LAB_0000c49c;
              }
              if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                 (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
                dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                dlt_user_log_write_string
                          (auStack_840,"persadmin_data_backup_create_user_all_local_for_storage");
                pcVar5 = " - persadmin_export_links";
LAB_0000cb74:
                dlt_user_log_write_string(auStack_840,pcVar5);
                dlt_user_log_write_string(auStack_840,acStack_c40);
                pcVar5 = acStack_a40;
LAB_0000c8f8:
                dlt_user_log_write_string(auStack_840,pcVar5);
                dlt_user_log_write_string(auStack_840,"ERR");
                dlt_user_log_write_int(auStack_840,unaff_r10);
                dlt_user_log_write_finish(auStack_840);
              }
LAB_0000c920:
              bVar10 = false;
            }
LAB_0000c49c:
            if ((int)unaff_r10 < 0) {
              puVar7 = unaff_r10;
              if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                 (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
                dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                dlt_user_log_write_string
                          (auStack_840,"persadmin_priv_data_backup_create_user_all_write_through");
                dlt_user_log_write_string
                          (auStack_840,"- persadmin_data_backup_create_user_all_local_for_storage");
                pcVar6 = acStack_1040;
                goto LAB_0000ccec;
              }
            }
            else {
              memset(acStack_f40,0,0xff);
              snprintf(acStack_f40,0xff,gSharedPublicWtPath,"",pcVar11);
              uVar1 = gSharedWtPathRoot;
              iVar2 = FUN_000144bc(acStack_f40,1);
              if (iVar2 == 0) {
                puVar7 = (undefined1 *)FUN_0000b66c(acStack_1040,DAT_0003e62c,param_4,param_5);
                if ((int)puVar7 < 0) {
                  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
                    dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                    dlt_user_log_write_string
                              (auStack_840,
                               "persadmin_data_backup_create_user_all_shared_for_storage");
                    pcVar6 = "- persadmin_priv_data_backup_create_user";
LAB_0000cf44:
                    dlt_user_log_write_string(auStack_840,pcVar6);
                    dlt_user_log_write_string(auStack_840,"ERR");
                    dlt_user_log_write_int(auStack_840,puVar7);
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
                else {
                  memset(acStack_c40,0,0x200);
                  pcVar6 = acStack_a40;
                  snprintf(acStack_c40,0x200,"%s%s%s",acStack_1040,DAT_0003e62c,gResTableCfg);
                  memset(pcVar6,0,0x200);
                  snprintf(pcVar6,0x200,"%s%s","/tmp/PAS/bkup",acStack_c40);
                  puVar7 = (undefined1 *)FUN_000151e0(acStack_c40,pcVar6);
                  if (-1 < (int)puVar7) goto LAB_0000c504;
                  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
                    dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                    dlt_user_log_write_string
                              (auStack_840,
                               "persadmin_data_backup_create_user_all_shared_for_storage");
                    dlt_user_log_write_string(auStack_840,"- persadmin_copy_file");
                    dlt_user_log_write_string(auStack_840,acStack_c40);
                    goto LAB_0000cf44;
                  }
                }
                FUN_000144bc(uVar1,1);
LAB_0000cf78:
                if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                   (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
                  dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                  dlt_user_log_write_string
                            (auStack_840,"persadmin_priv_data_backup_create_user_all_write_through")
                  ;
                  dlt_user_log_write_string
                            (auStack_840,
                             "- persadmin_data_backup_create_user_all_shared_for_storage");
                  dlt_user_log_write_string(auStack_840,acStack_1040);
                  dlt_user_log_write_string(auStack_840,"ERR");
                  dlt_user_log_write_int(auStack_840,puVar7);
                  dlt_user_log_write_finish(auStack_840);
                }
LAB_0000d008:
                if ((int)puVar7 < 0) goto LAB_0000cd14;
              }
              else {
                puVar7 = (undefined1 *)0x0;
LAB_0000c504:
                iVar2 = FUN_000144bc(uVar1,1);
                if (iVar2 != 0) goto LAB_0000d008;
                __size = (undefined1 *)FUN_00015ef8(uVar1,6,0);
                puVar7 = __size;
                if ((int)__size < 0) {
                  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
                    dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                    dlt_user_log_write_string
                              (auStack_840,
                               "persadmin_data_backup_create_user_all_shared_for_storage");
                    dlt_user_log_write_string(auStack_840,"- persadmin_list_folder_get_size");
                    dlt_user_log_write_string(auStack_840,"ERR");
                    dlt_user_log_write_int(auStack_840,__size);
                    dlt_user_log_write_finish(auStack_840);
                  }
                  local_104c = (char *)0x0;
                  pcVar6 = (char *)0x0;
                  bVar10 = false;
                }
                else {
                  local_104c = malloc((size_t)__size);
                  pcVar6 = local_104c;
                  if (local_104c == (char *)0x0) {
                    bVar10 = false;
                  }
                  else {
                    puVar7 = (undefined1 *)FUN_00016100(uVar1,local_104c,__size,6,0);
                    if (__size == puVar7) {
                      bVar10 = true;
                    }
                    else {
                      if (DAT_00040268 != (char *)0x0) {
                        if (*DAT_00040268 < '\x02') {
                          bVar10 = false;
                          pcVar6 = (char *)0x0;
                          goto LAB_0000c614;
                        }
                        iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
                        if (0 < iVar2) {
                          dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                          dlt_user_log_write_string
                                    (auStack_840,
                                     "persadmin_data_backup_create_user_all_shared_for_storage");
                          dlt_user_log_write_string(auStack_840,"- persadmin_list_folder");
                          dlt_user_log_write_string(auStack_840,"ERR");
                          dlt_user_log_write_int(auStack_840,puVar7);
                          dlt_user_log_write_int(auStack_840,__size);
                          dlt_user_log_write_finish(auStack_840);
                        }
                      }
                      bVar10 = false;
                      pcVar6 = (char *)0x0;
                    }
                  }
                }
LAB_0000c614:
                local_1048 = 0;
                while( true ) {
                  if ((int)__size <= local_1048) {
                    bVar10 = false;
                  }
                  if (!bVar10) break;
                  memset(acStack_e40,0,0x100);
                  snprintf(acStack_e40,0x100,"%s%s",DAT_0003e630,pcVar6);
                  puVar7 = (undefined1 *)FUN_0000b66c(acStack_1040,acStack_e40,param_4,param_5);
                  if ((int)puVar7 < 0) {
                    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
                      dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                      dlt_user_log_write_string
                                (auStack_840,
                                 "persadmin_data_backup_create_user_all_shared_for_storage");
                      dlt_user_log_write_string
                                (auStack_840,"- persadmin_priv_data_backup_create_user");
                      pcVar11 = pcVar6;
LAB_0000d428:
                      dlt_user_log_write_string(auStack_840,pcVar11);
                      dlt_user_log_write_string(auStack_840,"ERR");
                      dlt_user_log_write_int(auStack_840,puVar7);
                      dlt_user_log_write_finish(auStack_840);
                    }
LAB_0000d450:
                    bVar10 = false;
                  }
                  else {
                    memset(acStack_c40,0,0x200);
                    snprintf(acStack_c40,0x200,"%s%s%s",acStack_1040,acStack_e40,gResTableCfg);
                    memset(acStack_a40,0,0x200);
                    snprintf(acStack_a40,0x200,"%s%s","/tmp/PAS/bkup",acStack_c40);
                    puVar7 = (undefined1 *)FUN_000151e0(acStack_c40,acStack_a40);
                    if ((int)puVar7 < 0) {
                      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2))
                      {
                        dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                        dlt_user_log_write_string
                                  (auStack_840,
                                   "persadmin_data_backup_create_user_all_shared_for_storage");
                        dlt_user_log_write_string(auStack_840,"- persadmin_copy_file");
                        dlt_user_log_write_string(auStack_840,acStack_c40);
                        pcVar11 = acStack_a40;
                        goto LAB_0000d428;
                      }
                      goto LAB_0000d450;
                    }
                    sVar3 = strlen(pcVar6);
                    bVar10 = true;
                    local_1048 = local_1048 + sVar3 + 1;
                    pcVar6 = pcVar6 + local_1048;
                  }
                }
                if (local_104c != (char *)0x0) {
                  free(local_104c);
                }
                if ((int)puVar7 < 0) goto LAB_0000cf78;
              }
              bVar10 = true;
              puVar7 = (undefined1 *)0x0;
              pcVar6 = pcVar4;
              while (*pcVar6 != '\0') {
                if (!bVar10) goto LAB_0000cd14;
                puVar7 = (undefined1 *)FUN_0000ba08(1,pcVar6,0,param_4,param_5);
                if ((int)puVar7 < 0) {
                  if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
                    iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
                    if (0 < iVar2) {
                      dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                      dlt_user_log_write_string
                                (auStack_840,"persadmin_priv_data_backup_create_user_all_databases")
                      ;
                      dlt_user_log_write_string
                                (auStack_840,"- persadmin_priv_data_backup_create_databases - local"
                                );
                      dlt_user_log_write_string(auStack_840,pcVar6);
                      dlt_user_log_write_string(auStack_840,"ERR");
                      dlt_user_log_write_int(auStack_840,puVar7);
                      dlt_user_log_write_finish(auStack_840);
                    }
                  }
                  bVar10 = false;
                }
                else {
                  sVar3 = strlen(pcVar6);
                  pcVar6 = pcVar6 + sVar3 + 1;
                }
              }
              if (((bVar10) &&
                  (puVar7 = (undefined1 *)FUN_0000ba08(1,"",1,param_4,param_5), (int)puVar7 < 0)) &&
                 ((DAT_00040268 != (char *)0x0 &&
                  (('\x01' < *DAT_00040268 &&
                   (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)))))) {
                dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                dlt_user_log_write_string
                          (auStack_840,"persadmin_priv_data_backup_create_user_all_databases");
                pcVar6 = "- persadmin_priv_data_backup_create_databases - shared";
                goto LAB_0000ccec;
              }
            }
          }
LAB_0000cd14:
          free(pcVar4);
          goto LAB_0000be90;
        }
      }
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,&DAT_0002e564);
        dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_create_user_all");
        dlt_user_log_write_string(auStack_840,"- invalid input parameters");
        dlt_user_log_write_int(auStack_840,param_4);
        dlt_user_log_write_int(auStack_840,param_5);
        dlt_user_log_write_finish(auStack_840);
      }
      goto LAB_0000bda8;
    }
    if (param_1 != 2) {
      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,&DAT_0002e564);
        dlt_user_log_write_string(auStack_840,"persadmin_data_backup_create");
        dlt_user_log_write_string(auStack_840,"- All");
        dlt_user_log_write_finish(auStack_840);
      }
      param_3 = acStack_a40;
      memset(param_3,0,0x200);
      snprintf(param_3,0x200,"%s%s","/tmp/PAS/bkup","/Data/mnt-wt");
      puVar7 = (undefined1 *)FUN_00015c34("/Data/mnt-wt",param_3,0,1);
      if ((int)puVar7 < 0) {
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,&DAT_0002e564);
          dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_create_all");
          dlt_user_log_write_string(auStack_840,"- persadmin_copy_folder");
          dlt_user_log_write_string(auStack_840,"/Data/mnt-wt");
          dlt_user_log_write_string(auStack_840,&DAT_0002e594);
LAB_0000c1c0:
          dlt_user_log_write_string(auStack_840,param_3);
          dlt_user_log_write_string(auStack_840,"ERR");
          dlt_user_log_write_int(auStack_840,puVar7);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      else if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
              (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,&DAT_0002e564);
        dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_create_all");
        dlt_user_log_write_string(auStack_840,"- backed up");
        dlt_user_log_write_string(auStack_840,"/Data/mnt-wt");
        dlt_user_log_write_string(auStack_840,&DAT_0002e594);
        dlt_user_log_write_string(auStack_840,param_3);
        dlt_user_log_write_finish(auStack_840);
      }
      goto LAB_0000be90;
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,&DAT_0002e564);
      dlt_user_log_write_string(auStack_840,"persadmin_data_backup_create");
      dlt_user_log_write_string(auStack_840,"- Application");
      dlt_user_log_write_finish(auStack_840);
    }
    if ((param_3 != (char *)0x0) && (*param_3 != '\0')) {
      bVar10 = 0xfffffffe < param_4;
      if (param_4 != 0xffffffff) {
        bVar10 = 2 < param_4 - 1;
      }
      if (!bVar10 || (param_4 == 0xffffffff || param_4 - 1 == 3)) {
        bVar10 = 0xfffffffe < param_5;
        bVar8 = param_5 == 0xffffffff;
        if (!bVar8) {
          bVar10 = 2 < param_5 - 1;
        }
        bVar9 = param_5 - 1 != 3;
        if (!bVar10 || (bVar8 || !bVar9)) {
          unaff_r10 = (undefined1 *)0x0;
        }
        if (bVar10 && (!bVar8 && bVar9)) {
          unaff_r10 = (undefined1 *)0x1;
        }
        if (!bVar10 || (bVar8 || !bVar9)) {
          pcVar4 = acStack_a40;
          memset(acStack_e40,(int)unaff_r10,0x200);
          snprintf(acStack_e40,0x200,gLocalWtPath,"","");
          memset(acStack_c40,(int)unaff_r10,0x200);
          memset(pcVar4,(int)unaff_r10,0x200);
          snprintf(acStack_c40,0x200,"%s%s%s",acStack_e40,param_3,gNode);
          iVar2 = FUN_000144bc(acStack_c40,1);
          if (iVar2 == 0) {
            snprintf(pcVar4,0x200,"%s%s","/tmp/PAS/bkup",acStack_c40);
            puVar7 = (undefined1 *)FUN_00015c34(acStack_c40,pcVar4,0,1);
            if (-1 < (int)puVar7) {
              if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                 (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar2)) {
                dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_create_node");
                dlt_user_log_write_string(auStack_840,"- backed up");
                dlt_user_log_write_string(auStack_840,acStack_c40);
                dlt_user_log_write_string(auStack_840,&DAT_0002e594);
                dlt_user_log_write_string(auStack_840,pcVar4);
                dlt_user_log_write_finish(auStack_840);
              }
              goto LAB_0000c0a4;
            }
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
              dlt_user_log_write_string(auStack_840,&DAT_0002e564);
              dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_create_node");
              dlt_user_log_write_string(auStack_840,"- persadmin_copy_folder");
              dlt_user_log_write_string(auStack_840,acStack_c40);
              dlt_user_log_write_string(auStack_840,"ERR");
              dlt_user_log_write_int(auStack_840,puVar7);
              dlt_user_log_write_finish(auStack_840);
            }
            if (((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) ||
               (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), iVar2 < 1))
            goto LAB_0000be90;
            dlt_user_log_write_string(auStack_840,&DAT_0002e564);
            dlt_user_log_write_string
                      (auStack_840,"persadmin_priv_data_backup_create_application_write_through");
            pcVar4 = "- persadmin_priv_data_backup_create_node";
LAB_0000d338:
            dlt_user_log_write_string(auStack_840,pcVar4);
            dlt_user_log_write_string(auStack_840,acStack_e40);
            goto LAB_0000c1c0;
          }
          if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_840,&DAT_0002e564);
            dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_create_node");
            dlt_user_log_write_string(auStack_840,"-");
            dlt_user_log_write_string(auStack_840,acStack_c40);
            dlt_user_log_write_string(auStack_840,"does not exist");
            dlt_user_log_write_finish(auStack_840);
          }
LAB_0000c0a4:
          puVar7 = (undefined1 *)FUN_0000b66c(acStack_e40,param_3,param_4,param_5);
          if ((int)puVar7 < 0) {
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
              dlt_user_log_write_string(auStack_840,&DAT_0002e564);
              dlt_user_log_write_string
                        (auStack_840,"persadmin_priv_data_backup_create_application_write_through");
              pcVar4 = "- persadmin_priv_data_backup_create_user";
              goto LAB_0000d338;
            }
LAB_0000be90:
            if ((int)puVar7 < 0) goto LAB_0000bdac;
          }
          else {
            memset(pcVar4,0,0x200);
            snprintf(pcVar4,0x200,gLocalWtPath,param_3,gResTableCfg);
            memset(acStack_e40,0,0x200);
            snprintf(acStack_e40,0x200,"%s%s","/tmp/PAS/bkup",pcVar4);
            puVar7 = (undefined1 *)FUN_000151e0(pcVar4,acStack_e40);
            if ((int)puVar7 < 0) {
              if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                 (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
                dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                dlt_user_log_write_string
                          (auStack_840,"persadmin_priv_data_backup_create_application_write_through"
                          );
                dlt_user_log_write_string(auStack_840,"- persadmin_copy_file");
                goto LAB_0000d338;
              }
              goto LAB_0000be90;
            }
            puVar7 = (undefined1 *)FUN_0000ba08(2,param_3,0,param_4,param_5);
            if ((int)puVar7 < 0) {
              if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                 (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
                dlt_user_log_write_string(auStack_840,&DAT_0002e564);
                dlt_user_log_write_string
                          (auStack_840,"persadmin_priv_data_backup_create_application");
                param_3 = "- persadmin_priv_data_backup_create_databases";
                goto LAB_0000c1c0;
              }
              goto LAB_0000be90;
            }
          }
          puVar7 = (undefined1 *)FUN_000141e0(param_2,acStack_a40,0x200);
          if ((-1 < (int)puVar7) &&
             (puVar7 = (undefined1 *)FUN_0001486c(acStack_a40), -1 < (int)puVar7)) {
            puVar7 = (undefined1 *)FUN_0000ea48(param_2,"/tmp/PAS/bkup/Data");
            if ((int)puVar7 < 0) {
              if (((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) ||
                 (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), iVar2 < 1))
              goto LAB_0000bdac;
              dlt_user_log_write_string(auStack_840,&DAT_0002e564);
              dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_archive");
              dlt_user_log_write_string(auStack_840,"-");
              dlt_user_log_write_string(auStack_840,"persadmin_compress(<");
              dlt_user_log_write_string(auStack_840,param_2);
              dlt_user_log_write_string(auStack_840,&DAT_0002e8cc);
              dlt_user_log_write_string(auStack_840,"/tmp/PAS/bkup/Data");
              pcVar4 = ">) returned :";
            }
            else {
              puVar7 = (undefined1 *)FUN_0001465c(param_2);
              if (((((int)puVar7 < 0) || (DAT_00040268 == (char *)0x0)) || (*DAT_00040268 < '\x04'))
                 || (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), iVar2 < 1))
              goto LAB_0000bdac;
              dlt_user_log_write_string(auStack_840,&DAT_0002e564);
              dlt_user_log_write_string(auStack_840,"persadmin_data_backup_create");
              dlt_user_log_write_string(auStack_840,"-");
              dlt_user_log_write_string(auStack_840,"created backup file <");
              dlt_user_log_write_string(auStack_840,param_2);
              pcVar4 = "> with size[bytes] =";
            }
            dlt_user_log_write_string(auStack_840,pcVar4);
            dlt_user_log_write_int(auStack_840,puVar7);
            dlt_user_log_write_finish(auStack_840);
          }
          goto LAB_0000bdac;
        }
      }
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,&DAT_0002e564);
      dlt_user_log_write_string(auStack_840,"persadmin_priv_data_backup_create_application");
      dlt_user_log_write_string(auStack_840,"- invalid input parameters");
      dlt_user_log_write_int(auStack_840,param_4);
      dlt_user_log_write_int(auStack_840,param_5);
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_0000bda8:
  puVar7 = (undefined1 *)0xffecffff;
LAB_0000bdac:
  FUN_00014bb0("/tmp/PAS/bkup");
  return puVar7;
}



//==== FUN_0000d6f0 @ 0000d6f0 size=2180

undefined1 * FUN_0000d6f0(char *param_1,char *param_2)

{
  bool bVar1;
  bool bVar2;
  uint param3;
  int iVar3;
  undefined1 *puVar4;
  size_t __size;
  void *__ptr;
  size_t sVar5;
  size_t sVar6;
  int *piVar7;
  char *pcVar8;
  undefined1 *puVar9;
  FILE *__stream;
  bool bVar10;
  undefined4 local_944;
  char acStack_940 [256];
  uint local_840 [519];
  
  if (param_2 == (char *)0x0 || param_1 == (char *)0x0) {
    DAT_0003e67c._0_1_ = ':';
    DAT_0003e67c._1_1_ = ' ';
    DAT_0003e67c._2_1_ = 'n';
    DAT_0003e67c._3_1_ = 'u';
    DAT_0003e680._0_1_ = 'l';
    DAT_0003e680._1_1_ = 'l';
    DAT_0003e680._2_1_ = ' ';
    DAT_0003e680._3_1_ = 'p';
    DAT_0003e684._0_1_ = 'a';
    DAT_0003e684._1_1_ = 'r';
    DAT_0003e684._2_1_ = 'a';
    DAT_0003e684._3_1_ = 'm';
    DAT_0003e688._0_1_ = 0;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar3 = dlt_user_log_write_start(&DAT_00040260,local_840,2), 0 < iVar3)) {
      dlt_user_log_write_string(local_840,"COMM >> ");
      dlt_user_log_write_string(local_840,"persadmin_export_links");
      dlt_user_log_write_string(local_840,&DAT_0003e67c);
      dlt_user_log_write_finish(local_840);
    }
    goto LAB_0000d798;
  }
  iVar3 = FUN_000144bc(param_1,1);
  if (iVar3 == 0) {
    iVar3 = FUN_000144bc(param_2,1);
    if (iVar3 != 0) goto LAB_0000d7d0;
    __size = FUN_00015ef8(param_1,3,0);
    bVar1 = false;
    if (0 < (int)__size) {
      __ptr = malloc(__size);
      if (__ptr != (void *)0x0) {
        sVar5 = FUN_00016100(param_1,__ptr,__size,3,0);
        if (__size != sVar5) {
          snprintf((char *)&DAT_0003e67c,0x200,
                   ": persadmin_list_folder(%s) returned %d (expected %d)",param_1,sVar5,__size);
          if (DAT_00040268 != (char *)0x0) {
            if (*DAT_00040268 < '\x02') goto LAB_0000d95c;
            iVar3 = dlt_user_log_write_start(&DAT_00040260,local_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(local_840,"COMM >> ");
              dlt_user_log_write_string(local_840,"persadmin_export_links");
              dlt_user_log_write_string(local_840,&DAT_0003e67c);
              dlt_user_log_write_finish(local_840);
            }
          }
          bVar1 = false;
          goto LAB_0000d95c;
        }
        sVar5 = strlen(param_2);
        if ((int)sVar5 < 0xf2) {
          strncpy(acStack_940,param_2,0xff);
          if (acStack_940[sVar5 - 1] != '/') {
            sVar5 = strlen(acStack_940);
            memcpy(acStack_940 + sVar5,"/",2);
          }
          sVar5 = strlen(acStack_940);
          memcpy(acStack_940 + sVar5,"linksInfo.lnk",0xe);
          __stream = fopen(acStack_940,"w");
          if (__stream != (FILE *)0x0) {
            sVar5 = 0;
            puVar9 = (undefined1 *)0x0;
            bVar1 = true;
            do {
              pcVar8 = (char *)((int)__ptr + sVar5);
              sVar6 = strlen(pcVar8);
              iVar3 = strcmp(pcVar8,"shared_public");
              if (iVar3 == 0) {
                iVar3 = fputs("public\n",__stream);
                if (iVar3 < 0) {
                  piVar7 = __errno_location();
                  pcVar8 = strerror(*piVar7);
                  snprintf((char *)&DAT_0003e67c,0x200,": fputs(public) errno=%s",pcVar8);
                  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                     (iVar3 = dlt_user_log_write_start(&DAT_00040260,local_840,2), 0 < iVar3)) {
                    dlt_user_log_write_string(local_840,"COMM >> ");
                    dlt_user_log_write_string(local_840,"persadmin_export_links");
                    dlt_user_log_write_string(local_840,&DAT_0003e67c);
                    dlt_user_log_write_finish(local_840);
                  }
                  bVar1 = false;
                  break;
                }
                puVar9 = puVar9 + 1;
                sVar5 = sVar5 + sVar6 + 1;
                bVar2 = !bVar1;
                iVar3 = 0;
                if (!bVar2) {
                  iVar3 = __size - sVar5;
                }
                bVar10 = !bVar2 && SBORROW4(__size,sVar5);
                if ((bVar2 || __size == sVar5) || iVar3 < 0 != bVar10) {
                  pcVar8 = (char *)0x0;
                }
                if ((!bVar2 && __size != sVar5) && iVar3 < 0 == bVar10) {
                  pcVar8 = (char *)0x1;
                }
              }
              else {
                local_840[0] = 0xffffffff;
                if ((0xd < sVar6) && (iVar3 = strncmp(pcVar8,"shared_group_",0xd), iVar3 == 0)) {
                  local_944 = local_840;
                  iVar3 = sscanf(pcVar8 + 0xd,"%X");
                  param3 = local_840[0];
                  if ((iVar3 == 1) && (-1 < (int)local_840[0])) {
                    snprintf((char *)&DAT_0003e67c,0x200,": iGroupID(%s)=0x%02X",pcVar8,local_840[0]
                            );
                    if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                       (iVar3 = dlt_user_log_write_start(&DAT_00040260,local_944,6), 0 < iVar3)) {
                      dlt_user_log_write_string(local_944,"COMM >> ");
                      dlt_user_log_write_string(local_944,"persadmin_export_links");
                      dlt_user_log_write_string(local_944,&DAT_0003e67c);
                      dlt_user_log_write_finish(local_944);
                    }
                    snprintf(acStack_940,0x100,"%02X\n",param3);
                    iVar3 = fputs(acStack_940,__stream);
                    if (iVar3 < 0) {
                      piVar7 = __errno_location();
                      pcVar8 = strerror(*piVar7);
                      snprintf((char *)&DAT_0003e67c,0x200,": fputs(%02X) errno=%s",param3,pcVar8);
                      if (DAT_00040268 == (char *)0x0) {
                        sVar5 = sVar5 + sVar6 + 1;
                        pcVar8 = (char *)0x0;
                        bVar1 = false;
                      }
                      else if (*DAT_00040268 < '\x02') {
                        bVar1 = false;
                        sVar5 = sVar5 + sVar6 + 1;
                        pcVar8 = (char *)0x0;
                      }
                      else {
                        iVar3 = dlt_user_log_write_start(&DAT_00040260,local_944,2);
                        if (0 < iVar3) {
                          dlt_user_log_write_string(local_944,"COMM >> ");
                          dlt_user_log_write_string(local_944,"persadmin_export_links");
                          dlt_user_log_write_string(local_944,&DAT_0003e67c);
                          dlt_user_log_write_finish(local_944);
                        }
                        pcVar8 = (char *)0x0;
                        sVar5 = sVar5 + sVar6 + 1;
                        bVar1 = false;
                      }
                    }
                    else {
                      puVar9 = puVar9 + 1;
                      sVar5 = sVar6 + 1 + sVar5;
                      iVar3 = 0;
                      if (bVar1) {
                        iVar3 = sVar5 - __size;
                      }
                      pcVar8 = (char *)(uint)(iVar3 < 0 != (bVar1 && SBORROW4(sVar5,__size)));
                    }
                    goto LAB_0000da68;
                  }
                }
                snprintf((char *)&DAT_0003e67c,0x200,
                         ": unable to extract group ID from (%s). Ignore it",pcVar8);
                if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
                   (iVar3 = dlt_user_log_write_start(&DAT_00040260,local_840,3), 0 < iVar3)) {
                  dlt_user_log_write_string(local_840,"COMM >> ");
                  dlt_user_log_write_string(local_840,"persadmin_export_links");
                  dlt_user_log_write_string(local_840,&DAT_0003e67c);
                  dlt_user_log_write_finish(local_840);
                }
                sVar5 = sVar5 + sVar6 + 1;
                bVar2 = !bVar1;
                iVar3 = 0;
                if (!bVar2) {
                  iVar3 = __size - sVar5;
                }
                bVar10 = !bVar2 && SBORROW4(__size,sVar5);
                if ((bVar2 || __size == sVar5) || iVar3 < 0 != bVar10) {
                  pcVar8 = (char *)0x0;
                }
                if ((!bVar2 && __size != sVar5) && iVar3 < 0 == bVar10) {
                  pcVar8 = (char *)0x1;
                }
              }
LAB_0000da68:
            } while (pcVar8 != (char *)0x0);
            goto LAB_0000d96c;
          }
          piVar7 = __errno_location();
          pcVar8 = strerror(*piVar7);
          snprintf((char *)&DAT_0003e67c,0x200,": fopen(<%s>, w) errno = %s",acStack_940,pcVar8);
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_0000dbb0;
          iVar3 = dlt_user_log_write_start(&DAT_00040260,local_840,2);
          if (0 < iVar3) {
            dlt_user_log_write_string(local_840,"COMM >> ");
            dlt_user_log_write_string(local_840,"persadmin_export_links");
            dlt_user_log_write_string(local_840,&DAT_0003e67c);
            dlt_user_log_write_finish(local_840);
          }
        }
        else {
          snprintf((char *)&DAT_0003e67c,0x200,": path too long (%s/%s)",param_2,"linksInfo.lnk");
          if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
            iVar3 = dlt_user_log_write_start(&DAT_00040260,local_840,2);
            if (0 < iVar3) {
              dlt_user_log_write_string(local_840,"COMM >> ");
              dlt_user_log_write_string(local_840,"persadmin_export_links");
              dlt_user_log_write_string(local_840,&DAT_0003e67c);
              dlt_user_log_write_finish(local_840);
            }
          }
LAB_0000dbb0:
          __stream = (FILE *)0x0;
        }
        bVar1 = false;
        puVar9 = (undefined1 *)0x0;
LAB_0000d96c:
        free(__ptr);
        if (__stream != (FILE *)0x0) {
          fclose(__stream);
        }
        goto LAB_0000d7a0;
      }
      goto LAB_0000d798;
    }
    if (__size != 0) {
      snprintf((char *)&DAT_0003e67c,0x200,
               ": persadmin_list_folder_get_size(<%s>, FilterFilesLink, false) failed",param_1);
      if (DAT_00040268 == (char *)0x0) goto LAB_0000d798;
      if (*DAT_00040268 < '\x02') goto LAB_0000d79c;
      goto LAB_0000d808;
    }
    bVar1 = true;
    __ptr = (void *)0x0;
LAB_0000d95c:
    if (__ptr != (void *)0x0) {
      __stream = (FILE *)0x0;
      puVar9 = (undefined1 *)0x0;
      goto LAB_0000d96c;
    }
  }
  else {
    param_2 = param_1;
LAB_0000d7d0:
    snprintf((char *)&DAT_0003e67c,0x200,": folder does not exist (%s)",param_2);
    if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
LAB_0000d808:
      iVar3 = dlt_user_log_write_start(&DAT_00040260,local_840,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(local_840,"COMM >> ");
        dlt_user_log_write_string(local_840,"persadmin_export_links");
        dlt_user_log_write_string(local_840,&DAT_0003e67c);
        dlt_user_log_write_finish(local_840);
      }
    }
LAB_0000d798:
    bVar1 = false;
  }
LAB_0000d79c:
  puVar9 = (undefined1 *)0x0;
LAB_0000d7a0:
  puVar4 = &DAT_ffec0001;
  if (bVar1) {
    puVar4 = puVar9;
  }
  return puVar4;
}



//==== FUN_0000df74 @ 0000df74 size=2236

undefined1 * FUN_0000df74(char *param_1,char *param_2)

{
  bool bVar1;
  size_t sVar2;
  FILE *__stream;
  char *pcVar3;
  int iVar4;
  uint uVar5;
  int *piVar6;
  char *pcVar7;
  undefined1 *puVar8;
  undefined4 local_c3c;
  char acStack_c38 [254];
  char acStack_b3a [258];
  char acStack_a38 [255];
  char acStack_939 [257];
  undefined1 auStack_838 [2072];
  
  if (param_2 == (char *)0x0 || param_1 == (char *)0x0) {
    DAT_0003e67c._0_1_ = ':';
    DAT_0003e67c._1_1_ = ' ';
    DAT_0003e67c._2_1_ = 'n';
    DAT_0003e67c._3_1_ = 'u';
    DAT_0003e680._0_1_ = 'l';
    DAT_0003e680._1_1_ = 'l';
    DAT_0003e680._2_1_ = ' ';
    DAT_0003e680._3_1_ = 'p';
    DAT_0003e684._0_1_ = 'a';
    DAT_0003e684._1_1_ = 'r';
    DAT_0003e684._2_1_ = 'a';
    DAT_0003e684._3_1_ = 'm';
    DAT_0003e688 = DAT_0003e688 & 0xffffff00;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_838,"COMM >> ");
      dlt_user_log_write_string(auStack_838,"persadmin_import_links");
      dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
      dlt_user_log_write_finish(auStack_838);
    }
    goto LAB_0000dfd0;
  }
  iVar4 = FUN_000144bc(param_1,1);
  if (iVar4 == 0) {
    iVar4 = FUN_000144bc(param_2,1);
    if (iVar4 == 0) {
      pcVar7 = strstr(param_2,"mnt-c");
      if (pcVar7 == (char *)0x0) {
        pcVar7 = strstr(param_2,"mnt-wt");
        bVar1 = false;
        if (pcVar7 == (char *)0x0) {
          pcVar7 = ": no cached or wt path (%s)";
          goto LAB_0000e008;
        }
      }
      else {
        bVar1 = true;
      }
      sVar2 = strlen(param_1);
      if ((int)sVar2 < 0xf2) {
        strncpy(acStack_939 + 1,param_1,0xff);
        if (acStack_939[sVar2] != '/') {
          sVar2 = strlen(acStack_939 + 1);
          memcpy(acStack_939 + sVar2 + 1,"/",2);
        }
        sVar2 = strlen(acStack_939 + 1);
        memcpy(acStack_939 + sVar2 + 1,"linksInfo.lnk",0xe);
        __stream = fopen(acStack_939 + 1,"r");
        if (__stream == (FILE *)0x0) {
          piVar6 = __errno_location();
          pcVar7 = strerror(*piVar6);
          snprintf((char *)&DAT_0003e67c,0x200,":fopen(<%s>, r) errno = %s",acStack_939 + 1,pcVar7);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
            dlt_user_log_write_string(auStack_838,"COMM >> ");
            dlt_user_log_write_string(auStack_838,"persadmin_import_links");
            dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
            dlt_user_log_write_finish(auStack_838);
          }
          bVar1 = true;
          goto LAB_0000e6b0;
        }
        sVar2 = strlen(param_2);
        if ((int)sVar2 < 0xff) {
          strncpy(acStack_c38,param_2,0xff);
          if (acStack_c38[sVar2 - 1] != '/') {
            sVar2 = strlen(acStack_c38);
            memcpy(acStack_c38 + sVar2,"/",2);
          }
          pcVar7 = acStack_b3a + 2;
          puVar8 = (undefined1 *)0x0;
LAB_0000e1ac:
          pcVar3 = fgets(pcVar7,0x100,__stream);
          if (pcVar3 != (char *)0x0) {
            sVar2 = strlen(pcVar7);
            if (0xfd < sVar2) {
              DAT_0003e67c._0_1_ = ':';
              DAT_0003e67c._1_1_ = ' ';
              DAT_0003e67c._2_1_ = 'u';
              DAT_0003e67c._3_1_ = 'n';
              DAT_0003e680._0_1_ = 'e';
              DAT_0003e680._1_1_ = 'x';
              DAT_0003e680._2_1_ = 'p';
              DAT_0003e680._3_1_ = 'e';
              DAT_0003e684._0_1_ = 'c';
              DAT_0003e684._1_1_ = 't';
              DAT_0003e684._2_1_ = 'e';
              DAT_0003e684._3_1_ = 'd';
              DAT_0003e688._0_1_ = ' ';
              DAT_0003e688._1_1_ = 'l';
              DAT_0003e688._2_1_ = 'i';
              DAT_0003e688._3_1_ = 'n';
              DAT_0003e68c._0_1_ = 'e';
              DAT_0003e68c._1_1_ = ' ';
              DAT_0003e68c._2_1_ = 't';
              DAT_0003e68c._3_1_ = 'o';
              DAT_0003e690._0_1_ = 'o';
              DAT_0003e690._1_1_ = ' ';
              DAT_0003e690._2_1_ = 'l';
              DAT_0003e690._3_1_ = 'o';
              DAT_0003e694._0_2_ = 0x676e;
              DAT_0003e694._2_1_ = 0;
              bVar1 = false;
              if (DAT_00040268 != (char *)0x0) {
                if (('\x01' < *DAT_00040268) &&
                   (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
                  dlt_user_log_write_string(auStack_838,"COMM >> ");
                  dlt_user_log_write_string(auStack_838,"persadmin_import_links");
                  dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
                  dlt_user_log_write_finish(auStack_838);
                }
LAB_0000e268:
                bVar1 = false;
              }
              goto LAB_0000e26c;
            }
            if (sVar2 != 0) {
              if (pcVar7[sVar2 - 1] == '\r' || pcVar7[sVar2 - 1] == '\n') {
                pcVar7[sVar2 - 1] = '\0';
              }
              if ((sVar2 != 1) && (pcVar7[sVar2 - 2] == '\r' || pcVar7[sVar2 - 2] == '\n')) {
                pcVar7[sVar2 - 2] = '\0';
              }
            }
            iVar4 = strcmp(pcVar7,"public");
            if (iVar4 == 0) {
              pcVar3 = "/Data/mnt-c/shared/public/";
              if (!bVar1) {
                pcVar3 = "/Data/mnt-wt/shared/public/";
              }
              snprintf(acStack_a38,0x100,"%s",pcVar3);
              uVar5 = snprintf(acStack_939 + 1,0x100,"%s%s",acStack_c38,"shared_public");
              if (uVar5 < 0x100) {
LAB_0000e3a4:
                iVar4 = FUN_000144bc(acStack_939 + 1,0);
                if ((iVar4 < 0) || (iVar4 = FUN_00014e9c(acStack_939 + 1), -1 < iVar4)) {
                  iVar4 = FUN_00014f94(acStack_939 + 1,acStack_a38);
                  if (iVar4 == 0) {
                    puVar8 = puVar8 + 1;
                    goto LAB_0000e1ac;
                  }
                  snprintf((char *)&DAT_0003e67c,0x200,
                           ": persadmin_create_symbolic_link(<%s>, <%s>) failed",acStack_939 + 1,
                           acStack_a38);
                }
                else {
                  snprintf((char *)&DAT_0003e67c,0x200,": unable to delete existing link (%s)",
                           acStack_939 + 1);
                }
                if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                   (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
                  dlt_user_log_write_string(auStack_838,"COMM >> ");
                  dlt_user_log_write_string(auStack_838,"persadmin_import_links");
                  dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
                  dlt_user_log_write_finish(auStack_838);
                }
                goto LAB_0000e268;
              }
              snprintf((char *)&DAT_0003e67c,0x200,": unexpected linkPathname too long (%s%s)",
                       acStack_c38,"shared_public");
joined_r0x0000e530:
              if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
                iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2);
                goto joined_r0x0000e4cc;
              }
            }
            else {
              iVar4 = sscanf(pcVar7,"%X",&local_c3c);
              if (iVar4 == 1) {
                pcVar3 = "/Data/mnt-c/shared/group/";
                if (!bVar1) {
                  pcVar3 = "/Data/mnt-wt/shared/group/";
                }
                snprintf(acStack_a38,0x100,"%s%02X",pcVar3,local_c3c);
                uVar5 = snprintf(acStack_939 + 1,0x100,"%s%s%02X",acStack_c38,"shared_group_",
                                 local_c3c);
                if (0xff < uVar5) {
                  snprintf((char *)&DAT_0003e67c,0x200,
                           ": unexpected linkPathname too long (%s%s%02X)",acStack_c38,
                           "shared_group_",local_c3c);
                  goto joined_r0x0000e530;
                }
                goto LAB_0000e3a4;
              }
              snprintf((char *)&DAT_0003e67c,0x200,
                       ": unable to extract group ID from (%s) - ignore it",pcVar7);
              if ((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) {
                iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,3);
joined_r0x0000e4cc:
                if (0 < iVar4) {
                  dlt_user_log_write_string(auStack_838,"COMM >> ");
                  dlt_user_log_write_string(auStack_838,"persadmin_import_links");
                  dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
                  dlt_user_log_write_finish(auStack_838);
                }
              }
            }
            goto LAB_0000e1ac;
          }
          bVar1 = true;
        }
        else {
          snprintf((char *)&DAT_0003e67c,0x200,": path too long (%s)",param_1);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
            dlt_user_log_write_string(auStack_838,"COMM >> ");
            dlt_user_log_write_string(auStack_838,"persadmin_import_links");
            dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
            dlt_user_log_write_finish(auStack_838);
          }
          puVar8 = (undefined1 *)0x0;
          bVar1 = false;
        }
LAB_0000e26c:
        fclose(__stream);
      }
      else {
        snprintf((char *)&DAT_0003e67c,0x200,": path too long (%s/%s)",param_1,"linksInfo.lnk");
        bVar1 = false;
        if (DAT_00040268 != (char *)0x0) {
          if (('\x01' < *DAT_00040268) &&
             (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
            dlt_user_log_write_string(auStack_838,"COMM >> ");
            dlt_user_log_write_string(auStack_838,"persadmin_import_links");
            dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
            dlt_user_log_write_finish(auStack_838);
          }
          bVar1 = false;
        }
LAB_0000e6b0:
        puVar8 = (undefined1 *)0x0;
      }
      if (bVar1) {
        return puVar8;
      }
      goto LAB_0000dfd0;
    }
    pcVar7 = ": folder does not exist (%s)";
  }
  else {
    pcVar7 = ": folder does not exist (%s)";
    param_2 = param_1;
  }
LAB_0000e008:
  snprintf((char *)&DAT_0003e67c,0x200,pcVar7,param_2);
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
    dlt_user_log_write_string(auStack_838,"COMM >> ");
    dlt_user_log_write_string(auStack_838,"persadmin_import_links");
    dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
    dlt_user_log_write_finish(auStack_838);
  }
LAB_0000dfd0:
  return &DAT_ffec0001;
}



//==== FUN_0000e834 @ 0000e834 size=384

int FUN_0000e834(char *param_1,void *param_2,size_t param_3)

{
  int iVar1;
  size_t sVar2;
  size_t sVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  char *__s;
  char *param0;
  size_t param1;
  undefined4 auStack_130 [2];
  char acStack_128 [260];
  
  sVar2 = strlen(param_1);
  sVar3 = strlen(gLocalWtPath);
  param1 = sVar2 + sVar3 + 1;
  iVar1 = -(sVar2 + sVar3 + 8 & 0xfffffff8);
  param0 = acStack_128 + iVar1;
  snprintf(param0,param1,"%s",param_1);
  *(char **)((int)auStack_130 + iVar1) = "";
  snprintf(param0 + sVar2,param1 - sVar2,gLocalWtPath);
  if ((param_1 == (char *)0x0 || param_2 == (void *)0x0) || ((int)param_3 < 1)) {
    iVar4 = -0x130001;
  }
  else {
    iVar6 = 0;
    memset(param_2,0,param_3);
    *(undefined4 *)((int)auStack_130 + iVar1) = 0;
    iVar4 = FUN_00016100(param0,param_2,param_3 - 1,6);
    if (-1 < iVar4) {
      if (iVar4 != 0) {
        do {
          while( true ) {
            __s = (char *)((int)param_2 + iVar6);
            sVar2 = strlen(__s);
            *(char **)((int)auStack_130 + iVar1) = __s;
            *(char **)((int)auStack_130 + iVar1 + 4) = "resource-table-cfg.itz";
            snprintf(acStack_128,0xff,"%s%s/%s",param0,*(char **)((int)auStack_130 + iVar1),
                     *(char **)((int)auStack_130 + iVar1 + 4));
            iVar5 = FUN_000144bc(acStack_128,0);
            if (-1 < iVar5) break;
            memmove(__s,__s + sVar2 + 1,~(iVar6 + sVar2) + iVar4);
            iVar4 = iVar4 + ~sVar2;
            memset((void *)((int)param_2 + iVar4),0,sVar2);
            if (iVar4 <= iVar6) goto LAB_0000e994;
          }
          iVar6 = iVar6 + sVar2 + 1;
        } while (iVar6 < iVar4);
      }
LAB_0000e994:
      return iVar4 + 1;
    }
  }
  return iVar4;
}



//==== FUN_0000e9b4 @ 0000e9b4 size=148

int FUN_0000e9b4(char *param_1)

{
  size_t sVar1;
  size_t sVar2;
  int iVar3;
  char *param0;
  size_t param1;
  undefined4 auStack_20 [2];
  
  sVar1 = strlen(param_1);
  sVar2 = strlen(gLocalWtPath);
  param1 = sVar1 + sVar2 + 1;
  iVar3 = -(sVar1 + sVar2 + 8 & 0xfffffff8);
  param0 = (char *)((int)auStack_20 + iVar3 + 8);
  snprintf(param0,param1,"%s",param_1);
  *(char **)((int)auStack_20 + iVar3) = "";
  snprintf(param0 + sVar1,param1 - sVar1,gLocalWtPath);
  iVar3 = FUN_00015ef8(param0,6,0);
  if (0 < iVar3) {
    iVar3 = iVar3 + 1;
  }
  return iVar3;
}



//==== FUN_0000ea48 @ 0000ea48 size=2016

int FUN_0000ea48(char *param_1,char *param_2)

{
  int iVar1;
  char *pcVar2;
  size_t sVar3;
  int iVar4;
  int iVar5;
  ssize_t sVar6;
  int iVar7;
  int iVar8;
  char acStack_4e40 [511];
  char acStack_4c41 [513];
  char acStack_4a40 [512];
  undefined1 auStack_4840 [2072];
  undefined1 auStack_4028 [16388];
  
  if (param_2 == (char *)0x0 || param_1 == (char *)0x0) {
    DAT_0003e67c._0_1_ = ':';
    DAT_0003e67c._1_1_ = ' ';
    DAT_0003e67c._2_1_ = 'i';
    DAT_0003e67c._3_1_ = 'n';
    DAT_0003e680._0_1_ = 'v';
    DAT_0003e680._1_1_ = 'a';
    DAT_0003e680._2_1_ = 'l';
    DAT_0003e680._3_1_ = 'i';
    DAT_0003e684._0_1_ = 'd';
    DAT_0003e684._1_1_ = ' ';
    DAT_0003e684._2_1_ = 'p';
    DAT_0003e684._3_1_ = 'a';
    DAT_0003e688._0_1_ = 'r';
    DAT_0003e688._1_1_ = 'a';
    DAT_0003e688._2_1_ = 'm';
    DAT_0003e688._3_1_ = 'e';
    DAT_0003e68c._0_1_ = 't';
    DAT_0003e68c._1_1_ = 'e';
    DAT_0003e68c._2_1_ = 'r';
    DAT_0003e68c._3_1_ = 's';
    DAT_0003e690 = DAT_0003e690 & 0xffffff00;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_4028,"COMM >> ");
      dlt_user_log_write_string(auStack_4028,"persadmin_compress");
      dlt_user_log_write_string(auStack_4028,&DAT_0003e67c);
      dlt_user_log_write_finish(auStack_4028);
    }
LAB_0000eafc:
    iVar7 = -0x130001;
LAB_0000eb00:
    iVar1 = 0;
  }
  else {
    pcVar2 = acStack_4c41 + 1;
    iVar1 = snprintf(pcVar2,0x200,"%s",param_2);
    if ((iVar1 < 2) || (acStack_4c41[1] != '/')) goto LAB_0000eafc;
    if (acStack_4c41[iVar1] == '/') {
      acStack_4c41[iVar1] = '\0';
    }
    snprintf((char *)&DAT_0003e67c,0x200,": create <%s> from <%s>",param_1,pcVar2);
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_4028,"COMM >> ");
      dlt_user_log_write_string(auStack_4028,"persadmin_compress");
      dlt_user_log_write_string(auStack_4028,&DAT_0003e67c);
      dlt_user_log_write_finish(auStack_4028);
    }
    iVar1 = archive_write_new();
    if (iVar1 == 0) {
      DAT_0003e67c._0_1_ = ':';
      DAT_0003e67c._1_1_ = ' ';
      DAT_0003e67c._2_1_ = 'a';
      DAT_0003e67c._3_1_ = 'r';
      DAT_0003e680._0_1_ = 'c';
      DAT_0003e680._1_1_ = 'h';
      DAT_0003e680._2_1_ = 'i';
      DAT_0003e680._3_1_ = 'v';
      DAT_0003e684._0_1_ = 'e';
      DAT_0003e684._1_1_ = '_';
      DAT_0003e684._2_1_ = 'w';
      DAT_0003e684._3_1_ = 'r';
      DAT_0003e688._0_1_ = 'i';
      DAT_0003e688._1_1_ = 't';
      DAT_0003e688._2_1_ = 'e';
      DAT_0003e688._3_1_ = '_';
      DAT_0003e68c._0_1_ = 'n';
      DAT_0003e68c._1_1_ = 'e';
      DAT_0003e68c._2_1_ = 'w';
      DAT_0003e68c._3_1_ = ' ';
      DAT_0003e690._0_1_ = 'E';
      DAT_0003e690._1_1_ = 'R';
      DAT_0003e690._2_1_ = 'R';
      DAT_0003e690._3_1_ = '\0';
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_4028,"COMM >> ");
        dlt_user_log_write_string(auStack_4028,"persadmin_compress");
        dlt_user_log_write_string(auStack_4028,&DAT_0003e67c);
        dlt_user_log_write_finish(auStack_4028);
      }
      iVar7 = -0x19;
      goto LAB_0000eb00;
    }
    iVar7 = archive_write_set_compression_gzip();
    if (iVar7 == 0) {
      archive_write_set_format_pax(iVar1);
      if ((*param_1 == '-') && (param_1[1] == '\0')) {
        param_1 = (char *)0x0;
      }
      iVar7 = archive_write_open_filename(iVar1,param_1);
      if (iVar7 != 0) {
        pcVar2 = ": archive_write_open_filename ERR %d";
        goto LAB_0000f028;
      }
      iVar8 = archive_read_disk_new();
      if (iVar8 != 0) {
        archive_read_disk_set_standard_lookup();
        iVar7 = archive_read_disk_open(iVar8,pcVar2);
        if (iVar7 != 0) {
          pcVar2 = (char *)archive_error_string(iVar8);
          snprintf((char *)&DAT_0003e67c,0x200,": archive_read_disk_new ERR %s",pcVar2);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,2), 0 < iVar4)) {
            dlt_user_log_write_string(auStack_4028,"COMM >> ");
            dlt_user_log_write_string(auStack_4028,"persadmin_compress");
            dlt_user_log_write_string(auStack_4028,&DAT_0003e67c);
            dlt_user_log_write_finish(auStack_4028);
          }
        }
        goto LAB_0000eb08;
      }
      DAT_0003e67c._0_1_ = ':';
      DAT_0003e67c._1_1_ = ' ';
      DAT_0003e67c._2_1_ = 'a';
      DAT_0003e67c._3_1_ = 'r';
      DAT_0003e680._0_1_ = 'c';
      DAT_0003e680._1_1_ = 'h';
      DAT_0003e680._2_1_ = 'i';
      DAT_0003e680._3_1_ = 'v';
      DAT_0003e684._0_1_ = 'e';
      DAT_0003e684._1_1_ = '_';
      DAT_0003e684._2_1_ = 'r';
      DAT_0003e684._3_1_ = 'e';
      DAT_0003e688._0_1_ = 'a';
      DAT_0003e688._1_1_ = 'd';
      DAT_0003e688._2_1_ = '_';
      DAT_0003e688._3_1_ = 'd';
      DAT_0003e68c._0_1_ = 'i';
      DAT_0003e68c._1_1_ = 's';
      DAT_0003e68c._2_1_ = 'k';
      DAT_0003e68c._3_1_ = '_';
      DAT_0003e690._0_1_ = 'n';
      DAT_0003e690._1_1_ = 'e';
      DAT_0003e690._2_1_ = 'w';
      DAT_0003e690._3_1_ = ' ';
      DAT_0003e694._0_1_ = 'E';
      DAT_0003e694._1_1_ = 'R';
      DAT_0003e694._2_1_ = 'R';
      DAT_0003e694._3_1_ = '\0';
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar7 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,2), 0 < iVar7)) {
        dlt_user_log_write_string(auStack_4028,"COMM >> ");
        dlt_user_log_write_string(auStack_4028,"persadmin_compress");
        dlt_user_log_write_string(auStack_4028,&DAT_0003e67c);
        dlt_user_log_write_finish(auStack_4028);
      }
      iVar7 = -0x19;
    }
    else {
      pcVar2 = ": archive_write_set_compression_gzip ERR %d";
LAB_0000f028:
      snprintf((char *)&DAT_0003e67c,0x200,pcVar2,iVar7);
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar8 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,2), 0 < iVar8)) {
        dlt_user_log_write_string(auStack_4028,"COMM >> ");
        dlt_user_log_write_string(auStack_4028,"persadmin_compress");
        dlt_user_log_write_string(auStack_4028,&DAT_0003e67c);
        dlt_user_log_write_finish(auStack_4028);
      }
    }
  }
  iVar8 = 0;
LAB_0000eb08:
  memset(acStack_4e40,0,0x200);
  snprintf(acStack_4e40,0x200,acStack_4c41 + 1);
  pcVar2 = strrchr(acStack_4e40,0x2f);
  if (pcVar2 != (char *)0x0) {
    *pcVar2 = '\0';
  }
  sVar3 = strlen(acStack_4e40);
  do {
    if (iVar7 != 0) {
      if (iVar8 != 0) {
        archive_read_close(iVar8);
        archive_read_free(iVar8);
      }
      if (iVar1 != 0) {
        archive_write_close(iVar1);
        archive_write_free(iVar1);
      }
      if (iVar7 == 1) {
        iVar7 = 0;
      }
      return iVar7;
    }
    iVar4 = archive_entry_new();
    iVar7 = archive_read_next_header2(iVar8,iVar4);
    if (iVar7 == 0) {
      iVar7 = archive_entry_pathname(iVar4);
      if (iVar7 != 0) {
        memset(acStack_4a40,0,0x200);
        snprintf(acStack_4a40,0x200,"%s",(char *)(iVar7 + sVar3));
        archive_entry_copy_pathname(iVar4,acStack_4a40);
      }
      archive_read_disk_descend(iVar8);
      iVar7 = archive_write_header(iVar1,iVar4);
      if (iVar7 < 0) {
        pcVar2 = (char *)archive_error_string(iVar1);
        snprintf((char *)&DAT_0003e67c,0x200,": archive_write_header ERR %s",pcVar2);
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_4840,2), 0 < iVar5)) {
          dlt_user_log_write_string(auStack_4840,"COMM >> ");
          dlt_user_log_write_string(auStack_4840,"persadmin_compress");
          dlt_user_log_write_string(auStack_4840,&DAT_0003e67c);
          dlt_user_log_write_finish(auStack_4840);
        }
        if (iVar7 == -0x1e) {
          DAT_0003e67c._0_1_ = ':';
          DAT_0003e67c._1_1_ = ' ';
          DAT_0003e67c._2_1_ = 'a';
          DAT_0003e67c._3_1_ = 'r';
          DAT_0003e680._0_1_ = 'c';
          DAT_0003e680._1_1_ = 'h';
          DAT_0003e680._2_1_ = 'i';
          DAT_0003e680._3_1_ = 'v';
          DAT_0003e684._0_1_ = 'e';
          DAT_0003e684._1_1_ = '_';
          DAT_0003e684._2_1_ = 'w';
          DAT_0003e684._3_1_ = 'r';
          DAT_0003e688._0_1_ = 'i';
          DAT_0003e688._1_1_ = 't';
          DAT_0003e688._2_1_ = 'e';
          DAT_0003e688._3_1_ = '_';
          DAT_0003e68c._0_1_ = 'h';
          DAT_0003e68c._1_1_ = 'e';
          DAT_0003e68c._2_1_ = 'a';
          DAT_0003e68c._3_1_ = 'd';
          DAT_0003e690._0_1_ = 'e';
          DAT_0003e690._1_1_ = 'r';
          DAT_0003e690._2_1_ = ' ';
          DAT_0003e690._3_1_ = 'E';
          DAT_0003e694._0_1_ = 'R';
          DAT_0003e694._1_1_ = 'R';
          DAT_0003e694._2_1_ = ' ';
          DAT_0003e694._3_1_ = 'F';
          DAT_0003e698._0_1_ = 'A';
          DAT_0003e698._1_1_ = 'T';
          DAT_0003e698._2_1_ = 'A';
          DAT_0003e698._3_1_ = 'L';
          DAT_0003e69c = 0;
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_4840,2), 0 < iVar5)) {
            dlt_user_log_write_string(auStack_4840,"COMM >> ");
            dlt_user_log_write_string(auStack_4840,"persadmin_compress");
            dlt_user_log_write_string(auStack_4840,&DAT_0003e67c);
            dlt_user_log_write_finish(auStack_4840);
          }
        }
        else if (-0x19 < iVar7) goto LAB_0000eca8;
      }
      else {
LAB_0000eca8:
        pcVar2 = (char *)archive_entry_sourcepath(iVar4);
        iVar5 = open(pcVar2,0);
        while (sVar6 = read(iVar5,auStack_4028,0x4000), 0 < sVar6) {
          archive_write_data(iVar1,auStack_4028);
        }
        close(iVar5);
      }
    }
    else if (iVar7 != 1) {
      pcVar2 = (char *)archive_error_string(iVar8);
      snprintf((char *)&DAT_0003e67c,0x200,": archive_read_next_header2 ERR %s",pcVar2);
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_4840,2), 0 < iVar5)) {
        dlt_user_log_write_string(auStack_4840,"COMM >> ");
        dlt_user_log_write_string(auStack_4840,"persadmin_compress");
        dlt_user_log_write_string(auStack_4840,&DAT_0003e67c);
        dlt_user_log_write_finish(auStack_4840);
      }
    }
    if (iVar4 != 0) {
      archive_entry_free(iVar4);
    }
  } while( true );
}



//==== FUN_0000f22c @ 0000f22c size=1524

/* WARNING: Restarted to delay deadcode elimination for space: ram */

int FUN_0000f22c(int param_1,char *param_2)

{
  char cVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  char *pcVar6;
  undefined4 uVar7;
  undefined8 uVar8;
  undefined4 local_abc;
  undefined1 auStack_ab8 [128];
  char acStack_a38 [512];
  undefined1 auStack_838 [2076];
  
  local_abc = 0;
  if (param_2 == (char *)0x0 || param_1 == 0) {
    DAT_0003e67c._0_1_ = ':';
    DAT_0003e67c._1_1_ = ' ';
    DAT_0003e67c._2_1_ = 'i';
    DAT_0003e67c._3_1_ = 'n';
    DAT_0003e680._0_1_ = 'v';
    DAT_0003e680._1_1_ = 'a';
    DAT_0003e680._2_1_ = 'l';
    DAT_0003e680._3_1_ = 'i';
    DAT_0003e684._0_1_ = 'd';
    DAT_0003e684._1_1_ = ' ';
    DAT_0003e684._2_1_ = 'p';
    DAT_0003e684._3_1_ = 'a';
    DAT_0003e688._0_1_ = 'r';
    DAT_0003e688._1_1_ = 'a';
    DAT_0003e688._2_1_ = 'm';
    DAT_0003e688._3_1_ = 'e';
    DAT_0003e68c._0_1_ = 't';
    DAT_0003e68c._1_1_ = 'e';
    DAT_0003e68c._2_1_ = 'r';
    DAT_0003e68c._3_1_ = 's';
    DAT_0003e690 = DAT_0003e690 & 0xffffff00;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"COMM >> ");
      dlt_user_log_write_string(auStack_838,"persadmin_uncompress");
      dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  else {
    iVar2 = archive_read_new();
    if (iVar2 != 0) {
      archive_read_support_format_all();
      archive_read_support_compression_all(iVar2);
      iVar3 = archive_write_disk_new();
      if (iVar3 == 0) {
        iVar4 = -0x19;
        archive_write_disk_set_options(0,0x66);
        archive_write_disk_set_standard_lookup(0);
      }
      else {
        archive_write_disk_set_options(iVar3,0x66);
        archive_write_disk_set_standard_lookup(iVar3);
        iVar4 = archive_read_open_filename(iVar2,param_1,0x2800);
joined_r0x0000f29c:
        if (iVar4 == 0) {
          do {
            iVar4 = archive_read_next_header(iVar2,&local_abc);
            if (iVar4 != 0) {
              if (iVar4 == 1) goto LAB_0000f2c4;
              snprintf((char *)&DAT_0003e67c,0x200,": archive_read_next_header ERR %d",iVar4);
              if (DAT_00040268 == (char *)0x0) goto joined_r0x0000f29c;
              cVar1 = *DAT_00040268;
              goto joined_r0x0000f480;
            }
            memset(acStack_a38,0,0x200);
            pcVar6 = (char *)archive_entry_pathname(local_abc);
            snprintf(acStack_a38,0x200,"%s%s",param_2,pcVar6);
            snprintf((char *)&DAT_0003e67c,0x200,": archive_entry_pathname %s",acStack_a38);
            if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
               (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,6), 0 < iVar4)) {
              dlt_user_log_write_string(auStack_838,"COMM >> ");
              dlt_user_log_write_string(auStack_838,"persadmin_uncompress");
              dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
              dlt_user_log_write_finish(auStack_838);
            }
            archive_entry_copy_pathname(local_abc,acStack_a38);
            iVar4 = archive_write_header(iVar3,local_abc);
            if (iVar4 != 0) {
              uVar7 = archive_error_string(iVar3);
              pcVar6 = ": archive_write_header ERR %s";
              goto LAB_0000f464;
            }
            uVar8 = archive_entry_size(local_abc);
            if ((int)(uint)((int)uVar8 == 0) <= (int)((ulonglong)uVar8 >> 0x20)) {
LAB_0000f488:
              iVar4 = archive_read_data(iVar2,auStack_ab8,0x80);
              if (iVar4 < 0) {
                DAT_0003e67c._0_1_ = ':';
                DAT_0003e67c._1_1_ = ' ';
                DAT_0003e67c._2_1_ = 'a';
                DAT_0003e67c._3_1_ = 'r';
                DAT_0003e680._0_1_ = 'c';
                DAT_0003e680._1_1_ = 'h';
                DAT_0003e680._2_1_ = 'i';
                DAT_0003e680._3_1_ = 'v';
                DAT_0003e684._0_1_ = 'e';
                DAT_0003e684._1_1_ = '_';
                DAT_0003e684._2_1_ = 'r';
                DAT_0003e684._3_1_ = 'e';
                DAT_0003e688._0_1_ = 'a';
                DAT_0003e688._1_1_ = 'd';
                DAT_0003e688._2_1_ = '_';
                DAT_0003e688._3_1_ = 'd';
                DAT_0003e68c._0_1_ = 'a';
                DAT_0003e68c._1_1_ = 't';
                DAT_0003e68c._2_1_ = 'a';
                DAT_0003e68c._3_1_ = ' ';
                DAT_0003e690._0_1_ = 'E';
                DAT_0003e690._1_1_ = 'R';
                DAT_0003e690._2_1_ = 'R';
                DAT_0003e690._3_1_ = '\0';
                if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                   (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
                  dlt_user_log_write_string(auStack_838,"COMM >> ");
                  dlt_user_log_write_string(auStack_838,"persadmin_common_priv_copy_data");
                  dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
                  dlt_user_log_write_finish(auStack_838);
                }
                goto LAB_0000f544;
              }
              if (iVar4 != 0) goto code_r0x0000f4b0;
            }
            iVar4 = archive_write_finish_entry(iVar3);
          } while (iVar4 == 0);
          uVar7 = archive_error_string(iVar3);
          pcVar6 = ": archive_write_finish_entry ERR %s";
LAB_0000f464:
          snprintf((char *)&DAT_0003e67c,0x200,pcVar6,uVar7);
          if (DAT_00040268 != (char *)0x0) {
            cVar1 = *DAT_00040268;
joined_r0x0000f480:
            if (('\x01' < cVar1) &&
               (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar5)) {
              dlt_user_log_write_string(auStack_838,"COMM >> ");
              dlt_user_log_write_string(auStack_838,"persadmin_uncompress");
              dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
              dlt_user_log_write_finish(auStack_838);
            }
          }
          goto joined_r0x0000f29c;
        }
      }
LAB_0000f2c4:
      archive_read_close(iVar2);
      archive_read_free(iVar2);
      if (iVar3 != 0) {
        archive_write_close(iVar3);
        archive_write_free(iVar3);
      }
      if (iVar4 == 1) {
        iVar4 = 0;
      }
      return iVar4;
    }
    DAT_0003e67c._0_1_ = ':';
    DAT_0003e67c._1_1_ = ' ';
    DAT_0003e67c._2_1_ = 'a';
    DAT_0003e67c._3_1_ = 'r';
    DAT_0003e680._0_1_ = 'c';
    DAT_0003e680._1_1_ = 'h';
    DAT_0003e680._2_1_ = 'i';
    DAT_0003e680._3_1_ = 'v';
    DAT_0003e684._0_1_ = 'e';
    DAT_0003e684._1_1_ = '_';
    DAT_0003e684._2_1_ = 'r';
    DAT_0003e684._3_1_ = 'e';
    DAT_0003e688._0_1_ = 'a';
    DAT_0003e688._1_1_ = 'd';
    DAT_0003e688._2_1_ = '_';
    DAT_0003e688._3_1_ = 'n';
    DAT_0003e68c._0_1_ = 'e';
    DAT_0003e68c._1_1_ = 'w';
    DAT_0003e68c._2_1_ = ' ';
    DAT_0003e68c._3_1_ = 'E';
    DAT_0003e690 = CONCAT13(DAT_0003e690._3_1_,0x5252);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"COMM >> ");
      dlt_user_log_write_string(auStack_838,"persadmin_uncompress");
      dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  return -0x19;
code_r0x0000f4b0:
  iVar4 = archive_write_data(iVar3,auStack_ab8,0x80);
  if (iVar4 < 0) {
    DAT_0003e67c._0_1_ = ':';
    DAT_0003e67c._1_1_ = ' ';
    DAT_0003e67c._2_1_ = 'a';
    DAT_0003e67c._3_1_ = 'r';
    DAT_0003e680._0_1_ = 'c';
    DAT_0003e680._1_1_ = 'h';
    DAT_0003e680._2_1_ = 'i';
    DAT_0003e680._3_1_ = 'v';
    DAT_0003e684._0_1_ = 'e';
    DAT_0003e684._1_1_ = '_';
    DAT_0003e684._2_1_ = 'w';
    DAT_0003e684._3_1_ = 'r';
    DAT_0003e688._0_1_ = 'i';
    DAT_0003e688._1_1_ = 't';
    DAT_0003e688._2_1_ = 'e';
    DAT_0003e688._3_1_ = '_';
    DAT_0003e68c._0_1_ = 'd';
    DAT_0003e68c._1_1_ = 'a';
    DAT_0003e68c._2_1_ = 't';
    DAT_0003e68c._3_1_ = 'a';
    DAT_0003e690._0_1_ = ' ';
    DAT_0003e690._1_1_ = 'E';
    DAT_0003e690._2_1_ = 'R';
    DAT_0003e690._3_1_ = 'R';
    DAT_0003e694._0_1_ = 0;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_838,"COMM >> ");
      dlt_user_log_write_string(auStack_838,"persadmin_common_priv_copy_data");
      dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
      dlt_user_log_write_finish(auStack_838);
    }
LAB_0000f544:
    pcVar6 = (char *)archive_error_string(iVar3);
    snprintf((char *)&DAT_0003e67c,0x200,": copy_data ERR %s",pcVar6);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_838,"COMM >> ");
      dlt_user_log_write_string(auStack_838,"persadmin_uncompress");
      dlt_user_log_write_string(auStack_838,&DAT_0003e67c);
      dlt_user_log_write_finish(auStack_838);
    }
    iVar4 = -0x19;
    goto LAB_0000f2c4;
  }
  goto LAB_0000f488;
}



//==== FUN_0000f828 @ 0000f828 size=84

undefined4 FUN_0000f828(char *param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  
  iVar2 = 0;
  do {
    iVar1 = strcmp((char *)(&DAT_0002ef7c)[iVar2 * 2],param_1);
    iVar3 = iVar2 + 1;
    if (iVar1 == 0) {
      return (&DAT_0002ef80)[iVar2 * 2];
    }
    iVar2 = iVar3;
  } while (iVar3 != 0x23);
  return 0;
}



//==== FUN_0000f87c @ 0000f87c size=212

int FUN_0000f87c(undefined4 param_1,int *param_2,size_t *param_3)

{
  int iVar1;
  int iVar2;
  size_t sVar3;
  undefined4 *puVar4;
  char *__s;
  int iVar5;
  size_t sVar6;
  
  iVar5 = *param_2;
  sVar6 = *param_3;
  iVar1 = json_object_get_object();
  if (iVar1 == 0) {
    iVar1 = 0;
  }
  else {
    iVar1 = 0;
    iVar2 = json_object_get_object(param_1);
    puVar4 = *(undefined4 **)(iVar2 + 0x20);
    if (puVar4 == (undefined4 *)0x0) {
      __s = (char *)0x0;
    }
    else {
      __s = (char *)*puVar4;
    }
    while (__s != (char *)0x0 && puVar4 != (undefined4 *)0x0) {
      sVar3 = strlen(__s);
      iVar2 = sVar3 + 1;
      iVar1 = iVar1 + iVar2;
      if (iVar5 != 0) {
        if ((int)sVar6 < iVar1) {
          iVar1 = -0x130002;
        }
        else {
          snprintf((char *)*param_2,*param_3,"%s%c",__s,0);
          sVar3 = *param_3;
          *param_2 = *param_2 + iVar2;
          *param_3 = sVar3 - iVar2;
        }
      }
      puVar4 = (undefined4 *)puVar4[2];
      if (puVar4 != (undefined4 *)0x0) {
        __s = (char *)*puVar4;
      }
    }
  }
  return iVar1;
}



//==== FUN_0000f950 @ 0000f950 size=288

undefined1 *
FUN_0000f950(undefined4 param_1,char *param_2,undefined4 param_3,undefined4 param_4,int param_5)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 *puVar4;
  uint uVar5;
  char *__s2;
  undefined1 *puVar6;
  undefined4 *puVar7;
  
  puVar6 = &DAT_ffec0001;
  if (param_5 + 1U < 7) {
    puVar6 = (undefined1 *)0x0;
  }
  iVar1 = json_object_get_object();
  if (iVar1 != 0) {
    iVar1 = json_object_get_object(param_1);
    puVar7 = *(undefined4 **)(iVar1 + 0x20);
    if (puVar7 != (undefined4 *)0x0) goto LAB_0000f9b0;
    __s2 = (char *)0x0;
    iVar1 = 0;
    while (__s2 != (char *)0x0 && puVar7 != (undefined4 *)0x0) {
      uVar5 = ~(uint)puVar6 >> 0x1f;
      if (iVar1 == 0) {
        uVar5 = 0;
      }
      if (uVar5 == 0) {
        return puVar6;
      }
      iVar2 = strcmp(param_2,__s2);
      if (iVar2 == 0) {
        iVar1 = json_object_get_type(iVar1);
        if (iVar1 == 4) {
          uVar3 = json_object_object_get(param_1,__s2);
          puVar6 = (undefined1 *)FUN_0000f87c(uVar3,param_3,param_4);
          return puVar6;
        }
        return puVar6;
      }
      iVar2 = json_object_get_type(iVar1);
      if (iVar2 == 4) {
        uVar3 = json_object_object_get(param_1,__s2);
        puVar4 = (undefined1 *)FUN_0000f950(uVar3,param_2,param_3,param_4,param_5 + 1U);
        puVar6 = puVar6 + (int)puVar4;
        if ((int)puVar4 < 0) {
          puVar6 = puVar4;
        }
      }
      puVar7 = (undefined4 *)puVar7[2];
      if (puVar7 != (undefined4 *)0x0) {
LAB_0000f9b0:
        __s2 = (char *)*puVar7;
        iVar1 = puVar7[1];
      }
    }
  }
  return puVar6;
}



//==== FUN_0000fa70 @ 0000fa70 size=328

int FUN_0000fa70(undefined4 param_1,int *param_2,size_t *param_3)

{
  undefined4 uVar1;
  char *__s;
  size_t sVar2;
  int iVar3;
  int iVar4;
  size_t sVar5;
  
  iVar4 = *param_2;
  sVar5 = *param_3;
  uVar1 = json_object_get_type();
  switch(uVar1) {
  case 1:
    puts("NOT IMPLEMENTED - json_type_boolean");
    return -0x13000a;
  case 2:
    puts("NOT IMPLEMENTED - json_type_double");
    return -0x13000a;
  case 3:
    puts("NOT IMPLEMENTED - json_type_int");
    return -0x13000a;
  default:
    puts("NOT IMPLEMENTED");
    return -0x13000a;
  case 5:
    puts("NOT IMPLEMENTED - json_type_array");
    return -0x13000a;
  case 6:
    break;
  }
  __s = (char *)json_object_get_string(param_1);
  sVar2 = strlen(__s);
  iVar3 = sVar2 + 1;
  if (iVar4 != 0) {
    if ((int)sVar5 < iVar3) {
      iVar3 = -0x130002;
    }
    else {
      snprintf((char *)*param_2,*param_3,"%s%c",__s,0);
      sVar5 = *param_3;
      *param_2 = *param_2 + iVar3;
      *param_3 = sVar5 - iVar3;
    }
  }
  return iVar3;
}



//==== FUN_0000fbd0 @ 0000fbd0 size=376

undefined1 * FUN_0000fbd0(undefined4 param_1,int *param_2,size_t *param_3,int param_4)

{
  int iVar1;
  size_t sVar2;
  undefined4 uVar3;
  size_t sVar4;
  undefined4 *puVar5;
  uint uVar6;
  undefined1 *puVar7;
  char *__s;
  int iVar8;
  undefined1 *puVar9;
  int iVar10;
  
  sVar4 = *param_3;
  iVar8 = *param_2;
  if (param_4 + 1U < 7) {
    puVar9 = (undefined1 *)0x0;
  }
  else {
    puVar9 = &DAT_ffec0001;
  }
  iVar1 = json_object_get_object();
  if (iVar1 != 0) {
    iVar1 = json_object_get_object(param_1);
    puVar5 = *(undefined4 **)(iVar1 + 0x20);
    if (puVar5 != (undefined4 *)0x0) goto LAB_0000fc5c;
    iVar1 = 0;
    __s = (char *)0x0;
    while (__s != (char *)0x0 && puVar5 != (undefined4 *)0x0) {
      uVar6 = ~(uint)puVar9 >> 0x1f;
      if (iVar1 == 0) {
        uVar6 = 0;
      }
      if (uVar6 == 0) {
        return puVar9;
      }
      sVar2 = strlen(__s);
      iVar10 = sVar2 + 1;
      puVar7 = puVar9 + iVar10;
      if (iVar8 != 0) {
        if ((int)sVar4 < (int)puVar7) {
          puVar7 = (undefined1 *)0xffecfffe;
        }
        else {
          snprintf((char *)*param_2,*param_3,"%s%c",__s,0);
          sVar2 = *param_3;
          *param_2 = *param_2 + iVar10;
          *param_3 = sVar2 - iVar10;
        }
      }
      iVar10 = json_object_get_type(iVar1);
      if (iVar10 == 4) {
        uVar3 = json_object_object_get(param_1,__s);
        puVar9 = (undefined1 *)FUN_0000fbd0(uVar3,param_2,param_3,param_4 + 1U);
      }
      else {
        puVar9 = (undefined1 *)FUN_0000fa70(iVar1,param_2,param_3);
      }
      if (-1 < (int)puVar9) {
        puVar9 = puVar9 + (int)puVar7;
      }
      puVar5 = (undefined4 *)puVar5[2];
      if (puVar5 != (undefined4 *)0x0) {
LAB_0000fc5c:
        __s = (char *)*puVar5;
        iVar1 = puVar5[1];
      }
    }
  }
  return puVar9;
}



//==== FUN_0000fd48 @ 0000fd48 size=316

undefined1 *
FUN_0000fd48(undefined4 param_1,char *param_2,undefined4 param_3,undefined4 param_4,int param_5)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 *puVar4;
  uint uVar5;
  char *__s2;
  undefined1 *puVar6;
  uint uVar7;
  undefined4 *puVar8;
  
  puVar6 = &DAT_ffec0001;
  uVar7 = param_5 + 1;
  if (uVar7 < 7) {
    puVar6 = (undefined1 *)0x0;
  }
  iVar1 = json_object_get_object();
  if (iVar1 != 0) {
    iVar1 = json_object_get_object(param_1);
    puVar8 = *(undefined4 **)(iVar1 + 0x20);
    if (puVar8 != (undefined4 *)0x0) goto LAB_0000fda8;
    __s2 = (char *)0x0;
    iVar1 = 0;
    while (__s2 != (char *)0x0 && puVar8 != (undefined4 *)0x0) {
      uVar5 = ~(uint)puVar6 >> 0x1f;
      if (iVar1 == 0) {
        uVar5 = 0;
      }
      if (uVar5 == 0) {
        return puVar6;
      }
      iVar2 = strcmp(param_2,__s2);
      if (iVar2 == 0) {
        iVar2 = json_object_get_type(iVar1);
        if (iVar2 == 4) {
          uVar3 = json_object_object_get(param_1,__s2);
          puVar6 = (undefined1 *)FUN_0000fbd0(uVar3,param_3,param_4,uVar7);
          return puVar6;
        }
        puVar6 = (undefined1 *)FUN_0000fa70(iVar1,param_3,param_4);
        return puVar6;
      }
      iVar2 = json_object_get_type(iVar1);
      if (iVar2 == 4) {
        uVar3 = json_object_object_get(param_1,__s2);
        puVar4 = (undefined1 *)FUN_0000fd48(uVar3,param_2,param_3,param_4,uVar7);
        puVar6 = puVar6 + (int)puVar4;
        if ((int)puVar4 < 0) {
          puVar6 = puVar4;
        }
      }
      puVar8 = (undefined4 *)puVar8[2];
      if (puVar8 != (undefined4 *)0x0) {
LAB_0000fda8:
        __s2 = (char *)*puVar8;
        iVar1 = puVar8[1];
      }
    }
  }
  return puVar6;
}



//==== FUN_0000fe84 @ 0000fe84 size=660

undefined1 * FUN_0000fe84(char *param_1,undefined4 param_2)

{
  char *pcVar1;
  undefined1 *puVar2;
  void *__ptr;
  FILE *__stream;
  undefined1 *puVar3;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  int iVar7;
  undefined *puVar8;
  undefined1 *puVar9;
  undefined1 auStack_840 [2076];
  
  if (param_1 == (char *)0x0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_840,"CFG >> ");
      dlt_user_log_write_string(auStack_840,"persAdmCfgFileOpen");
      dlt_user_log_write_string(auStack_840,"-");
      dlt_user_log_write_string(auStack_840,"invalid input parameters");
      dlt_user_log_write_finish(auStack_840);
    }
    return (undefined1 *)0xffecffff;
  }
  if (DAT_0003e888 == '\0') {
    puVar9 = (undefined1 *)0x1;
  }
  else {
    puVar8 = &DAT_0003e87c;
    puVar9 = (undefined1 *)0x2;
    while (pcVar1 = puVar8 + 0x18, puVar8 = puVar8 + 0xc, *pcVar1 != '\0') {
      puVar9 = puVar9 + 1;
      if (puVar9 == (undefined1 *)0x10) {
        return (undefined1 *)0xffecfffd;
      }
    }
  }
  puVar2 = (undefined1 *)FUN_0001465c(param_1);
  if ((int)puVar2 < 1) {
    if (puVar2 == (undefined1 *)0x0) {
      puVar2 = (undefined1 *)0xffecfffc;
    }
  }
  else {
    __ptr = malloc((size_t)(puVar2 + 1));
    if (__ptr != (void *)0x0) {
      *(undefined1 *)((int)__ptr + (int)puVar2) = 0;
      __stream = fopen(param_1,"rb");
      if (__stream == (FILE *)0x0) {
        puVar2 = &DAT_ffec0001;
      }
      else {
        puVar3 = (undefined1 *)fread(__ptr,1,(size_t)puVar2,__stream);
        if (puVar2 == puVar3) {
          iVar4 = json_tokener_new();
          if (iVar4 == 0) {
            puVar2 = (undefined1 *)0xffecfffd;
          }
          else {
            iVar6 = (int)puVar9 * 0xc;
            uVar5 = json_tokener_parse_ex(iVar4,__ptr,puVar2 + 1);
            iVar7 = *(int *)(iVar4 + 0x18);
            *(undefined4 *)(&DAT_0003e884 + iVar6) = uVar5;
            if (iVar7 == 0) {
              *(undefined4 *)(&DAT_0003e880 + iVar6) = param_2;
              (&DAT_0003e87c)[iVar6] = 1;
              puVar2 = (undefined1 *)0x0;
            }
            else {
              if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                 (iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar6)) {
                dlt_user_log_write_string(auStack_840,"CFG >> ");
                dlt_user_log_write_string(auStack_840,"cfg_priv_json_open_internal_handle");
                dlt_user_log_write_string(auStack_840,"- Invalid JSON format is found in file: ");
                dlt_user_log_write_string(auStack_840,param_1);
                dlt_user_log_write_finish(auStack_840);
              }
              puVar2 = (undefined1 *)0xffecfffc;
            }
            json_tokener_free(iVar4);
          }
        }
        else {
          puVar2 = &DAT_ffec0001;
        }
        fclose(__stream);
      }
      free(__ptr);
      if (puVar2 == (undefined1 *)0x0) {
        return puVar9;
      }
      return puVar2;
    }
    puVar2 = (undefined1 *)0xffecfffd;
  }
  return puVar2;
}



//==== FUN_0001011c @ 0001011c size=84

undefined4 FUN_0001011c(int param_1)

{
  if (param_1 - 1U < 0xf) {
    param_1 = param_1 * 0xc;
    if ((&DAT_0003e87c)[param_1] == '\x01') {
      json_object_put(*(undefined4 *)(&DAT_0003e884 + param_1));
      *(undefined4 *)(&DAT_0003e884 + param_1) = 0;
      (&DAT_0003e87c)[param_1] = 0;
      return 0;
    }
  }
  return 0xffecffff;
}



//==== FUN_00010170 @ 00010170 size=1052

undefined1 * FUN_00010170(int param_1,int param_2,undefined4 *param_3)

{
  size_t sVar1;
  int iVar2;
  undefined4 uVar3;
  long lVar4;
  undefined1 *puVar5;
  char *pcVar6;
  char *__ptr;
  char *__s2;
  char *local_840;
  size_t local_83c;
  undefined4 local_838 [519];
  
  if (((0xe < param_1 - 1U) || (param_1 = param_1 * 0xc, (&DAT_0003e87c)[param_1] != '\x01')) ||
     (*(int *)(&DAT_0003e880 + param_1) != 2)) {
    return (undefined1 *)0xffecffff;
  }
  if (param_3 == (undefined4 *)0x0 || param_2 == 0) {
    if (DAT_00040268 == (char *)0x0) {
      return (undefined1 *)0xffecffff;
    }
    if (*DAT_00040268 < '\x02') {
      return (undefined1 *)0xffecffff;
    }
    iVar2 = dlt_user_log_write_start(&DAT_00040260,local_838);
    if (iVar2 < 1) {
      return (undefined1 *)0xffecffff;
    }
    dlt_user_log_write_string(local_838,"CFG >> ");
    dlt_user_log_write_string(local_838,"persAdmCfgRctRead");
    dlt_user_log_write_string(local_838," - invalid input parameters");
    dlt_user_log_write_finish(local_838);
    return (undefined1 *)0xffecffff;
  }
  __ptr = (char *)0x0;
  local_83c = 0;
  local_838[0] = 0xffffffff;
  sVar1 = FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,&local_83c,local_838,0);
  if ((int)sVar1 < 1) {
    if (sVar1 == 0) {
      return (undefined1 *)0xffecfffb;
    }
    return (undefined1 *)(sVar1 & (int)sVar1 >> 0x1f);
  }
  local_840 = (char *)0x0;
  local_83c = sVar1;
  if (sVar1 < 0x401) {
    local_840 = (char *)local_838;
    local_83c = FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,&local_840,&local_83c,
                             0);
    if (local_83c != sVar1) {
      return &DAT_ffec0001;
    }
    __s2 = (char *)local_838;
  }
  else {
    __ptr = malloc(sVar1);
    if (__ptr == (char *)0x0) {
      return (undefined1 *)0xffecfffd;
    }
    local_840 = __ptr;
    local_83c = FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,&local_840,&local_83c,
                             0);
    if (local_83c != sVar1) {
      puVar5 = &DAT_ffec0001;
      goto LAB_00010300;
    }
    __s2 = __ptr;
  }
  pcVar6 = __s2 + local_83c;
  memset(param_3,0,0xd4);
  for (; __s2 < pcVar6; __s2 = __s2 + sVar1 + 1) {
    iVar2 = strcmp("policy",__s2);
    if (iVar2 == 0) {
      sVar1 = strlen(__s2);
      __s2 = __s2 + sVar1 + 1;
      uVar3 = FUN_0000f828(__s2);
      *param_3 = uVar3;
    }
    iVar2 = strcmp("storage",__s2);
    if (iVar2 == 0) {
      sVar1 = strlen(__s2);
      __s2 = __s2 + sVar1 + 1;
      iVar2 = FUN_0000f828(__s2);
      param_3[1] = iVar2;
      if (iVar2 == 2) {
        snprintf((char *)(param_3 + 0x15),0x40,"%s",__s2);
      }
    }
    iVar2 = strcmp("type",__s2);
    if (iVar2 == 0) {
      sVar1 = strlen(__s2);
      __s2 = __s2 + sVar1 + 1;
      uVar3 = FUN_0000f828(__s2);
      param_3[2] = uVar3;
    }
    iVar2 = strcmp("permission",__s2);
    if (iVar2 == 0) {
      sVar1 = strlen(__s2);
      __s2 = __s2 + sVar1 + 1;
      uVar3 = FUN_0000f828(__s2);
      param_3[3] = uVar3;
    }
    iVar2 = strcmp("max_size",__s2);
    if (iVar2 == 0) {
      sVar1 = strlen(__s2);
      __s2 = __s2 + sVar1 + 1;
      lVar4 = strtol(__s2,(char **)0x0,10);
      param_3[4] = lVar4;
    }
    iVar2 = strcmp("responsible",__s2);
    if (iVar2 == 0) {
      sVar1 = strlen(__s2);
      __s2 = __s2 + sVar1 + 1;
      snprintf((char *)(param_3 + 5),0x40,"%s",__s2);
    }
    iVar2 = strcmp("custom_name",__s2);
    if (iVar2 == 0) {
      sVar1 = strlen(__s2);
      __s2 = __s2 + sVar1 + 1;
      snprintf((char *)(param_3 + 0x15),0x40,"%s",__s2);
    }
    iVar2 = strcmp("customID",__s2);
    if (iVar2 == 0) {
      sVar1 = strlen(__s2);
      __s2 = __s2 + sVar1 + 1;
      snprintf((char *)(param_3 + 0x25),0x40,"%s",__s2);
    }
    sVar1 = strlen(__s2);
  }
  puVar5 = (undefined1 *)0x0;
LAB_00010300:
  if (__ptr == (char *)0x0) {
    return puVar5;
  }
  free(__ptr);
  return puVar5;
}



//==== FUN_00010590 @ 00010590 size=124

undefined4 FUN_00010590(int param_1)

{
  undefined4 uVar1;
  undefined4 local_10;
  undefined4 local_c [2];
  
  if (((param_1 - 1U < 0xf) && (param_1 = param_1 * 0xc, (&DAT_0003e87c)[param_1] == '\x01')) &&
     (*(int *)(&DAT_0003e880 + param_1) == 2)) {
    local_10 = 0;
    local_c[0] = 0xffffffff;
    uVar1 = FUN_0000f950(*(undefined4 *)(&DAT_0003e884 + param_1),"resources",&local_10,local_c,0);
  }
  else {
    uVar1 = 0xffecffff;
  }
  return uVar1;
}



//==== FUN_0001060c @ 0001060c size=276

undefined4 FUN_0001060c(int param_1,int param_2,int param_3)

{
  int iVar1;
  undefined4 uVar2;
  int local_82c;
  int local_828 [519];
  
  local_82c = 0;
  if (((param_1 - 1U < 0xf) && (param_1 = param_1 * 0xc, (&DAT_0003e87c)[param_1] == '\x01')) &&
     (*(int *)(&DAT_0003e880 + param_1) == 2)) {
    if ((param_2 != 0) && (0 < param_3)) {
      local_82c = param_3;
      local_828[0] = param_2;
      uVar2 = FUN_0000f950(*(undefined4 *)(&DAT_0003e884 + param_1),"resources",local_828,&local_82c
                           ,0);
      return uVar2;
    }
  }
  else {
    local_82c = -0x130001;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,local_828,2), 0 < iVar1)) {
    dlt_user_log_write_string(local_828,"CFG >> ");
    dlt_user_log_write_string(local_828,"persAdmCfgRctGetResourcesList");
    dlt_user_log_write_string(local_828," - invalid input parameters");
    dlt_user_log_write_finish(local_828);
  }
  return 0xffecffff;
}



//==== FUN_00010724 @ 00010724 size=224

undefined4 FUN_00010724(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  int local_824 [520];
  
  if (((param_1 - 1U < 0xf) && (param_1 = param_1 * 0xc, (&DAT_0003e87c)[param_1] == '\x01')) &&
     (local_824[0] = *(int *)(&DAT_0003e880 + param_1), local_824[0] == 0)) {
    local_824[1] = 0xffffffff;
    uVar2 = FUN_0000f87c(*(undefined4 *)(&DAT_0003e884 + param_1),local_824,local_824 + 1);
    return uVar2;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,local_824 + 1,2), 0 < iVar1)) {
    dlt_user_log_write_string(local_824 + 1,"CFG >> ");
    dlt_user_log_write_string(local_824 + 1,"persAdmCfgRulesGetSizeFoldersList");
    dlt_user_log_write_string(local_824 + 1," - invalid input parameters");
    dlt_user_log_write_finish(local_824 + 1);
  }
  return 0xffecffff;
}



//==== FUN_00010808 @ 00010808 size=252

undefined4 FUN_00010808(int param_1,int param_2,int param_3)

{
  int iVar1;
  undefined4 uVar2;
  int local_824;
  int local_820 [518];
  
  local_824 = 0;
  if (param_1 - 1U < 0xf) {
    param_1 = param_1 * 0xc;
    if (((&DAT_0003e87c)[param_1] == '\x01') && (*(int *)(&DAT_0003e880 + param_1) == 0)) {
      if ((param_2 != 0) && (0 < param_3)) {
        local_824 = param_3;
        local_820[0] = param_2;
        uVar2 = FUN_0000f87c(*(undefined4 *)(&DAT_0003e884 + param_1),local_820,&local_824);
        return uVar2;
      }
      goto LAB_00010854;
    }
  }
  local_824 = -0x130001;
LAB_00010854:
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,local_820,2), 0 < iVar1)) {
    dlt_user_log_write_string(local_820,"CFG >> ");
    dlt_user_log_write_string(local_820,"persAdmCfgRulesGetFoldersList");
    dlt_user_log_write_string(local_820," - invalid input parameters");
    dlt_user_log_write_finish(local_820);
  }
  return 0xffecffff;
}



//==== FUN_00010908 @ 00010908 size=388

undefined1 * FUN_00010908(int param_1,int param_2,undefined4 *param_3)

{
  int iVar1;
  void *__ptr;
  undefined4 uVar2;
  undefined1 *puVar3;
  undefined1 *local_83c;
  void *local_838 [519];
  
  if ((((param_1 - 1U < 0xf) && (param_1 = param_1 * 0xc, (&DAT_0003e87c)[param_1] == '\x01')) &&
      (local_83c = *(undefined1 **)(&DAT_0003e880 + param_1), local_83c == (undefined1 *)0x0)) &&
     ((param_2 != 0 && (param_3 != (undefined4 *)0x0)))) {
    local_838[0] = (void *)0xffffffff;
    puVar3 = (undefined1 *)
             FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,&local_83c,local_838,0);
    if (puVar3 == (undefined1 *)0x0) {
      puVar3 = (undefined1 *)0xffecfffb;
    }
    else if (0 < (int)puVar3) {
      __ptr = malloc((size_t)puVar3);
      if (__ptr != (void *)0x0) {
        local_83c = puVar3;
        local_838[0] = __ptr;
        local_83c = (undefined1 *)
                    FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,local_838,
                                 &local_83c,0);
        if (local_83c == puVar3) {
          uVar2 = FUN_0000f828(__ptr);
          *param_3 = uVar2;
          puVar3 = (undefined1 *)0x0;
        }
        else {
          puVar3 = &DAT_ffec0001;
        }
        free(__ptr);
        return puVar3;
      }
      puVar3 = (undefined1 *)0xffecfffd;
    }
  }
  else {
    if ((DAT_00040268 != (char *)0x0) &&
       (('\x01' < *DAT_00040268 &&
        (iVar1 = dlt_user_log_write_start(&DAT_00040260,local_838,2), 0 < iVar1)))) {
      dlt_user_log_write_string(local_838,"CFG >> ");
      dlt_user_log_write_string(local_838,"persAdmCfgRulesGetRuleForFolder");
      dlt_user_log_write_string(local_838," - invalid input parameters");
      dlt_user_log_write_finish(local_838);
    }
    puVar3 = (undefined1 *)0xffecffff;
  }
  return puVar3;
}



//==== FUN_00010c70 @ 00010c70 size=392

undefined1 * FUN_00010c70(int param_1,int param_2,undefined4 *param_3)

{
  int iVar1;
  void *__ptr;
  undefined4 uVar2;
  undefined1 *puVar3;
  undefined1 *local_83c;
  void *local_838 [519];
  
  if ((((param_1 - 1U < 0xf) && (param_1 = param_1 * 0xc, (&DAT_0003e87c)[param_1] == '\x01')) &&
      (*(int *)(&DAT_0003e880 + param_1) == 1)) &&
     ((param_2 != 0 && (param_3 != (undefined4 *)0x0)))) {
    local_83c = (undefined1 *)0x0;
    local_838[0] = (void *)0xffffffff;
    puVar3 = (undefined1 *)
             FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,&local_83c,local_838,0);
    if (puVar3 == (undefined1 *)0x0) {
      puVar3 = (undefined1 *)0xffecfffb;
    }
    else if (0 < (int)puVar3) {
      __ptr = malloc((size_t)puVar3);
      if (__ptr != (void *)0x0) {
        local_83c = puVar3;
        local_838[0] = __ptr;
        local_83c = (undefined1 *)
                    FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,local_838,
                                 &local_83c,0);
        if (local_83c == puVar3) {
          puVar3 = (undefined1 *)0x0;
          uVar2 = FUN_0000f828(__ptr);
          *param_3 = uVar2;
        }
        else {
          puVar3 = &DAT_ffec0001;
        }
        free(__ptr);
        return puVar3;
      }
      puVar3 = (undefined1 *)0xffecfffd;
    }
  }
  else {
    if ((DAT_00040268 != (char *)0x0) &&
       (('\x01' < *DAT_00040268 &&
        (iVar1 = dlt_user_log_write_start(&DAT_00040260,local_838,2), 0 < iVar1)))) {
      dlt_user_log_write_string(local_838,"CFG >> ");
      dlt_user_log_write_string(local_838,"persAdmCfgExcGetExceptionForResource");
      dlt_user_log_write_string(local_838," - invalid input parameters");
      dlt_user_log_write_finish(local_838);
    }
    puVar3 = (undefined1 *)0xffecffff;
  }
  return puVar3;
}



//==== FUN_00010dfc @ 00010dfc size=220

undefined4 FUN_00010dfc(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uStack_824;
  undefined4 auStack_820 [519];
  
  if (((param_1 - 1U < 0xf) && (param_1 = param_1 * 0xc, (&DAT_0003e87c)[param_1] == '\x01')) &&
     (*(int *)(&DAT_0003e880 + param_1) == 4)) {
    uStack_824 = 0;
    auStack_820[0] = 0xffffffff;
    uVar2 = FUN_0000f87c(*(undefined4 *)(&DAT_0003e884 + param_1),&uStack_824,auStack_820);
    return uVar2;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_820,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"CFG >> ");
    dlt_user_log_write_string(auStack_820,"persAdmCfgGroupContentGetSizeMembersList");
    dlt_user_log_write_string(auStack_820," - invalid input parameters");
    dlt_user_log_write_finish(auStack_820);
  }
  return 0xffecffff;
}



//==== FUN_00010edc @ 00010edc size=252

undefined4 FUN_00010edc(int param_1,int param_2,int param_3)

{
  int iVar1;
  undefined4 uVar2;
  int local_824;
  int local_820 [518];
  
  local_824 = 0;
  if (param_1 - 1U < 0xf) {
    param_1 = param_1 * 0xc;
    if (((&DAT_0003e87c)[param_1] == '\x01') && (*(int *)(&DAT_0003e880 + param_1) == 4)) {
      if ((param_2 != 0) && (0 < param_3)) {
        local_824 = param_3;
        local_820[0] = param_2;
        uVar2 = FUN_0000f87c(*(undefined4 *)(&DAT_0003e884 + param_1),local_820,&local_824);
        return uVar2;
      }
      goto LAB_00010f28;
    }
  }
  local_824 = -0x130001;
LAB_00010f28:
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,local_820,2), 0 < iVar1)) {
    dlt_user_log_write_string(local_820,"CFG >> ");
    dlt_user_log_write_string(local_820,"persAdmCfgGroupContentGetMembersList");
    dlt_user_log_write_string(local_820," - invalid input parameters");
    dlt_user_log_write_finish(local_820);
  }
  return 0xffecffff;
}



//==== FUN_00010fdc @ 00010fdc size=732

char * FUN_00010fdc(int param_1,int param_2,int param_3,int param_4)

{
  char *pcVar1;
  int iVar2;
  size_t sVar3;
  char *__s2;
  char *__s;
  char *pcVar4;
  char *pcVar5;
  char *local_848;
  char *local_844;
  undefined4 local_840 [519];
  
  if (((0xe < param_1 - 1U) || (param_1 = param_1 * 0xc, (&DAT_0003e87c)[param_1] != '\x01')) ||
     (*(int *)(&DAT_0003e880 + param_1) != 3)) {
    return (char *)0xffecffff;
  }
  if ((param_3 == 0 || param_2 == 0) || (param_4 < 1)) {
    if (DAT_00040268 == (char *)0x0) {
      return (char *)0xffecffff;
    }
    if (*DAT_00040268 < '\x02') {
      return (char *)0xffecffff;
    }
    iVar2 = dlt_user_log_write_start(&DAT_00040260,local_840,2);
    if (iVar2 < 1) {
      return (char *)0xffecffff;
    }
    dlt_user_log_write_string(local_840,"CFG >> ");
    dlt_user_log_write_string(local_840,"persAdmCfgReadDefaultData");
    dlt_user_log_write_string(local_840," - invalid input parameters");
    dlt_user_log_write_finish(local_840);
    return (char *)0xffecffff;
  }
  local_844 = (char *)0x0;
  local_840[0] = 0xffffffff;
  pcVar1 = (char *)FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,&local_844,
                                local_840,0);
  if ((int)pcVar1 < 1) {
    if (pcVar1 == (char *)0x0) {
      return (char *)0xffecfffb;
    }
    return pcVar1;
  }
  local_848 = (char *)0x0;
  local_844 = pcVar1;
  if (pcVar1 < (char *)0x401) {
    local_848 = (char *)local_840;
    local_844 = (char *)FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,&local_848,
                                     &local_844,0);
    if (local_844 != pcVar1) {
      return &DAT_ffec0001;
    }
    __s2 = (char *)local_840;
    pcVar5 = (char *)0x0;
  }
  else {
    __s2 = malloc((size_t)pcVar1);
    if (__s2 == (char *)0x0) {
      return (char *)0xffecfffd;
    }
    local_848 = __s2;
    local_844 = (char *)FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,&local_848,
                                     &local_844,0);
    if (local_844 != pcVar1) {
      pcVar1 = &DAT_ffec0001;
      goto LAB_0001117c;
    }
    pcVar5 = __s2;
  }
  pcVar4 = __s2 + (int)local_844;
  if (__s2 < pcVar4) {
    __s = (char *)0x0;
    pcVar1 = __s;
    do {
      iVar2 = strcmp("size",__s2);
      if (iVar2 == 0) {
        sVar3 = strlen(__s2);
        __s2 = __s2 + sVar3 + 1;
        pcVar1 = (char *)strtol(__s2,(char **)0x0,10);
      }
      iVar2 = strcmp("data",__s2);
      if (iVar2 == 0) {
        sVar3 = strlen(__s2);
        __s2 = __s2 + sVar3 + 1;
        __s = __s2;
      }
      sVar3 = strlen(__s2);
      __s2 = __s2 + sVar3 + 1;
    } while (__s2 < pcVar4);
    if (((int)pcVar1 <= param_4 && -1 < (int)pcVar1) && (__s != (char *)0x0)) {
      pcVar4 = __s + (int)pcVar1 * 2;
      for (; __s2 = pcVar5, __s < pcVar4; __s = __s + 2) {
        sscanf(__s,"%2x",param_3);
        param_3 = param_3 + 1;
      }
      goto LAB_0001117c;
    }
  }
  pcVar1 = (char *)0xffecffff;
  __s2 = pcVar5;
LAB_0001117c:
  if (__s2 == (char *)0x0) {
    return pcVar1;
  }
  free(__s2);
  return pcVar1;
}



//==== FUN_000112bc @ 000112bc size=760

undefined1 * FUN_000112bc(int param_1,int param_2,undefined1 *param_3)

{
  undefined1 *puVar1;
  int iVar2;
  uint uVar3;
  size_t sVar4;
  char *__s2;
  char *pcVar5;
  char *local_c3c;
  char acStack_c38 [1024];
  uint local_838 [518];
  
  __s2 = acStack_c38;
  memset(__s2,0,0x400);
  if ((((param_1 - 1U < 0xf) && (param_1 = param_1 * 0xc, (&DAT_0003e87c)[param_1] == '\x01')) &&
      (*(int *)(&DAT_0003e880 + param_1) == 5)) &&
     ((param_2 != 0 && (param_3 != (undefined1 *)0x0)))) {
    local_c3c = (char *)0x0;
    local_838[0] = 0xffffffff;
    uVar3 = FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,&local_c3c,local_838,0);
    if ((int)uVar3 < 1) {
      if (uVar3 == 0) {
        puVar1 = (undefined1 *)0xffecfffb;
      }
      else {
        puVar1 = (undefined1 *)(uVar3 & (int)uVar3 >> 0x1f);
      }
    }
    else if (uVar3 < 0x401) {
      local_c3c = __s2;
      local_838[0] = uVar3;
      local_838[0] = FUN_0000fd48(*(undefined4 *)(&DAT_0003e884 + param_1),param_2,&local_c3c,
                                  local_838,0);
      if (local_838[0] == uVar3) {
        pcVar5 = __s2 + local_838[0];
        memset(param_3,0,0x84);
        if (__s2 < pcVar5) {
          do {
            iVar2 = strcmp("userID",__s2);
            if (iVar2 == 0) {
              sVar4 = strlen(__s2);
              __s2 = __s2 + sVar4 + 1;
              snprintf(param_3 + 4,(size_t)(param_3 + 4),"%s",__s2);
              *param_3 = 1;
            }
            iVar2 = strcmp("user",__s2);
            if (iVar2 == 0) {
              sVar4 = strlen(__s2);
              __s2 = __s2 + sVar4 + 1;
              snprintf(param_3 + 0x44,(size_t)(param_3 + 0x44),"%s",__s2);
              param_3[2] = 1;
            }
            iVar2 = strcmp("groupID",__s2);
            if (iVar2 == 0) {
              sVar4 = strlen(__s2);
              __s2 = __s2 + sVar4 + 1;
              snprintf(param_3 + 0x24,(size_t)(param_3 + 0x24),"%s",__s2);
              param_3[1] = 1;
            }
            iVar2 = strcmp("group",__s2);
            if (iVar2 == 0) {
              sVar4 = strlen(__s2);
              __s2 = __s2 + sVar4 + 1;
              snprintf(param_3 + 100,(size_t)(param_3 + 100),"%s",__s2);
              param_3[3] = 1;
            }
            sVar4 = strlen(__s2);
            __s2 = __s2 + sVar4 + 1;
          } while (__s2 < pcVar5);
          return (undefined1 *)0x0;
        }
        puVar1 = (undefined1 *)0x0;
      }
      else {
        puVar1 = &DAT_ffec0001;
      }
    }
    else {
      puVar1 = (undefined1 *)0xffecfffd;
    }
  }
  else {
    if ((DAT_00040268 != (char *)0x0) &&
       (('\x02' < *DAT_00040268 &&
        (iVar2 = dlt_user_log_write_start(&DAT_00040260,local_838,3), 0 < iVar2)))) {
      dlt_user_log_write_string(local_838,"CFG >> ");
      dlt_user_log_write_string(local_838,"persAdmCfgGetOwnershipForApp");
      dlt_user_log_write_string(local_838," - invalid input parameters");
      dlt_user_log_write_finish(local_838);
    }
    puVar1 = (undefined1 *)0xffecffff;
  }
  return puVar1;
}



//==== FUN_000115b8 @ 000115b8 size=496

int FUN_000115b8(char *param_1,char *param_2,undefined4 param_3,char *param_4,size_t *param_5)

{
  int iVar1;
  int iVar2;
  size_t sVar3;
  size_t sVar4;
  int iVar5;
  char *__s;
  int iVar6;
  size_t __maxlen;
  char *__s_00;
  undefined4 auStack_40 [2];
  char acStack_38 [4];
  int local_34;
  undefined1 *local_30;
  undefined4 local_2c;
  
  local_2c = param_3;
  sVar3 = strlen(param_1);
  sVar4 = strlen(param_2);
  __maxlen = sVar3 + sVar4 + 2;
  iVar1 = -(sVar3 + sVar4 + 9 & 0xfffffff8);
  __s = acStack_38 + iVar1;
  *(undefined4 *)((int)auStack_40 + iVar1) = 0x2f;
  snprintf(__s,__maxlen,"%s%c",param_1);
  *(char **)((int)auStack_40 + iVar1) = "";
  snprintf(__s + sVar3 + 1,~sVar3 + __maxlen,param_2);
  local_34 = FUN_00015ef8(__s,6,0);
  if (0 < local_34) {
    iVar2 = -(local_34 + 8U & 0xfffffff8);
    __s_00 = acStack_38 + iVar2 + iVar1;
    iVar6 = 0;
    local_30 = (undefined1 *)((int)auStack_40 + iVar1);
    memset(__s_00,0,local_34 + 1);
    *(undefined4 *)((int)auStack_40 + iVar2 + iVar1) = 0;
    local_34 = FUN_00016100(__s,__s_00,local_34,6);
    if (0 < local_34) {
      sVar3 = *param_5;
      if ((int)sVar3 < 0) {
LAB_0001179c:
        *param_5 = sVar3;
      }
      else {
        if (*__s_00 != '\0') {
          sVar4 = sVar3;
          do {
            while (sVar4 == 0) {
              sVar3 = strlen(__s_00);
              __s_00 = __s_00 + sVar3 + 1;
              sVar3 = 0;
              if (*__s_00 == '\0') goto LAB_0001177c;
            }
            iVar5 = snprintf(param_4,sVar4,"%s",param_1);
            sVar3 = sVar4 - iVar5;
            param_4 = param_4 + iVar5;
            iVar6 = iVar6 + iVar5;
            if (0 < (int)sVar3) {
              *(undefined4 *)((int)auStack_40 + iVar2 + iVar1) = local_2c;
              iVar5 = snprintf(param_4,sVar3,param_2,__s_00);
              iVar5 = iVar5 + 1;
              iVar6 = iVar6 + iVar5;
              sVar3 = sVar3 - iVar5;
              param_4 = param_4 + iVar5;
            }
            sVar4 = strlen(__s_00);
            __s_00 = __s_00 + sVar4 + 1;
            if ((int)sVar3 < 0) goto LAB_0001179c;
            sVar4 = sVar3;
          } while (*__s_00 != '\0');
        }
LAB_0001177c:
        *param_5 = sVar3;
        local_34 = iVar6;
      }
    }
  }
  return local_34;
}



//==== FUN_000117a8 @ 000117a8 size=332

int FUN_000117a8(int param_1,int param_2,int param_3,int param_4,int param_5,int param_6)

{
  size_t __n;
  size_t sVar1;
  int iVar2;
  void *__dest;
  int iVar3;
  char *__s;
  int iVar4;
  char local_68 [68];
  
  if (param_2 == -1) {
    if (param_1 == 1) {
      snprintf(local_68,0x40,"/%s/","user");
    }
    else if ((param_1 == 0) || (param_1 == 2)) {
      local_68[0] = '/';
      local_68[1] = '\0';
    }
  }
  else if (param_3 == -1) {
    snprintf(local_68,0x40,"/%s/%d/","user",param_2);
  }
  else {
    snprintf(local_68,0x40,"/%s/%d/%s/%d/","user",param_2,"seat",param_3);
  }
  iVar4 = 0;
  __n = strlen(local_68);
  if (0 < param_6) {
    iVar3 = 0;
    do {
      while( true ) {
        __s = (char *)(param_4 + iVar3);
        sVar1 = strlen(__s);
        iVar2 = strncmp(__s,local_68,__n);
        sVar1 = sVar1 + 1;
        if (iVar2 != 0) break;
        __dest = (void *)(param_5 + iVar4);
        iVar4 = iVar4 + sVar1;
        memcpy(__dest,__s,sVar1);
        iVar3 = iVar3 + sVar1;
        if (param_6 <= iVar3) {
          return iVar4;
        }
      }
      iVar3 = iVar3 + sVar1;
    } while (iVar3 < param_6);
  }
  return iVar4;
}



//==== FUN_000118f4 @ 000118f4 size=764

undefined1 * FUN_000118f4(char *param_1,int param_2,uint param_3,char *param_4,size_t param_5)

{
  undefined1 *puVar1;
  int iVar2;
  int iVar3;
  undefined1 *puVar4;
  size_t __maxlen;
  char *pcVar5;
  size_t local_2c [2];
  
  if ((((param_1 == (char *)0x0) || (param_3 == 0 && param_2 == 0)) ||
      (param_4 == (char *)0x0 || param_5 == 0)) || (2 < param_3)) {
LAB_00011bd0:
    return &DAT_ffec0001;
  }
  if (param_3 == 0) {
    if ((int)param_5 < 1) {
      puVar1 = (undefined1 *)0x0;
      __maxlen = param_5;
    }
    else {
      puVar1 = (undefined1 *)snprintf(param_4,param_5,"%s",param_1);
      __maxlen = param_5 - (int)puVar1;
      pcVar5 = param_4 + (int)puVar1;
      if (0 < (int)__maxlen) {
        iVar2 = snprintf(pcVar5,__maxlen,gLocalWtPath,param_2,gLocalWt);
        iVar2 = iVar2 + 1;
        __maxlen = __maxlen - iVar2;
        puVar1 = puVar1 + iVar2;
        if (0 < (int)__maxlen) {
          iVar3 = snprintf(pcVar5 + iVar2,__maxlen,"%s",param_1);
          __maxlen = __maxlen - iVar3;
          puVar1 = puVar1 + iVar3;
          if (0 < (int)__maxlen) {
            iVar2 = snprintf(pcVar5 + iVar2 + iVar3,__maxlen,gLocalWtPath,param_2,gLocalCached);
            puVar1 = puVar1 + iVar2 + 1;
            __maxlen = __maxlen - (iVar2 + 1);
          }
        }
      }
    }
    if ((int)__maxlen < 0) goto LAB_00011bd0;
    goto LAB_00011b88;
  }
  if (param_3 != 1) {
    return (undefined1 *)0xffecffff;
  }
  local_2c[0] = param_5;
  if ((int)param_5 < 1) {
    puVar1 = (undefined1 *)0x0;
LAB_00011bc4:
    puVar4 = &DAT_ffec0001;
  }
  else {
    puVar1 = (undefined1 *)snprintf(param_4,param_5,"%s",param_1);
    local_2c[0] = local_2c[0] - (int)puVar1;
    pcVar5 = param_4 + (int)puVar1;
    if ((int)local_2c[0] < 1) goto LAB_00011bc4;
    iVar2 = snprintf(pcVar5,local_2c[0],gSharedPublicWtPath,gSharedWt);
    iVar2 = iVar2 + 1;
    local_2c[0] = local_2c[0] - iVar2;
    puVar1 = puVar1 + iVar2;
    pcVar5 = pcVar5 + iVar2;
    if ((int)local_2c[0] < 1) goto LAB_00011bc4;
    iVar2 = snprintf(pcVar5,local_2c[0],"%s",param_1);
    local_2c[0] = local_2c[0] - iVar2;
    puVar1 = puVar1 + iVar2;
    if ((int)local_2c[0] < 1) goto LAB_00011bc4;
    iVar3 = snprintf(pcVar5 + iVar2,local_2c[0],gSharedPublicWtPath,gSharedCached);
    iVar3 = iVar3 + 1;
    local_2c[0] = local_2c[0] - iVar3;
    puVar1 = puVar1 + iVar3;
    pcVar5 = pcVar5 + iVar2 + iVar3;
    if ((int)local_2c[0] < 1) goto LAB_00011bc4;
    puVar4 = (undefined1 *)FUN_000115b8(param_1,gSharedWtPathString,gSharedWt,pcVar5,local_2c);
    if (-1 < (int)puVar4) {
      puVar1 = puVar1 + (int)puVar4;
      pcVar5 = pcVar5 + (int)puVar4;
    }
    if ((0 < (int)local_2c[0]) &&
       (puVar4 = (undefined1 *)
                 FUN_000115b8(param_1,gSharedWtPathString,gSharedCached,pcVar5,local_2c),
       -1 < (int)puVar4)) {
      puVar1 = puVar1 + (int)puVar4;
    }
  }
  if ((int)local_2c[0] < 0) {
    puVar1 = puVar4;
  }
LAB_00011b88:
  if (-1 < (int)puVar1) {
    if (0 < (int)(param_5 - (int)puVar1)) {
      param_4[(int)puVar1] = '\0';
      return puVar1 + 1;
    }
    puVar1 = (undefined1 *)0xffecfffe;
  }
  return puVar1;
}



//==== FUN_00011bf0 @ 00011bf0 size=1104

undefined1 * FUN_00011bf0(undefined4 param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  int iVar2;
  undefined1 *puVar3;
  size_t sVar4;
  void *__ptr;
  void *__ptr_00;
  size_t sVar5;
  int iVar6;
  int iVar7;
  char *pcVar8;
  undefined1 *puVar9;
  char *__s;
  int iVar10;
  bool bVar11;
  undefined1 *puVar12;
  bool bVar13;
  char *local_848;
  char *local_844;
  undefined1 auStack_840 [2076];
  
  if (param_2 == 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"DB >> ");
      dlt_user_log_write_string(auStack_840,"persadmin_delete_keys_by_filter -");
      dlt_user_log_write_string(auStack_840,"invalid input parameters");
      dlt_user_log_write_finish(auStack_840);
    }
    return (undefined1 *)0xffecffff;
  }
  iVar2 = FUN_000144bc(param_2,0);
  if (iVar2 < 0) {
    if (DAT_00040268 == (char *)0x0) {
      return (undefined1 *)0x0;
    }
    if (('\x02' < *DAT_00040268) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,3), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"DB >> ");
      dlt_user_log_write_string(auStack_840,"persadmin_delete_keys_by_filter - WARNING - ");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"not found");
      dlt_user_log_write_finish(auStack_840);
    }
    return (undefined1 *)0x0;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_840,"DB >> ");
    dlt_user_log_write_string(auStack_840,"persadmin_delete_keys_by_filter -");
    dlt_user_log_write_int(auStack_840,param_3);
    dlt_user_log_write_int(auStack_840,param_4);
    dlt_user_log_write_string(auStack_840,param_2);
    dlt_user_log_write_finish(auStack_840);
  }
  puVar3 = (undefined1 *)persComDbOpen(param_2,1);
  if ((int)puVar3 < 0) {
    __ptr_00 = (void *)0x0;
    bVar13 = false;
    puVar9 = puVar3;
  }
  else {
    sVar4 = persComDbGetSizeKeysList();
    bVar13 = sVar4 == 0;
    if (0 < (int)sVar4) {
      __ptr = malloc(sVar4);
      __ptr_00 = malloc(sVar4);
      bVar1 = __ptr_00 != (void *)0x0 && __ptr != (void *)0x0;
      if (__ptr_00 != (void *)0x0 && __ptr != (void *)0x0) {
        sVar5 = persComDbGetKeysList(puVar3,__ptr,sVar4);
        if (sVar4 != sVar5) {
          bVar13 = false;
          puVar9 = &DAT_ffec0001;
          goto LAB_00011ca0;
        }
        iVar2 = FUN_000117a8(param_1,param_3,param_4,__ptr,__ptr_00,sVar4);
        if (iVar2 < 1) {
          bVar13 = true;
          puVar12 = (undefined1 *)0x0;
        }
        else {
          puVar12 = (undefined1 *)0x0;
          iVar10 = 0;
          local_848 = "FAILED";
          local_844 = "OK";
          do {
            __s = (char *)((int)__ptr_00 + iVar10);
            iVar6 = persComDbGetKeySize(puVar3,__s);
            bVar11 = bVar1;
            if (iVar6 < 1) {
LAB_00011ff8:
              bVar13 = true;
            }
            else {
              iVar7 = persComDbDeleteKey(puVar3,__s);
              if (iVar7 < 0) {
                bVar13 = false;
                if (DAT_00040268 == (char *)0x0) break;
                if (*DAT_00040268 < '\x02') {
                  bVar13 = false;
                  puVar9 = &DAT_ffec0001;
                  goto LAB_00011de4;
                }
                bVar13 = false;
                bVar11 = bVar13;
              }
              else {
                puVar12 = puVar12 + iVar6;
                if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) goto LAB_00011ff8;
                bVar13 = true;
              }
              iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
              if (0 < iVar6) {
                dlt_user_log_write_string(auStack_840,"DB >> ");
                dlt_user_log_write_string
                          (auStack_840,"persadmin_priv_delete_keys_by_filter - persComDbDeleteKey");
                dlt_user_log_write_string(auStack_840,__s);
                pcVar8 = local_848;
                if (-1 < iVar7) {
                  pcVar8 = local_844;
                }
                dlt_user_log_write_string(auStack_840,pcVar8);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            sVar4 = strlen(__s);
            iVar10 = iVar10 + 1 + sVar4;
            if (iVar2 <= iVar10) {
              bVar11 = false;
            }
          } while (bVar11);
        }
        puVar9 = &DAT_ffec0001;
      }
      else {
        puVar9 = (undefined1 *)0xffecfffd;
        bVar13 = bVar1;
LAB_00011ca0:
        if (__ptr == (void *)0x0) goto LAB_00011cac;
        puVar12 = (undefined1 *)0x0;
      }
LAB_00011de4:
      free(__ptr);
      goto LAB_00011cb0;
    }
    __ptr_00 = (void *)0x0;
    puVar9 = &DAT_ffec0001;
  }
LAB_00011cac:
  puVar12 = (undefined1 *)0x0;
LAB_00011cb0:
  if (__ptr_00 != (void *)0x0) {
    free(__ptr_00);
  }
  if (-1 < (int)puVar3) {
    persComDbClose(puVar3);
  }
  if (bVar13) {
    puVar9 = puVar12;
  }
  return puVar9;
}



//==== FUN_00012040 @ 00012040 size=1244

undefined1 *
FUN_00012040(uint param_1,int param_2,int param_3,undefined4 param_4,undefined4 param_5)

{
  int iVar1;
  undefined1 *puVar2;
  size_t sVar3;
  void *__ptr;
  size_t sVar4;
  undefined1 *puVar5;
  int iVar6;
  int iVar7;
  char *pcVar8;
  undefined4 uVar9;
  char *__s;
  int iVar10;
  bool bVar11;
  undefined1 *puVar12;
  bool bVar13;
  undefined1 *local_485c;
  void *local_4854;
  undefined1 *local_484c;
  char *local_4848;
  char *local_4844;
  undefined1 auStack_4840 [2072];
  undefined1 auStack_4028 [16388];
  
  if ((param_2 == 0 || param_3 == 0) || (3 < param_1)) {
    if ((DAT_00040268 != (char *)0x0) &&
       (('\x01' < *DAT_00040268 &&
        (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,2), 0 < iVar1)))) {
      dlt_user_log_write_string(auStack_4028,"DB >> ");
      dlt_user_log_write_string(auStack_4028,"persadmin_copy_keys_by_filter -");
      dlt_user_log_write_string(auStack_4028,"invalid input parameters");
      dlt_user_log_write_finish(auStack_4028);
    }
    return (undefined1 *)0xffecffff;
  }
  if ((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) {
    iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_4028,"DB >> ");
      dlt_user_log_write_string(auStack_4028,"persadmin_copy_keys_by_filter -");
      dlt_user_log_write_int(auStack_4028,param_4);
      dlt_user_log_write_int(auStack_4028,param_5);
      dlt_user_log_write_string(auStack_4028,"from");
      dlt_user_log_write_string(auStack_4028,&DAT_0002f828);
      dlt_user_log_write_string(auStack_4028,param_3);
      dlt_user_log_write_string(auStack_4028,&DAT_0002f82c);
      dlt_user_log_write_string(auStack_4028,&DAT_0002e594);
      dlt_user_log_write_string(auStack_4028,&DAT_0002f828);
      dlt_user_log_write_string(auStack_4028,param_2);
      dlt_user_log_write_string(auStack_4028,&DAT_0002f82c);
      dlt_user_log_write_finish(auStack_4028);
    }
  }
  iVar1 = FUN_000144bc(param_3,0);
  if (iVar1 < 0) {
    return (undefined1 *)0x0;
  }
  puVar2 = (undefined1 *)persComDbOpen(param_3,0);
  if ((int)puVar2 < 0) {
    __ptr = (void *)0x0;
    local_4854 = (void *)0x0;
    bVar13 = false;
    puVar5 = puVar2;
LAB_00012104:
    local_485c = (undefined1 *)0xffffffff;
LAB_0001210c:
    puVar12 = puVar5;
    if (local_4854 == (void *)0x0) goto LAB_00012118;
  }
  else {
    sVar3 = persComDbGetSizeKeysList();
    bVar13 = sVar3 == 0;
    if ((int)sVar3 < 1) {
      __ptr = (void *)0x0;
      local_4854 = (void *)0x0;
      puVar5 = &DAT_ffec0001;
      goto LAB_00012104;
    }
    local_4854 = malloc(sVar3);
    __ptr = malloc(sVar3);
    if (__ptr == (void *)0x0 || local_4854 == (void *)0x0) {
      bVar13 = false;
      puVar5 = (undefined1 *)0xffecfffd;
      goto LAB_00012104;
    }
    sVar4 = persComDbGetKeysList(puVar2,local_4854,sVar3);
    if (sVar3 != sVar4) {
      bVar13 = false;
      puVar5 = &DAT_ffec0001;
      goto LAB_00012104;
    }
    puVar5 = (undefined1 *)persComDbOpen(param_2,1);
    local_485c = puVar5;
    if ((int)puVar5 < 0) {
      bVar13 = false;
      goto LAB_0001210c;
    }
    iVar1 = FUN_000117a8(param_1,param_4,param_5,local_4854,__ptr,sVar3);
    if (iVar1 < 1) {
      bVar13 = true;
      puVar12 = &DAT_ffec0001;
    }
    else {
      local_4848 = "OK";
      iVar10 = 0;
      local_484c = &DAT_ffec0001;
      local_4844 = "FAILED";
      bVar13 = true;
      do {
        __s = (char *)((int)__ptr + iVar10);
        iVar6 = persComDbReadKey(puVar2,__s,auStack_4028,0x4000);
        if (-1 < iVar6) {
          puVar12 = (undefined1 *)persComDbWriteKey(puVar5,__s,auStack_4028,iVar6);
          if ((int)puVar12 < 0) {
            if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) {
              bVar13 = false;
              goto LAB_00012210;
            }
            bVar13 = false;
            uVar9 = 2;
            local_484c = puVar12;
          }
          else {
            if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) goto LAB_00012494;
            uVar9 = 6;
          }
          iVar7 = dlt_user_log_write_start(&DAT_00040260,auStack_4840,uVar9);
          if (0 < iVar7) {
            dlt_user_log_write_string(auStack_4840,"DB >> ");
            dlt_user_log_write_string
                      (auStack_4840,"persadmin_priv_copy_keys_by_filter - persComDbWriteKey");
            dlt_user_log_write_string(auStack_4840,__s);
            dlt_user_log_write_string(auStack_4840,"size = ");
            dlt_user_log_write_int(auStack_4840,iVar6);
            pcVar8 = local_4848;
            if ((int)puVar12 < 0) {
              pcVar8 = local_4844;
            }
            dlt_user_log_write_string(auStack_4840,pcVar8);
            dlt_user_log_write_finish(auStack_4840);
          }
        }
LAB_00012494:
        sVar3 = strlen(__s);
        iVar10 = iVar10 + 1 + sVar3;
        if (iVar10 < iVar1) {
          bVar11 = bVar13;
        }
        else {
          bVar11 = false;
        }
      } while (bVar11);
      puVar12 = local_484c;
    }
  }
LAB_00012210:
  free(local_4854);
LAB_00012118:
  if (__ptr != (void *)0x0) {
    free(__ptr);
  }
  if (-1 < (int)puVar2) {
    persComDbClose(puVar2);
  }
  if (-1 < (int)local_485c) {
    persComDbClose(local_485c);
  }
  if (bVar13) {
    puVar12 = (undefined1 *)0x0;
  }
  return puVar12;
}



//==== FUN_0001251c @ 0001251c size=452

undefined1 * FUN_0001251c(int param_1,char *param_2)

{
  size_t sVar1;
  undefined1 *puVar2;
  undefined1 *puVar3;
  int iVar4;
  char *pcVar5;
  char *__s;
  char acStack_120 [260];
  
  memset(acStack_120,0,0x100);
  sVar1 = strlen(param_2);
  if (param_2[sVar1] == '/') {
    pcVar5 = "%s";
  }
  else {
    pcVar5 = "%s/";
  }
  snprintf(acStack_120,0x100,pcVar5,param_2);
  FUN_0001486c("/tmp/PAS/export");
  if (param_1 == 2) {
    sVar1 = FUN_0000e9b4("");
    if ((int)sVar1 < 1) {
      puVar2 = (undefined1 *)0x0;
      if (sVar1 != 0) {
        puVar2 = &DAT_ffec0001;
      }
    }
    else {
      pcVar5 = malloc(sVar1);
      if (pcVar5 == (char *)0x0) {
        puVar2 = (undefined1 *)0xffecfffd;
      }
      else {
        iVar4 = FUN_0000e834("",pcVar5,sVar1);
        if (iVar4 < 0) {
          puVar2 = &DAT_ffec0001;
        }
        else {
          puVar2 = (undefined1 *)0x0;
          if (*pcVar5 != '\0') {
            puVar3 = (undefined1 *)0x0;
            __s = pcVar5;
            do {
              sVar1 = strlen(__s);
              FUN_00014e9c("/tmp/PAS/export/backup.tar.gz");
              iVar4 = FUN_0000bd08(2,"/tmp/PAS/export/backup.tar.gz",__s,0xffffffff,0xffffffff);
              puVar3 = puVar3 + iVar4;
              if ((-1 < iVar4) &&
                 (puVar2 = (undefined1 *)FUN_0000f22c("/tmp/PAS/export/backup.tar.gz",acStack_120),
                 (int)puVar2 < 0)) goto LAB_000126a8;
              __s = __s + sVar1 + 1;
            } while ((*__s != '\0') && (-1 < (int)puVar3));
            puVar2 = puVar3;
          }
        }
LAB_000126a8:
        free(pcVar5);
      }
    }
  }
  else {
    puVar2 = (undefined1 *)
             FUN_0000bd08(param_1,"/tmp/PAS/export/backup.tar.gz","",0xffffffff,0xffffffff);
    if ((-1 < (int)puVar2) &&
       (puVar3 = (undefined1 *)FUN_0000f22c("/tmp/PAS/export/backup.tar.gz",acStack_120),
       (int)puVar3 < 0)) {
      puVar2 = puVar3;
    }
  }
  FUN_00014bb0("/tmp/PAS/export");
  return puVar2;
}



//==== FUN_000126e0 @ 000126e0 size=1164

undefined1 * FUN_000126e0(uint param_1,char *param_2)

{
  size_t sVar1;
  undefined1 *__size;
  int iVar2;
  uint uVar3;
  int iVar4;
  char *pcVar5;
  char *param3;
  char acStack_930 [256];
  undefined1 auStack_830 [2072];
  
  memset(acStack_930,0,0x100);
  sVar1 = strlen(param_2);
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"->persadmin_data_folder_import : type = ");
    dlt_user_log_write_int(auStack_830,param_1);
    dlt_user_log_write_string(auStack_830," , src_folder = ");
    dlt_user_log_write_string(auStack_830,param_2);
    dlt_user_log_write_finish(auStack_830);
  }
  if (param_2[sVar1] == '/') {
    pcVar5 = "%s";
  }
  else {
    pcVar5 = "%s/";
  }
  snprintf(acStack_930,0x100,pcVar5,param_2);
  __size = (undefined1 *)FUN_0001486c("/tmp/PAS/import");
  if ((int)__size < 0) goto LAB_00012a18;
  iVar2 = FUN_0000ea48("/tmp/PAS/import/backup.tar.gz",acStack_930);
  snprintf(&DAT_0003e93c,0x200,"persadmin_compress(<%s>, <%s>) returned <%d>",
           "/tmp/PAS/import/backup.tar.gz",acStack_930,iVar2);
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar4)) {
    dlt_user_log_write_string(auStack_830,">>IMPORT");
    dlt_user_log_write_string(auStack_830,"persadmin_data_folder_import");
    dlt_user_log_write_string(auStack_830,&DAT_0003e93c);
    dlt_user_log_write_finish(auStack_830);
  }
  if (-1 < iVar2) {
    if (param_1 < 2) {
      pcVar5 = "All";
      if (param_1 != 0) {
        pcVar5 = "User";
      }
      snprintf(&DAT_0003e93c,0x200,"persadmin_data_backup_recovery(%s)...",pcVar5);
      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,">>IMPORT");
        dlt_user_log_write_string(auStack_830,"persadmin_data_folder_import");
        dlt_user_log_write_string(auStack_830,&DAT_0003e93c);
        dlt_user_log_write_finish(auStack_830);
      }
      __size = (undefined1 *)
               FUN_0001c2cc(param_1,"/tmp/PAS/import/backup.tar.gz","",0xffffffff,0xffffffff);
      pcVar5 = "All";
      if (param_1 != 0) {
        pcVar5 = "User";
      }
      snprintf(&DAT_0003e93c,0x200,"persadmin_data_backup_recovery(%s)...returned <%ld>",pcVar5,
               (long)__size);
      goto LAB_00012a18;
    }
    if (param_1 == 2) {
      __size = (undefined1 *)FUN_0000e9b4(acStack_930);
      if (0 < (int)__size) {
        pcVar5 = malloc((size_t)__size);
        if (pcVar5 == (char *)0x0) {
          __size = (undefined1 *)0xffecfffd;
        }
        else {
          uVar3 = FUN_0000e834(acStack_930,pcVar5,__size);
          __size = (undefined1 *)(uVar3 & (int)uVar3 >> 0x1f);
          if (__size == (undefined1 *)0x0) {
            iVar2 = 0;
            param3 = pcVar5;
            while (*param3 != '\0') {
              if (iVar2 < 0) {
                __size = (undefined1 *)0x0;
                goto LAB_00012b48;
              }
              snprintf(&DAT_0003e93c,0x200,"persadmin_data_backup_recovery(%s)...",param3);
              if ((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) {
                iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4);
                if (0 < iVar2) {
                  dlt_user_log_write_string(auStack_830,">>IMPORT");
                  dlt_user_log_write_string(auStack_830,"pas_import_type_application");
                  dlt_user_log_write_string(auStack_830,&DAT_0003e93c);
                  dlt_user_log_write_finish(auStack_830);
                }
              }
              iVar2 = FUN_0001c2cc(2,"/tmp/PAS/import/backup.tar.gz",param3,0xffffffff,0xffffffff);
              sVar1 = strlen(param3);
              __size = __size + iVar2;
              param3 = param3 + sVar1 + 1;
              snprintf(&DAT_0003e93c,0x200,"persadmin_data_backup_recovery(%s)...returned <%d>",
                       param3,iVar2);
              if ((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) {
                iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4);
                if (0 < iVar4) {
                  dlt_user_log_write_string(auStack_830,">>IMPORT");
                  dlt_user_log_write_string(auStack_830,"pas_import_type_application");
                  dlt_user_log_write_string(auStack_830,&DAT_0003e93c);
                  dlt_user_log_write_finish(auStack_830);
                }
              }
            }
            if (iVar2 < 0) {
              __size = (undefined1 *)0x0;
            }
          }
LAB_00012b48:
          free(pcVar5);
        }
      }
      goto LAB_00012a18;
    }
  }
  __size = &DAT_ffec0001;
LAB_00012a18:
  FUN_00014bb0("/tmp/PAS/import");
  return __size;
}



//==== FUN_00012b80 @ 00012b80 size=76

void FUN_00012b80(void)

{
  int iVar1;
  undefined1 auStack_820 [2076];
  
  iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_820,4);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"Triggered systemd WDOG");
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== FUN_00012bcc @ 00012bcc size=64

undefined4 FUN_00012bcc(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  sd_notify(0,"WATCHDOG=1",param_3,param_4,param_4);
  if ((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) {
    FUN_00012b80();
  }
  return 1;
}



//==== FUN_00012c0c @ 00012c0c size=1124

void FUN_00012c0c(void)

{
  int iVar1;
  undefined4 uVar2;
  char *__nptr;
  ulong uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 extraout_r1;
  int local_83c;
  undefined1 auStack_838 [2072];
  
  local_83c = 0;
  g_type_init();
  iVar1 = g_dbus_address_get_for_bus_sync(1,0,&local_83c);
  if (iVar1 == 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_838,"Failed to get bus address. Error :");
      dlt_user_log_write_string(auStack_838,*(undefined4 *)(local_83c + 8));
      dlt_user_log_write_finish(auStack_838);
    }
    g_error_free(local_83c);
    goto LAB_00012e0c;
  }
  DAT_0003eb58 = g_dbus_connection_new_for_address_sync(iVar1,9,0,0,&local_83c);
  if (DAT_0003eb58 == 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_838,"Failed to obtain a DBus connection. Error :");
      dlt_user_log_write_string(auStack_838,*(undefined4 *)(local_83c + 8));
      dlt_user_log_write_finish(auStack_838);
    }
    g_error_free(local_83c);
    goto LAB_00012e0c;
  }
  uVar2 = g_bus_watch_name(1,"org.genivi.persistence.admin",0,0,&LAB_00012b70,0,0);
  __nptr = getenv("WATCHDOG_USEC");
  if (__nptr == (char *)0x0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_838,"Using default watchdog re-trigger rate :");
      dlt_user_log_write_uint64(auStack_838,extraout_r1,5000,0);
      dlt_user_log_write_string(auStack_838,&DAT_0002fac8);
      dlt_user_log_write_finish(auStack_838);
    }
LAB_00012ec4:
    iVar4 = 5000;
  }
  else {
    uVar3 = strtoul(__nptr,(char **)0x0,10);
    if (uVar3 < 1000000) {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_838,"Error: Invalid WDOG config: WATCHDOG_USEC:");
        dlt_user_log_write_string(auStack_838,__nptr);
        dlt_user_log_write_string(auStack_838,".Using default watchdog re-trigger rate :");
        dlt_user_log_write_uint32(auStack_838,5000);
        dlt_user_log_write_string(auStack_838,&DAT_0002fb24);
        dlt_user_log_write_finish(auStack_838);
      }
      goto LAB_00012ec4;
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_838,"WDOG retrigger rate [ms]:");
      uVar5 = FUN_0002d6c8(uVar3 >> 1,0,1000,0);
      dlt_user_log_write_uint32(auStack_838,uVar5);
      dlt_user_log_write_finish(auStack_838);
    }
    iVar4 = FUN_0002d6c8(uVar3 >> 1,0,1000000,0);
    iVar4 = iVar4 * 1000;
  }
  g_timeout_add(iVar4,FUN_00012bcc,0);
  iVar4 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003eb40);
  if (iVar4 == 0) {
    DAT_0003eb3c = g_main_loop_new();
    if (DAT_0003eb3c != 0) {
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003eb40);
      goto LAB_00012d8c;
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_838,"Failed to create main loop.");
      dlt_user_log_write_finish(auStack_838);
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003eb40);
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_838,"Failed to lock DBus connection initialization mutex.");
      dlt_user_log_write_finish(auStack_838);
    }
LAB_00012d8c:
    g_main_loop_run(DAT_0003eb3c);
  }
  g_bus_unwatch_name(uVar2);
LAB_00012e0c:
  if (DAT_0003eb3c != 0) {
    g_main_loop_unref();
  }
  if (DAT_0003eb58 != 0) {
    g_object_unref();
  }
  if (iVar1 != 0) {
    g_free(iVar1);
  }
  return;
}



//==== FUN_00013074 @ 00013074 size=160

void FUN_00013074(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003eb40);
  if (iVar1 == 0) {
    if (DAT_0003eb3c != 0) {
      g_main_loop_quit();
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003eb40);
    return;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_820,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"Failed to lock DBus connection initialization mutex.");
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== FUN_00013118 @ 00013118 size=348

undefined1 * FUN_00013118(char *param_1,char *param_2)

{
  int iVar1;
  int *piVar2;
  char *pcVar3;
  stat sStack_880;
  undefined1 auStack_828 [2072];
  
  iVar1 = __lxstat(3,param_1,&sStack_880);
  if (iVar1 == 0) {
    if (((sStack_880.st_mode & 0xf000) == 0xa000) ||
       (iVar1 = chmod(param_2,sStack_880.st_mode), -1 < iVar1)) {
      iVar1 = lchown(param_2,sStack_880.st_uid,sStack_880.st_gid);
      if (-1 < iVar1) {
        return (undefined1 *)0x0;
      }
      piVar2 = __errno_location();
      pcVar3 = strerror(*piVar2);
      snprintf((char *)&DAT_0003eb5c,0x200,": lchown(<%s>, %d, %d) errno=<%s>",param_2,
               sStack_880.st_uid,sStack_880.st_gid,pcVar3);
    }
    else {
      piVar2 = __errno_location();
      pcVar3 = strerror(*piVar2);
      snprintf((char *)&DAT_0003eb5c,0x200,": chmod(<%s>, %o) errno=<%s>",param_2,sStack_880.st_mode
               ,pcVar3);
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"FILE >> ");
      dlt_user_log_write_string(auStack_828,"persadmin_priv_duplicate_access_rights");
      dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_00013274 @ 00013274 size=976

/* WARNING: Type propagation algorithm not settling */

undefined1 * FUN_00013274(char *param_1,int param_2,int param_3)

{
  bool bVar1;
  __off_t _Var2;
  DIR *__dirp;
  dirent *pdVar3;
  size_t sVar4;
  int iVar5;
  int *piVar6;
  char *pcVar7;
  bool bVar8;
  char cVar9;
  int iVar10;
  undefined1 *puVar11;
  stat sStack_898;
  undefined1 auStack_840 [2076];
  
  if (param_3 < 0xc) {
    if (param_1[param_2 + -1] != '/') {
      param_1[param_2] = '/';
      param_2 = param_2 + 1;
      param_1[param_2] = '\0';
    }
    __dirp = opendir(param_1);
    if (__dirp != (DIR *)0x0) {
      pdVar3 = readdir(__dirp);
      if (pdVar3 == (dirent *)0x0) {
        closedir(__dirp);
        return (undefined1 *)0x0;
      }
      puVar11 = (undefined1 *)0x0;
      do {
        if (pdVar3->d_name[0] == '.') {
          cVar9 = pdVar3->d_name[1];
          if (cVar9 == '.') {
            cVar9 = pdVar3->d_name[2];
          }
          if (cVar9 != '\0') goto LAB_000132ec;
LAB_000133b8:
          bVar1 = true;
        }
        else {
LAB_000132ec:
          sVar4 = strlen(pdVar3->d_name);
          iVar10 = param_2 + sVar4;
          if (0xff < iVar10) {
            pcVar7 = ": path too long (%s)";
LAB_000134a8:
            snprintf((char *)&DAT_0003eb5c,0x200,pcVar7,param_1);
            goto joined_r0x000134bc;
          }
          memcpy(param_1 + param_2,pdVar3->d_name,sVar4 + 1);
          iVar5 = __lxstat(3,param_1,&sStack_898);
          _Var2 = sStack_898.st_size;
          if (iVar5 < 0) goto LAB_000133b8;
          if ((sStack_898.st_mode & 0xf000) == 0x4000) {
            iVar5 = FUN_00013274(param_1,iVar10,param_3 + 1);
            if (iVar5 < 0) {
              pcVar7 = ": persadmin_delete_subfolders(%s) failed";
              goto LAB_000134a8;
            }
            bVar1 = false;
            param_1[iVar10] = '\0';
            puVar11 = puVar11 + iVar5;
            iVar10 = remove(param_1);
            if (iVar10 == 0) goto LAB_000133b8;
            piVar6 = __errno_location();
            pcVar7 = strerror(*piVar6);
            snprintf((char *)&DAT_0003eb5c,0x200,": remove(%s) errno=<%s>",param_1,pcVar7);
            if (DAT_00040268 != (char *)0x0) {
              if (*DAT_00040268 < '\x02') goto LAB_000133c0;
              iVar10 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
              if (iVar10 < 1) goto LAB_0001351c;
              goto LAB_000134e8;
            }
          }
          else {
            if ((sStack_898.st_mode & 0xd000) == 0x8000) {
              iVar10 = remove(param_1);
              if (iVar10 == 0) {
                puVar11 = puVar11 + _Var2;
                bVar1 = true;
                goto LAB_000133c0;
              }
              piVar6 = __errno_location();
              pcVar7 = strerror(*piVar6);
              snprintf((char *)&DAT_0003eb5c,0x200,": remove(%s) errno=<%s>",param_1,pcVar7);
            }
            else {
              snprintf((char *)&DAT_0003eb5c,0x200,": unexpected mode for <%s> st_mode=0x%X",param_1
                       ,sStack_898.st_mode);
            }
joined_r0x000134bc:
            bVar1 = false;
            if (DAT_00040268 == (char *)0x0) goto LAB_000133c0;
            if (('\x01' < *DAT_00040268) &&
               (iVar10 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar10)) {
LAB_000134e8:
              dlt_user_log_write_string(auStack_840,"FILE >> ");
              dlt_user_log_write_string(auStack_840,"persadmin_delete_subfolders");
              dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
              dlt_user_log_write_finish(auStack_840);
            }
          }
LAB_0001351c:
          bVar1 = false;
        }
LAB_000133c0:
        pdVar3 = readdir(__dirp);
        bVar8 = bVar1;
        if (pdVar3 == (dirent *)0x0) {
          bVar8 = false;
        }
      } while (bVar8);
      closedir(__dirp);
      if (bVar1) {
        return puVar11;
      }
      goto LAB_00013484;
    }
    piVar6 = __errno_location();
    pcVar7 = strerror(*piVar6);
    snprintf((char *)&DAT_0003eb5c,0x200,": opendir(%s) errno=<%s>",param_1,pcVar7);
  }
  else {
    snprintf((char *)&DAT_0003eb5c,0x200,"(%s) too deep hierarchy",param_1);
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar10 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar10)) {
    dlt_user_log_write_string(auStack_840,"FILE >> ");
    dlt_user_log_write_string(auStack_840,"persadmin_delete_subfolders");
    dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_840);
  }
LAB_00013484:
  return &DAT_ffec0001;
}



//==== FUN_00013648 @ 00013648 size=204

bool FUN_00013648(uint *param_1,undefined4 param_2)

{
  switch(param_2) {
  case 0:
    return (*param_1 & 0xf000) == 0x4000 || (*param_1 & 0xd000) == 0x8000;
  case 1:
    return (*param_1 & 0xd000) == 0x8000;
  case 2:
    return (*param_1 & 0xf000) == 0x8000;
  case 3:
    return (*param_1 & 0xf000) == 0xa000;
  case 4:
    return (*param_1 & 0xf000) == 0x8000 || (*param_1 & 0xf000) == 0x4000;
  case 5:
    return (*param_1 & 0xf000) == 0xa000 || (*param_1 & 0xf000) == 0x4000;
  case 6:
    return (*param_1 & 0xf000) == 0x4000;
  default:
    return false;
  }
}



//==== FUN_00013730 @ 00013730 size=1184

undefined1 *
FUN_00013730(int param_1,int param_2,int param_3,int *param_4,undefined4 param_5,char param_6,
            int param_7,int param_8)

{
  bool bVar1;
  char *pcVar2;
  DIR *__dirp;
  dirent *pdVar3;
  size_t sVar4;
  int iVar5;
  int iVar6;
  int *piVar7;
  char *param3;
  uint uVar8;
  int iVar9;
  uint uVar10;
  stat sStack_898;
  undefined1 auStack_840 [2076];
  
  if (param_8 < 0xd) {
    pcVar2 = *(char **)(param_1 + 4);
    if (pcVar2[param_7 + -1] != '/') {
      pcVar2[param_7] = '/';
      param_7 = param_7 + 1;
      *(undefined1 *)(*(int *)(param_1 + 4) + param_7) = 0;
      pcVar2 = *(char **)(param_1 + 4);
    }
    __dirp = opendir(pcVar2);
    if (__dirp != (DIR *)0x0) {
      pdVar3 = readdir(__dirp);
      if (pdVar3 == (dirent *)0x0) {
        closedir(__dirp);
        return (undefined1 *)0x0;
      }
      do {
        if (pdVar3->d_name[0] == '.') {
          uVar10 = (uint)(byte)pdVar3->d_name[1];
          uVar8 = 1 - uVar10;
          if (1 < uVar10) {
            uVar8 = 0;
          }
          iVar9 = 0x2e - uVar10;
          if (iVar9 == 0) {
            iVar9 = -(uint)(byte)pdVar3->d_name[2];
          }
          if (iVar9 == 0) {
            uVar8 = uVar8 | 1;
          }
          if (uVar8 == 0) goto LAB_00013814;
          bVar1 = true;
        }
        else {
LAB_00013814:
          sVar4 = strlen(pdVar3->d_name);
          iVar9 = param_7 + sVar4;
          if (iVar9 < 0x100) {
            memcpy((void *)(*(int *)(param_1 + 4) + param_7),pdVar3->d_name,sVar4 + 1);
            iVar5 = __lxstat(3,*(char **)(param_1 + 4),&sStack_898);
            if (-1 < iVar5) {
              iVar5 = FUN_00013648(&sStack_898.st_mode,param_5);
              if (iVar5 != 0) {
                iVar5 = *(int *)(param_1 + 8);
                if (param_3 == 0) {
                  *param_4 = *param_4 + (iVar9 - iVar5);
                }
                else {
                  iVar6 = *param_4;
                  if (param_3 < (iVar9 - iVar5) + iVar6) {
                    snprintf((char *)&DAT_0003eb5c,0x200,
                             ": buffer too small (already reached %d, available %d)!!",
                             sVar4 + iVar6 + 1,param_3);
                    if (DAT_00040268 != (char *)0x0) goto LAB_00013910;
                    goto LAB_0001396c;
                  }
                  strcpy((char *)(param_2 + iVar6),(char *)(*(int *)(param_1 + 4) + iVar5 + 1));
                  *param_4 = *param_4 + (iVar9 - *(int *)(param_1 + 8));
                }
              }
              if ((param_6 != '\0') && ((sStack_898.st_mode & 0xf000) == 0x4000)) {
                iVar9 = FUN_00013730(param_1,param_2,param_3,param_4,param_5,param_6,iVar9,
                                     param_8 + 1);
                if (iVar9 == 0) {
                  uVar8 = 1;
                  bVar1 = true;
                  *(undefined1 *)(*(int *)(param_1 + 4) + param_7) = 0;
                }
                else {
                  snprintf((char *)&DAT_0003eb5c,0x200,": failed for (%s)",
                           (char *)(*(int *)(param_1 + 4) + *(int *)(param_1 + 8)));
                  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                     (iVar9 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar9)) {
                    dlt_user_log_write_string(auStack_840,"FILE >> ");
                    dlt_user_log_write_string(auStack_840,"persadmin_list_subfolder");
                    dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
                    dlt_user_log_write_finish(auStack_840);
                  }
                  uVar8 = 0;
                  bVar1 = false;
                  *(undefined1 *)(*(int *)(param_1 + 4) + param_7) = 0;
                }
                goto LAB_000137ec;
              }
            }
            uVar8 = 1;
            bVar1 = true;
          }
          else {
            snprintf((char *)&DAT_0003eb5c,0x200,": path too long (%s)",*(char **)(param_1 + 4));
            if (DAT_00040268 == (char *)0x0) {
              bVar1 = false;
              uVar8 = 0;
            }
            else {
LAB_00013910:
              if (('\x01' < *DAT_00040268) &&
                 (iVar9 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar9)) {
                dlt_user_log_write_string(auStack_840,"FILE >> ");
                dlt_user_log_write_string(auStack_840,"persadmin_list_subfolder");
                dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
                dlt_user_log_write_finish(auStack_840);
              }
LAB_0001396c:
              uVar8 = 0;
              bVar1 = false;
            }
          }
        }
LAB_000137ec:
        pdVar3 = readdir(__dirp);
        if (pdVar3 == (dirent *)0x0) {
          uVar8 = 0;
        }
        else {
          uVar8 = uVar8 & 1;
        }
      } while (uVar8 != 0);
      closedir(__dirp);
      if (bVar1) {
        return (undefined1 *)0x0;
      }
      goto LAB_00013a04;
    }
    piVar7 = __errno_location();
    param3 = *(char **)(param_1 + 4);
    pcVar2 = strerror(*piVar7);
    snprintf((char *)&DAT_0003eb5c,0x200,": opendir(%s) errno=<%s>",param3,pcVar2);
  }
  else {
    snprintf((char *)&DAT_0003eb5c,0x200,"(%s) too much nesting !!! ",
             (char *)(*(int *)(param_1 + 4) + *(int *)(param_1 + 8)));
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar9 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar9)) {
    dlt_user_log_write_string(auStack_840,"FILE >> ");
    dlt_user_log_write_string(auStack_840,"persadmin_list_subfolder");
    dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_840);
  }
LAB_00013a04:
  return &DAT_ffec0001;
}



//==== FUN_00013bd4 @ 00013bd4 size=324

undefined1 * FUN_00013bd4(char *param_1,char *param_2)

{
  int iVar1;
  undefined1 *puVar2;
  uint uVar3;
  uint uVar4;
  undefined1 auStack_828 [2072];
  
  if (*param_1 == '/') {
    puVar2 = (undefined1 *)snprintf(param_2,0x101,"%s",param_1);
    uVar4 = (uint)(param_1[(int)(puVar2 + -1)] != '/');
    if ((uVar4 != 0) && ((int)puVar2 < 0x100)) {
      param_2[(int)puVar2] = '/';
      param_2[(int)(puVar2 + 1)] = '\0';
      return puVar2 + 1;
    }
    uVar3 = uVar4 ^ 1;
    if (0x100 < (int)puVar2) {
      uVar3 = 0;
    }
    if (uVar3 != 0) {
      return puVar2;
    }
    snprintf((char *)&DAT_0003eb5c,0x200,": buffer too small (%d) vs expected (%d)",0x101,
             (int)(puVar2 + uVar4 + 1));
  }
  else {
    snprintf((char *)&DAT_0003eb5c,0x200,": not an absolute path (%s)",param_1);
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"FILE >> ");
    dlt_user_log_write_string(auStack_828,"persadmin_priv_create_folder_path_local");
    dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_828);
  }
  return &DAT_ffec0001;
}



//==== FUN_00013d1c @ 00013d1c size=612

undefined1 * FUN_00013d1c(char *param_1,char *param_2,int param_3)

{
  size_t sVar1;
  uint uVar2;
  uint uVar3;
  int iVar4;
  undefined1 auStack_830 [2076];
  
  if (param_2 == (char *)0x0 || param_1 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'i';
    DAT_0003eb5c._3_1_ = 'n';
    DAT_0003eb60._0_1_ = 'v';
    DAT_0003eb60._1_1_ = 'a';
    DAT_0003eb60._2_1_ = 'l';
    DAT_0003eb60._3_1_ = 'i';
    DAT_0003eb64._0_1_ = 'd';
    DAT_0003eb64._1_1_ = ' ';
    DAT_0003eb64._2_1_ = 'p';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_1_ = 'r';
    DAT_0003eb68._1_1_ = 'a';
    DAT_0003eb68._2_1_ = 'm';
    DAT_0003eb68._3_1_ = 's';
    DAT_0003eb6c = DAT_0003eb6c & 0xffffff00;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_830,"FILE >> ");
      dlt_user_log_write_string(auStack_830,"persadmin_get_filename");
      dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    sVar1 = strlen(param_1);
    uVar2 = sVar1 - 1;
    if (param_1[uVar2] == '/') {
      DAT_0003eb5c._0_1_ = ':';
      DAT_0003eb5c._1_1_ = ' ';
      DAT_0003eb5c._2_1_ = 'f';
      DAT_0003eb5c._3_1_ = 'i';
      DAT_0003eb60._0_1_ = 'l';
      DAT_0003eb60._1_1_ = 'e';
      DAT_0003eb60._2_1_ = 'P';
      DAT_0003eb60._3_1_ = 'a';
      DAT_0003eb64._0_1_ = 't';
      DAT_0003eb64._1_1_ = 'h';
      DAT_0003eb64._2_1_ = ' ';
      DAT_0003eb64._3_1_ = 'e';
      DAT_0003eb68._0_1_ = 'n';
      DAT_0003eb68._1_1_ = 'd';
      DAT_0003eb68._2_1_ = 's';
      DAT_0003eb68._3_1_ = ' ';
      DAT_0003eb6c._0_1_ = 'w';
      DAT_0003eb6c._1_1_ = 'i';
      DAT_0003eb6c._2_1_ = 't';
      DAT_0003eb6c._3_1_ = 'h';
      DAT_0003eb70._0_1_ = ' ';
      DAT_0003eb70._1_1_ = '\'';
      DAT_0003eb70._2_1_ = '/';
      DAT_0003eb70._3_1_ = '\'';
      DAT_0003eb74._0_1_ = 0;
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_830,"FILE >> ");
        dlt_user_log_write_string(auStack_830,"persadmin_get_filename");
        dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
        dlt_user_log_write_finish(auStack_830);
      }
    }
    else {
      if (-1 < (int)uVar2) {
        while (uVar3 = uVar2 - 1, uVar2 != 0) {
          if (param_1[uVar3] == '/') {
            iVar4 = sVar1 + ~uVar3;
            if (iVar4 < param_3) {
              strcpy(param_2,param_1 + uVar2);
              return (undefined1 *)0x0;
            }
            goto LAB_00013d6c;
          }
          uVar2 = uVar3;
        }
      }
      if ((int)sVar1 < param_3) {
        strcpy(param_2,param_1);
        return (undefined1 *)0x0;
      }
      iVar4 = sVar1 + 1;
LAB_00013d6c:
      snprintf((char *)&DAT_0003eb5c,0x200,": size too large (%d, available %d)",iVar4,param_3);
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_830,"FILE >> ");
        dlt_user_log_write_string(auStack_830,"persadmin_get_filename");
        dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_000141e0 @ 000141e0 size=728

undefined1 * FUN_000141e0(char *param_1,char *param_2,int param_3)

{
  size_t sVar1;
  int iVar2;
  uint __n;
  uint param3;
  undefined1 auStack_830 [2072];
  
  if (param_2 == (char *)0x0 || param_1 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'i';
    DAT_0003eb5c._3_1_ = 'n';
    DAT_0003eb60._0_1_ = 'v';
    DAT_0003eb60._1_1_ = 'a';
    DAT_0003eb60._2_1_ = 'l';
    DAT_0003eb60._3_1_ = 'i';
    DAT_0003eb64._0_1_ = 'd';
    DAT_0003eb64._1_1_ = ' ';
    DAT_0003eb64._2_1_ = 'p';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_1_ = 'r';
    DAT_0003eb68._1_1_ = 'a';
    DAT_0003eb68._2_1_ = 'm';
    DAT_0003eb68._3_1_ = 's';
    DAT_0003eb6c = DAT_0003eb6c & 0xffffff00;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"FILE >> ");
      dlt_user_log_write_string(auStack_830,"persadmin_get_folder_path");
      dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    sVar1 = strlen(param_1);
    __n = sVar1 - 1;
    if (param_1[__n] == '/') {
      DAT_0003eb5c._0_1_ = ':';
      DAT_0003eb5c._1_1_ = ' ';
      DAT_0003eb5c._2_1_ = 'f';
      DAT_0003eb5c._3_1_ = 'i';
      DAT_0003eb60._0_1_ = 'l';
      DAT_0003eb60._1_1_ = 'e';
      DAT_0003eb60._2_1_ = 'P';
      DAT_0003eb60._3_1_ = 'a';
      DAT_0003eb64._0_1_ = 't';
      DAT_0003eb64._1_1_ = 'h';
      DAT_0003eb64._2_1_ = ' ';
      DAT_0003eb64._3_1_ = 'e';
      DAT_0003eb68._0_1_ = 'n';
      DAT_0003eb68._1_1_ = 'd';
      DAT_0003eb68._2_1_ = 's';
      DAT_0003eb68._3_1_ = ' ';
      DAT_0003eb6c._0_1_ = 'w';
      DAT_0003eb6c._1_1_ = 'i';
      DAT_0003eb6c._2_1_ = 't';
      DAT_0003eb6c._3_1_ = 'h';
      DAT_0003eb70._0_1_ = ' ';
      DAT_0003eb70._1_1_ = '\'';
      DAT_0003eb70._2_1_ = '/';
      DAT_0003eb70._3_1_ = '\'';
      DAT_0003eb74._0_1_ = 0;
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"FILE >> ");
        dlt_user_log_write_string(auStack_830,"persadmin_get_folder_path");
        dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
        dlt_user_log_write_finish(auStack_830);
      }
    }
    else {
      if (-1 < (int)__n) {
        do {
          param3 = __n;
          __n = param3 - 1;
          if (param3 == 0) goto LAB_00014430;
        } while (param_1[__n] != '/');
        if ((int)(~__n + sVar1) < param_3) {
          strncpy(param_2,param_1,__n);
          param_2[__n] = '\0';
          if (1 < (int)param3) {
            return (undefined1 *)0x0;
          }
        }
        else {
          snprintf((char *)&DAT_0003eb5c,0x200,": size too large (%d, available %d)",param3,param_3)
          ;
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_830,"FILE >> ");
            dlt_user_log_write_string(auStack_830,"persadmin_get_folder_path");
            dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
            dlt_user_log_write_finish(auStack_830);
          }
          if (1 < (int)param3) goto LAB_00014300;
        }
      }
LAB_00014430:
      snprintf((char *)&DAT_0003eb5c,0x200,": <%s> is not a valid path",param_1);
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"FILE >> ");
        dlt_user_log_write_string(auStack_830,"persadmin_get_folder_path");
        dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
LAB_00014300:
  return &DAT_ffec0001;
}



//==== FUN_000144bc @ 000144bc size=412

undefined1 * FUN_000144bc(char *param_1,int param_2)

{
  int iVar1;
  bool bVar2;
  stat asStack_828 [23];
  
  if (param_1 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'N';
    DAT_0003eb5c._3_1_ = 'I';
    DAT_0003eb60._0_1_ = 'L';
    DAT_0003eb60._1_1_ = ' ';
    DAT_0003eb60._2_1_ = 'p';
    DAT_0003eb60._3_1_ = 'a';
    DAT_0003eb64._0_1_ = 't';
    DAT_0003eb64._1_1_ = 'h';
    DAT_0003eb64._2_1_ = 'n';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_2_ = 0x656d;
    DAT_0003eb68._2_1_ = 0;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,asStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(asStack_828,"FILE >> ");
      dlt_user_log_write_string(asStack_828,"persadmin_check_if_file_exists");
      dlt_user_log_write_string(asStack_828,&DAT_0003eb5c);
      dlt_user_log_write_finish(asStack_828);
    }
  }
  else if (*param_1 == '/') {
    iVar1 = __lxstat(3,param_1,asStack_828);
    if (iVar1 == 0) {
      if (param_2 == 0) {
        bVar2 = (asStack_828[0].st_mode & 0xf000) != 0x4000;
      }
      else {
        bVar2 = (asStack_828[0].st_mode & 0xf000) == 0x4000;
      }
      if (bVar2) {
        return (undefined1 *)0x0;
      }
    }
  }
  else {
    snprintf((char *)&DAT_0003eb5c,0x200,": not an absolute path(%s)",param_1);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,asStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(asStack_828,"FILE >> ");
      dlt_user_log_write_string(asStack_828,"persadmin_check_if_file_exists");
      dlt_user_log_write_string(asStack_828,&DAT_0003eb5c);
      dlt_user_log_write_finish(asStack_828);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_0001465c @ 0001465c size=92

undefined1 * FUN_0001465c(char *param_1)

{
  int iVar1;
  stat sStack_60;
  
  if (param_1 == (char *)0x0) {
    sStack_60.st_size = -0x130001;
  }
  else {
    iVar1 = FUN_000144bc(param_1,0);
    if (iVar1 < 0) {
      sStack_60.st_size = -0x130005;
    }
    else {
      iVar1 = __xstat(3,param_1,&sStack_60);
      if (iVar1 != 0) {
        sStack_60.st_size = (__off_t)&DAT_ffec0001;
      }
    }
  }
  return (undefined1 *)sStack_60.st_size;
}



//==== FUN_000146b8 @ 000146b8 size=432

undefined1 * FUN_000146b8(char *param_1)

{
  int iVar1;
  int *piVar2;
  char *param4;
  stat sStack_880;
  undefined1 auStack_828 [2072];
  
  if (param_1 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'N';
    DAT_0003eb5c._3_1_ = 'I';
    DAT_0003eb60._0_1_ = 'L';
    DAT_0003eb60._1_1_ = ' ';
    DAT_0003eb60._2_1_ = 'p';
    DAT_0003eb60._3_1_ = 'a';
    DAT_0003eb64._0_1_ = 't';
    DAT_0003eb64._1_1_ = 'h';
    DAT_0003eb64._2_1_ = 'n';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_2_ = 0x656d;
    DAT_0003eb68._2_1_ = 0;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"FILE >> ");
      dlt_user_log_write_string(auStack_828,"persadmin_check_if_file_is_symbolic_link");
      dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    if (*param_1 == '/') {
      iVar1 = __lxstat(3,param_1,&sStack_880);
      if (iVar1 == 0) {
        return (undefined1 *)(uint)((sStack_880.st_mode & 0xf000) == 0xa000);
      }
      piVar2 = __errno_location();
      param4 = strerror(*piVar2);
      snprintf((char *)&DAT_0003eb5c,0x200,": lstat(%s) errcode = <%s>",param_1,param4);
    }
    else {
      snprintf((char *)&DAT_0003eb5c,0x200,": not an absolute path(%s)",param_1);
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"FILE >> ");
      dlt_user_log_write_string(auStack_828,"persadmin_check_if_file_is_symbolic_link");
      dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_0001486c @ 0001486c size=832

undefined1 * FUN_0001486c(char *param_1)

{
  bool bVar1;
  size_t sVar2;
  int iVar3;
  int *piVar4;
  char *pcVar5;
  stat sStack_990;
  char acStack_935 [261];
  undefined1 auStack_830 [2076];
  
  if (param_1 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'N';
    DAT_0003eb5c._3_1_ = 'I';
    DAT_0003eb60._0_1_ = 'L';
    DAT_0003eb60._1_1_ = ' ';
    DAT_0003eb60._2_1_ = 'p';
    DAT_0003eb60._3_1_ = 'a';
    DAT_0003eb64._0_2_ = 0x6874;
    DAT_0003eb64._2_1_ = 0;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_830,"FILE >> ");
      dlt_user_log_write_string(auStack_830,"persadmin_create_folder");
      dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    if (*param_1 == '/') {
      sVar2 = strlen(param_1);
      if (sVar2 < 0x101) {
        memcpy(acStack_935 + 1,param_1,sVar2 + 1);
        if (acStack_935[sVar2] == '/') {
          acStack_935[sVar2] = '\0';
        }
        if (acStack_935[2] != '\0') {
          pcVar5 = acStack_935 + 3;
          do {
            while (acStack_935[2] == '/') {
              pcVar5[-1] = '\0';
              iVar3 = __lxstat(3,acStack_935 + 1,&sStack_990);
              if ((iVar3 != 0) && (iVar3 = mkdir(acStack_935 + 1,0x1ff), iVar3 < 0)) {
                piVar4 = __errno_location();
                pcVar5 = strerror(*piVar4);
                snprintf((char *)&DAT_0003eb5c,0x200,": mkdir(%s) errcode = <%s>",acStack_935 + 1,
                         pcVar5);
                bVar1 = false;
                if (DAT_00040268 != (char *)0x0) {
                  if (('\x01' < *DAT_00040268) &&
                     (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar3)) {
                    dlt_user_log_write_string(auStack_830,"FILE >> ");
                    dlt_user_log_write_string(auStack_830,"persadmin_create_folder");
                    dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
                    dlt_user_log_write_finish(auStack_830);
                  }
                  bVar1 = false;
                }
                goto LAB_00014978;
              }
              pcVar5[-1] = '/';
              acStack_935[2] = *pcVar5;
              pcVar5 = pcVar5 + 1;
              if (acStack_935[2] == '\0') goto LAB_00014974;
            }
            acStack_935[2] = *pcVar5;
            pcVar5 = pcVar5 + 1;
          } while (acStack_935[2] != '\0');
        }
LAB_00014974:
        bVar1 = true;
LAB_00014978:
        iVar3 = __lxstat(3,acStack_935 + 1,&sStack_990);
        if ((iVar3 == 0) || (iVar3 = mkdir(acStack_935 + 1,0x1ff), -1 < iVar3)) {
          if (bVar1) {
            return (undefined1 *)0x0;
          }
          goto LAB_000148c8;
        }
        piVar4 = __errno_location();
        pcVar5 = strerror(*piVar4);
        snprintf((char *)&DAT_0003eb5c,0x200,": mkdir(%s) errcode = <%s>",acStack_935 + 1,pcVar5);
      }
      else {
        snprintf((char *)&DAT_0003eb5c,0x200,": path too long (%s)",param_1);
      }
    }
    else {
      snprintf((char *)&DAT_0003eb5c,0x200,": not an absolute path (%s)!!!",param_1);
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_830,"FILE >> ");
      dlt_user_log_write_string(auStack_830,"persadmin_create_folder");
      dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_830);
    }
  }
LAB_000148c8:
  return &DAT_ffec0001;
}



//==== FUN_00014bb0 @ 00014bb0 size=744

undefined1 * FUN_00014bb0(char *param_1)

{
  int iVar1;
  size_t sVar2;
  undefined1 *puVar3;
  int *piVar4;
  char *param4;
  undefined1 auStack_92c [260];
  undefined1 auStack_828 [2072];
  
  if (param_1 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'i';
    DAT_0003eb5c._3_1_ = 'n';
    DAT_0003eb60._0_1_ = 'v';
    DAT_0003eb60._1_1_ = 'a';
    DAT_0003eb60._2_1_ = 'l';
    DAT_0003eb60._3_1_ = 'i';
    DAT_0003eb64._0_1_ = 'd';
    DAT_0003eb64._1_1_ = ' ';
    DAT_0003eb64._2_1_ = 'p';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_1_ = 'r';
    DAT_0003eb68._1_1_ = 'a';
    DAT_0003eb68._2_1_ = 'm';
    DAT_0003eb68._3_1_ = 's';
    DAT_0003eb6c._0_1_ = 0;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"FILE >> ");
      dlt_user_log_write_string(auStack_828,"persadmin_delete_folder");
      dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_828);
    }
    return &DAT_ffec0001;
  }
  iVar1 = FUN_000144bc(param_1,1);
  if (iVar1 < 0) {
    snprintf((char *)&DAT_0003eb5c,0x200,": WARNING - folder <%s> not found",param_1);
    if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,3), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"FILE >> ");
      dlt_user_log_write_string(auStack_828,"persadmin_delete_folder");
      dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    sVar2 = strlen(param_1);
    if ((int)sVar2 < 0x100) {
      memcpy(auStack_92c,param_1,sVar2 + 1);
      puVar3 = (undefined1 *)FUN_00013274(auStack_92c,sVar2,0);
      if ((int)puVar3 < 0) {
        snprintf((char *)&DAT_0003eb5c,0x200,": persadmin_delete_subfolders(%s) failed",param_1);
      }
      else {
        iVar1 = remove(param_1);
        if (iVar1 == 0) {
          snprintf((char *)&DAT_0003eb5c,0x200,": deleted <%s>",param_1);
          if (DAT_00040268 == (char *)0x0) {
            return puVar3;
          }
          if (*DAT_00040268 < '\x06') {
            return puVar3;
          }
          iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,6);
          if (iVar1 < 1) {
            return puVar3;
          }
          dlt_user_log_write_string(auStack_828,"FILE >> ");
          dlt_user_log_write_string(auStack_828,"persadmin_delete_folder");
          dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
          dlt_user_log_write_finish(auStack_828);
          return puVar3;
        }
        piVar4 = __errno_location();
        param4 = strerror(*piVar4);
        snprintf((char *)&DAT_0003eb5c,0x200,": remove(%s) errno=<%s>",param_1,param4);
      }
      if (DAT_00040268 == (char *)0x0) {
        return &DAT_ffec0001;
      }
      if (*DAT_00040268 < '\x02') {
        return &DAT_ffec0001;
      }
      iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2);
      if (iVar1 < 1) {
        return &DAT_ffec0001;
      }
      dlt_user_log_write_string(auStack_828,"FILE >> ");
      dlt_user_log_write_string(auStack_828,"persadmin_delete_folder");
      dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_828);
      return &DAT_ffec0001;
    }
  }
  return (undefined1 *)0x0;
}



//==== FUN_00014e9c @ 00014e9c size=244

undefined1 * FUN_00014e9c(char *param_1)

{
  int iVar1;
  int *piVar2;
  char *param4;
  stat sStack_880;
  undefined1 auStack_828 [2076];
  
  iVar1 = __lxstat(3,param_1,&sStack_880);
  if ((iVar1 == 0) && (iVar1 = remove(param_1), iVar1 == 0)) {
    return (undefined1 *)sStack_880.st_size;
  }
  piVar2 = __errno_location();
  param4 = strerror(*piVar2);
  snprintf((char *)&DAT_0003eb5c,0x200,": remove(%s) errno=<%s>",param_1,param4);
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"FILE >> ");
    dlt_user_log_write_string(auStack_828,"persadmin_delete_file");
    dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_828);
  }
  return &DAT_ffec0001;
}



//==== FUN_00014f94 @ 00014f94 size=584

undefined1 * FUN_00014f94(char *param_1,char *param_2)

{
  int iVar1;
  int *piVar2;
  char *param5;
  char acStack_928 [256];
  undefined1 auStack_828 [2072];
  
  if (param_2 == (char *)0x0 || param_1 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'N';
    DAT_0003eb5c._3_1_ = 'I';
    DAT_0003eb60._0_1_ = 'L';
    DAT_0003eb60._1_1_ = ' ';
    DAT_0003eb60._2_1_ = 'p';
    DAT_0003eb60._3_1_ = 'a';
    DAT_0003eb64._0_1_ = 't';
    DAT_0003eb64._1_1_ = 'h';
    DAT_0003eb64._2_1_ = 'L';
    DAT_0003eb64._3_1_ = 'i';
    DAT_0003eb68._0_1_ = 'n';
    DAT_0003eb68._1_1_ = 'k';
    DAT_0003eb68._2_1_ = ' ';
    DAT_0003eb68._3_1_ = 'o';
    DAT_0003eb6c._0_1_ = 'r';
    DAT_0003eb6c._1_1_ = ' ';
    DAT_0003eb6c._2_1_ = 'p';
    DAT_0003eb6c._3_1_ = 'a';
    DAT_0003eb70._0_1_ = 't';
    DAT_0003eb70._1_1_ = 'h';
    DAT_0003eb70._2_1_ = 'T';
    DAT_0003eb70._3_1_ = 'a';
    DAT_0003eb74._0_1_ = 'r';
    DAT_0003eb74._1_1_ = 'g';
    DAT_0003eb74._2_1_ = 'e';
    DAT_0003eb74._3_1_ = 't';
    DAT_0003eb78 = 0x20;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"FILE >> ");
      dlt_user_log_write_string(auStack_828,"persadmin_create_symbolic_link");
      dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    if ((*param_1 == '/') && (*param_2 == '/')) {
      iVar1 = FUN_000141e0(param_1,acStack_928,0x100);
      if (iVar1 == 0) {
        iVar1 = FUN_0001486c(acStack_928);
        if (iVar1 == 0) {
          iVar1 = FUN_000144bc(param_1);
          if ((iVar1 < 0) || (iVar1 = FUN_00014e9c(param_1), -1 < iVar1)) {
            iVar1 = symlink(param_2,param_1);
            if (iVar1 == 0) {
              return (undefined1 *)0x0;
            }
            piVar2 = __errno_location();
            param5 = strerror(*piVar2);
            snprintf((char *)&DAT_0003eb5c,0x200,": symlink(<%s>, <%s>) errno=<%s> ",param_2,param_1
                     ,param5);
          }
          else {
            snprintf((char *)&DAT_0003eb5c,0x200,": persadmin_delete_file(%s) failed",param_1);
          }
        }
        else {
          snprintf((char *)&DAT_0003eb5c,0x200,": persadmin_create_folder(<%s>) failed ",acStack_928
                  );
        }
      }
      else {
        snprintf((char *)&DAT_0003eb5c,0x200,": persadmin_get_folder_path(<%s>) failed ",param_1);
      }
    }
    else {
      snprintf((char *)&DAT_0003eb5c,0x200,": not absolute paths (<%s>, <%s>) ",param_1,param_2);
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"FILE >> ");
      dlt_user_log_write_string(auStack_828,"persadmin_create_symbolic_link");
      dlt_user_log_write_string(auStack_828,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_000151e0 @ 000151e0 size=1368

undefined1 * FUN_000151e0(char *param_1,char *param_2)

{
  bool bVar1;
  int iVar2;
  FILE *__stream;
  size_t __n;
  size_t param4;
  int *piVar3;
  char *pcVar4;
  int iVar5;
  char *pcVar6;
  char *__format;
  undefined1 *puVar7;
  stat sStack_1990;
  undefined1 auStack_1938 [256];
  char acStack_1838 [2072];
  undefined1 auStack_1020 [4096];
  
  if (param_2 == (char *)0x0 || param_1 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'I';
    DAT_0003eb5c._3_1_ = 'n';
    DAT_0003eb60._0_1_ = 'v';
    DAT_0003eb60._1_1_ = 'a';
    DAT_0003eb60._2_1_ = 'l';
    DAT_0003eb60._3_1_ = 'i';
    DAT_0003eb64._0_1_ = 'd';
    DAT_0003eb64._1_1_ = ' ';
    DAT_0003eb64._2_1_ = 'p';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_1_ = 'r';
    DAT_0003eb68._1_1_ = 'a';
    DAT_0003eb68._2_1_ = 'm';
    DAT_0003eb68._3_1_ = 's';
    DAT_0003eb6c._0_2_ = 0x20;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_1020,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_1020,"FILE >> ");
      dlt_user_log_write_string(auStack_1020,"persadmin_copy_file");
      dlt_user_log_write_string(auStack_1020,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_1020);
    }
    goto LAB_00015398;
  }
  iVar2 = FUN_000141e0(param_2,auStack_1938,0x100);
  if (iVar2 == 0) {
    iVar2 = FUN_0001486c(auStack_1938);
    if (iVar2 == 0) {
      iVar2 = __lxstat(3,param_1,&sStack_1990);
      puVar7 = (undefined1 *)0x0;
      if (-1 < iVar2) {
        if ((sStack_1990.st_mode & 0xf000) == 0xa000) {
          puVar7 = (undefined1 *)readlink(param_1,acStack_1838,0xff);
          if ((int)puVar7 < 0) {
            piVar3 = __errno_location();
            pcVar6 = strerror(*piVar3);
            __format = ": readlink(%s) failed errno=<%s>";
            pcVar4 = param_1;
          }
          else {
            acStack_1838[(int)puVar7] = '\0';
            iVar2 = FUN_00014f94(param_2,acStack_1838);
            if (-1 < iVar2) goto LAB_00015380;
            __format = ": persadmin_create_symbolic_link(<%s>, <%s>) failed";
            pcVar6 = acStack_1838;
            pcVar4 = param_2;
          }
          snprintf((char *)&DAT_0003eb5c,0x200,__format,pcVar4,pcVar6);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_1020,2), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_1020,"FILE >> ");
            pcVar4 = "persadmin_priv_copy_symlink";
LAB_000155b0:
            dlt_user_log_write_string(auStack_1020,pcVar4);
            dlt_user_log_write_string(auStack_1020,&DAT_0003eb5c);
            dlt_user_log_write_finish(auStack_1020);
          }
        }
        else {
          __stream = fopen(param_1,"r");
          if (__stream == (FILE *)0x0) {
            piVar3 = __errno_location();
            pcVar4 = strerror(*piVar3);
            snprintf((char *)&DAT_0003eb5c,0x200,": fopen(%s, r) errno=<%s>",param_1,pcVar4);
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_1020,2), 0 < iVar2)) {
              dlt_user_log_write_string(auStack_1020,"FILE >> ");
              pcVar4 = "persadmin_priv_copy_regular_file";
              goto LAB_000155b0;
            }
          }
          else {
            iVar2 = open(param_2,0x101241,0x1ff);
            if (iVar2 < 0) {
              piVar3 = __errno_location();
              pcVar4 = strerror(*piVar3);
              snprintf((char *)&DAT_0003eb5c,0x200,": creat(%s, O_SYNC) errno=<%s>",param_2,pcVar4);
              if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                 (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_1020,2), 0 < iVar5)) {
                dlt_user_log_write_string(auStack_1020,"FILE >> ");
                dlt_user_log_write_string(auStack_1020,"persadmin_priv_copy_regular_file");
                dlt_user_log_write_string(auStack_1020,&DAT_0003eb5c);
                dlt_user_log_write_finish(auStack_1020);
              }
              puVar7 = (undefined1 *)0x0;
              bVar1 = false;
            }
            else {
              while( true ) {
                __n = fread(auStack_1020,1,0x1000,__stream);
                if ((int)__n < 1) break;
                param4 = write(iVar2,auStack_1020,__n);
                if (__n != param4) {
                  piVar3 = __errno_location();
                  pcVar4 = strerror(*piVar3);
                  snprintf((char *)&DAT_0003eb5c,0x200,
                           ": write(%s) returned <%d> expected <%d> errno=<%s>",param_2,param4,__n,
                           pcVar4);
                  goto LAB_000152f4;
                }
                puVar7 = puVar7 + __n;
              }
              iVar5 = feof(__stream);
              if (iVar5 == 0) {
                piVar3 = __errno_location();
                pcVar4 = strerror(*piVar3);
                snprintf((char *)&DAT_0003eb5c,0x200,": fread(%s) errno=<%s>",param_1,pcVar4);
LAB_000152f4:
                if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                   (iVar5 = dlt_user_log_write_start(&DAT_00040260,acStack_1838,2), 0 < iVar5)) {
                  dlt_user_log_write_string(acStack_1838,"FILE >> ");
                  dlt_user_log_write_string(acStack_1838,"persadmin_priv_copy_regular_file");
                  dlt_user_log_write_string(acStack_1838,&DAT_0003eb5c);
                  dlt_user_log_write_finish(acStack_1838);
                }
                bVar1 = false;
              }
              else {
                bVar1 = true;
              }
            }
            fclose(__stream);
            if (-1 < iVar2) {
              close(iVar2);
            }
            if (bVar1) goto LAB_00015380;
          }
        }
        puVar7 = &DAT_ffec0001;
      }
LAB_00015380:
      iVar2 = FUN_00013118(param_1,param_2);
      if (-1 < iVar2) {
        return puVar7;
      }
      goto LAB_00015398;
    }
    pcVar4 = ": persadmin_create_folder(%s) failed";
  }
  else {
    pcVar4 = ": persadmin_get_folder_path(%s) failed";
  }
  snprintf((char *)&DAT_0003eb5c,0x200,pcVar4,auStack_1938);
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_1020,2), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_1020,"FILE >> ");
    dlt_user_log_write_string(auStack_1020,"persadmin_copy_file");
    dlt_user_log_write_string(auStack_1020,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_1020);
  }
LAB_00015398:
  return &DAT_ffec0001;
}



//==== FUN_00015744 @ 00015744 size=1260

undefined1 *
FUN_00015744(char *param_1,int param_2,char *param_3,int param_4,int param_5,undefined4 param_6,
            char param_7)

{
  DIR *__dirp;
  dirent *pdVar1;
  size_t sVar2;
  int iVar3;
  int *piVar4;
  char cVar5;
  char *pcVar6;
  char *__format;
  uint uVar7;
  uint uVar8;
  undefined1 *local_8a8;
  stat sStack_898;
  undefined1 auStack_840 [2076];
  
  if (param_5 + 1 < 0xc) {
    if (param_1[param_2 + -1] != '/') {
      param_1[param_2] = '/';
      param_2 = param_2 + 1;
      param_1[param_2] = '\0';
    }
    if (param_3[param_4 + -1] != '/') {
      param_3[param_4] = '/';
      param_4 = param_4 + 1;
      param_3[param_4] = '\0';
    }
    __dirp = opendir(param_1);
    if (__dirp != (DIR *)0x0) {
      pdVar1 = readdir(__dirp);
      if (pdVar1 == (dirent *)0x0) {
        closedir(__dirp);
        return (undefined1 *)0x0;
      }
      local_8a8 = (undefined1 *)0x0;
      do {
        if (pdVar1->d_name[0] == '.') {
          cVar5 = pdVar1->d_name[1];
          if (cVar5 == '.') {
            cVar5 = pdVar1->d_name[2];
          }
          if (cVar5 != '\0') goto LAB_000157fc;
LAB_00015884:
          uVar7 = 1;
        }
        else {
LAB_000157fc:
          pcVar6 = pdVar1->d_name;
          sVar2 = strlen(pcVar6);
          if ((0x100 < (int)(param_2 + sVar2)) || (0x100 < (int)(param_4 + sVar2))) {
            __format = ": path too long(%s%s)";
LAB_00015a60:
            snprintf((char *)&DAT_0003eb5c,0x200,__format,param_1,pcVar6);
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar3)) {
              dlt_user_log_write_string(auStack_840,"FILE >> ");
              dlt_user_log_write_string(auStack_840,"persadmin_copy_subfolders");
              dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
              dlt_user_log_write_finish(auStack_840);
            }
            closedir(__dirp);
            return &DAT_ffec0001;
          }
          memcpy(param_1 + param_2,pcVar6,sVar2 + 1);
          memcpy(param_3 + param_4,pcVar6,sVar2 + 1);
          iVar3 = __lxstat(3,param_1,&sStack_898);
          if (iVar3 < 0) goto LAB_00015884;
          iVar3 = FUN_00013648(&sStack_898.st_mode,param_6);
          if ((sStack_898.st_mode & 0xf000) == 0x4000) {
            if (iVar3 == 0) {
              uVar7 = 1;
            }
            else {
              iVar3 = FUN_0001486c(param_3);
              if (iVar3 != 0) {
                __format = ": persadmin_copy_subfolders(%s, %s) failed";
                pcVar6 = param_3;
                goto LAB_00015a60;
              }
              uVar7 = FUN_00013118(param_1,param_3);
              uVar7 = ~uVar7 >> 0x1f;
            }
            if (param_7 != '\0') {
              iVar3 = FUN_00015744(param_1,param_2 + sVar2,param_3,param_4 + sVar2,param_5 + 1,
                                   param_6,param_7);
              if (iVar3 < 0) {
                snprintf((char *)&DAT_0003eb5c,0x200,": persadmin_copy_subfolders(%s, %s) failed",
                         param_1,param_3);
                if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
LAB_00015b2c:
                  iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
                  if (0 < iVar3) {
                    dlt_user_log_write_string(auStack_840,"FILE >> ");
                    dlt_user_log_write_string(auStack_840,"persadmin_copy_subfolders");
                    dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
                    dlt_user_log_write_finish(auStack_840);
                  }
                  goto LAB_00015b7c;
                }
                uVar7 = 0;
              }
              else {
                local_8a8 = local_8a8 + iVar3;
              }
            }
          }
          else {
            if (iVar3 == 0) goto LAB_00015884;
            iVar3 = FUN_000151e0(param_1,param_3);
            if (iVar3 < 0) {
              snprintf((char *)&DAT_0003eb5c,0x200,": persadmin_copy_file(%s, %s) failed",param_1,
                       param_3);
              uVar7 = 0;
              if (DAT_00040268 != (char *)0x0) {
                if ('\x01' < *DAT_00040268) goto LAB_00015b2c;
LAB_00015b7c:
                uVar7 = 0;
              }
            }
            else {
              uVar7 = 1;
              local_8a8 = local_8a8 + iVar3;
            }
          }
        }
        pdVar1 = readdir(__dirp);
        if (pdVar1 == (dirent *)0x0) {
          uVar8 = 0;
        }
        else {
          uVar8 = uVar7;
        }
      } while (uVar8 != 0);
      closedir(__dirp);
      if (uVar7 != 0) {
        return local_8a8;
      }
      goto LAB_000159a0;
    }
    piVar4 = __errno_location();
    param_3 = strerror(*piVar4);
    pcVar6 = ": opendir(%s) errno=<%s>";
  }
  else {
    pcVar6 = "(<<%s>>, <<%s>>) too much nesting !!! ";
  }
  snprintf((char *)&DAT_0003eb5c,0x200,pcVar6,param_1,param_3);
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar3)) {
    dlt_user_log_write_string(auStack_840,"FILE >> ");
    dlt_user_log_write_string(auStack_840,"persadmin_copy_subfolders");
    dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_840);
  }
LAB_000159a0:
  return &DAT_ffec0001;
}



//==== FUN_00015c34 @ 00015c34 size=704

undefined1 * FUN_00015c34(char *param_1,char *param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  size_t sVar2;
  size_t sVar3;
  size_t sVar4;
  undefined1 *puVar5;
  char *pcVar6;
  char acStack_a40 [260];
  char acStack_93c [260];
  undefined1 auStack_838 [2072];
  
  if (param_1 == (char *)0x0 || param_2 == (char *)0x0) {
    pcVar6 = ": invalid params";
LAB_00015db8:
    DAT_0003eb5c = *(undefined4 *)pcVar6;
    DAT_0003eb60 = *(undefined4 *)(pcVar6 + 4);
    DAT_0003eb64 = *(undefined4 *)(pcVar6 + 8);
    DAT_0003eb68 = *(undefined4 *)(pcVar6 + 0xc);
    DAT_0003eb6c._0_1_ = (undefined1)*(undefined4 *)(pcVar6 + 0x10);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"FILE >> ");
      dlt_user_log_write_string(auStack_838,"persadmin_copy_folder");
      dlt_user_log_write_string(auStack_838,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  else {
    if ((*param_1 == '/') && (*param_2 == '/')) {
      iVar1 = FUN_000144bc(param_1,1);
      if (iVar1 < 0) {
        snprintf((char *)&DAT_0003eb5c,0x200,": source <%s> not found",param_1);
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_838,"FILE >> ");
          dlt_user_log_write_string(auStack_838,"persadmin_copy_folder");
          dlt_user_log_write_string(auStack_838,&DAT_0003eb5c);
          dlt_user_log_write_finish(auStack_838);
        }
        return (undefined1 *)0x0;
      }
      sVar2 = strlen(param_1);
      sVar3 = strlen(param_2);
      sVar4 = sVar3;
      if ((int)sVar3 < 0x100) {
        sVar4 = sVar2;
      }
      if (0xff < (int)sVar4) {
        pcVar6 = ": too long paths";
        goto LAB_00015db8;
      }
      iVar1 = FUN_0001486c(param_2);
      if (iVar1 == 0) {
        strcpy(acStack_a40,param_1);
        strcpy(acStack_93c,param_2);
        puVar5 = (undefined1 *)FUN_00015744(acStack_a40,sVar2,acStack_93c,sVar3,0,param_3,param_4);
        if (-1 < (int)puVar5) {
          return puVar5;
        }
        snprintf((char *)&DAT_0003eb5c,0x200,": persadmin_copy_subfolders(<%s>, <%s>) failed",
                 param_1,param_2);
      }
      else {
        snprintf((char *)&DAT_0003eb5c,0x200,": persadmin_create_folder(%s) failed",param_2);
      }
    }
    else {
      snprintf((char *)&DAT_0003eb5c,0x200,": invalid params <<%s>> , <<%s>>",param_1,param_2);
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"FILE >> ");
      dlt_user_log_write_string(auStack_838,"persadmin_copy_folder");
      dlt_user_log_write_string(auStack_838,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_00015ef8 @ 00015ef8 size=516

undefined1 * FUN_00015ef8(char *param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  char *__format;
  undefined1 *local_b4c;
  char *local_b48;
  char *local_b44;
  int local_b40;
  char acStack_b3c [260];
  char acStack_a38 [260];
  char acStack_934 [260];
  undefined1 auStack_830 [2072];
  
  local_b48 = acStack_b3c;
  local_b44 = acStack_a38;
  local_b40 = 0;
  if (param_1 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'i';
    DAT_0003eb5c._3_1_ = 'n';
    DAT_0003eb60._0_1_ = 'v';
    DAT_0003eb60._1_1_ = 'a';
    DAT_0003eb60._2_1_ = 'l';
    DAT_0003eb60._3_1_ = 'i';
    DAT_0003eb64._0_1_ = 'd';
    DAT_0003eb64._1_1_ = ' ';
    DAT_0003eb64._2_1_ = 'p';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_1_ = 'r';
    DAT_0003eb68._1_1_ = 'a';
    DAT_0003eb68._2_1_ = 'm';
    DAT_0003eb68._3_1_ = 's';
    DAT_0003eb6c._0_1_ = 0;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"FILE >> ");
      dlt_user_log_write_string(auStack_830,"persadmin_list_folder_get_size");
      dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    iVar1 = FUN_00013bd4(param_1,acStack_934);
    if (iVar1 < 0) {
      __format = ": persadmin_priv_create_folder_path_local(%s) failed";
    }
    else if (iVar1 < 0x100) {
      local_b4c = (undefined1 *)0x0;
      strcpy(local_b48,acStack_934);
      strcpy(local_b44,acStack_934);
      local_b40 = iVar1 + -1;
      iVar1 = FUN_00013730(&local_b48,0,0,&local_b4c,param_2,param_3,local_b40,0);
      if (iVar1 == 0) {
        return local_b4c;
      }
      __format = ": persadmin_list_subfolder(%s) failed";
      param_1 = local_b48;
    }
    else {
      param_1 = acStack_934;
      __format = ": path too long (%s)";
    }
    snprintf((char *)&DAT_0003eb5c,0x200,__format,param_1);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"FILE >> ");
      dlt_user_log_write_string(auStack_830,"persadmin_list_folder_get_size");
      dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_00016100 @ 00016100 size=548

undefined1 *
FUN_00016100(char *param_1,int param_2,int param_3,undefined4 param_4,undefined1 param_5)

{
  int iVar1;
  char *__format;
  undefined1 *puVar2;
  undefined1 *local_b54;
  char *local_b50;
  char *local_b4c;
  int local_b48;
  char acStack_b44 [260];
  char acStack_a40 [260];
  char acStack_93c [260];
  undefined1 auStack_838 [2072];
  
  local_b50 = acStack_b44;
  local_b4c = acStack_a40;
  puVar2 = (undefined1 *)(uint)(param_2 == 0 || param_1 == (char *)0x0);
  local_b48 = 0;
  if ((param_2 == 0 || param_1 == (char *)0x0) || (param_3 < 1)) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'i';
    DAT_0003eb5c._3_1_ = 'n';
    DAT_0003eb60._0_1_ = 'v';
    DAT_0003eb60._1_1_ = 'a';
    DAT_0003eb60._2_1_ = 'l';
    DAT_0003eb60._3_1_ = 'i';
    DAT_0003eb64._0_1_ = 'd';
    DAT_0003eb64._1_1_ = ' ';
    DAT_0003eb64._2_1_ = 'p';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_1_ = 'r';
    DAT_0003eb68._1_1_ = 'a';
    DAT_0003eb68._2_1_ = 'm';
    DAT_0003eb68._3_1_ = 's';
    DAT_0003eb6c._0_1_ = 0;
    if ((DAT_00040268 != (char *)0x0) &&
       (('\x01' < *DAT_00040268 &&
        (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar1)))) {
      dlt_user_log_write_string(auStack_838,"FILE >> ");
      dlt_user_log_write_string(auStack_838,"persadmin_list_folder");
      dlt_user_log_write_string(auStack_838,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  else {
    iVar1 = FUN_00013bd4(param_1,acStack_93c);
    if (iVar1 < 0) {
      __format = ": persadmin_priv_create_folder_path_local(%s) failed";
    }
    else if (iVar1 < 0x100) {
      local_b54 = puVar2;
      strcpy(local_b50,acStack_93c);
      strcpy(local_b4c,acStack_93c);
      local_b48 = iVar1 + -1;
      iVar1 = FUN_00013730(&local_b50,param_2,param_3,&local_b54,param_4,param_5,local_b48,puVar2);
      if (iVar1 == 0) {
        return local_b54;
      }
      __format = ": persadmin_list_subfolder(%s) failed";
      param_1 = local_b50;
    }
    else {
      param_1 = acStack_93c;
      __format = ": path too long (%s)";
    }
    snprintf((char *)&DAT_0003eb5c,0x200,__format,param_1);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"FILE >> ");
      dlt_user_log_write_string(auStack_838,"persadmin_list_folder");
      dlt_user_log_write_string(auStack_838,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_00016328 @ 00016328 size=732

void FUN_00016328(char *param_1)

{
  int iVar1;
  size_t sVar2;
  void *__ptr;
  size_t sVar3;
  char *__dest;
  int iVar4;
  char *__dest_00;
  uint param4;
  char acStack_941 [257];
  undefined1 auStack_840 [2076];
  
  if (param_1 != (char *)0x0) {
    iVar1 = FUN_000144bc(param_1,1);
    if (iVar1 < 0) {
      snprintf((char *)&DAT_0003eb5c,0x200,": WARNING folder <%s> does not exist",param_1);
      if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,3), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"FILE >> ");
        dlt_user_log_write_string(auStack_840,"persadmin_delete_folder_content");
        dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    else {
      sVar2 = FUN_00015ef8(param_1,0,0);
      if ((0 < (int)sVar2) && (__ptr = malloc(sVar2), __ptr != (void *)0x0)) {
        sVar3 = FUN_00016100(param_1,__ptr,sVar2,0,0);
        if (sVar3 == sVar2) {
          __dest_00 = acStack_941 + 1;
          __dest = stpcpy(__dest_00,param_1);
          param4 = (int)__dest - (int)__dest_00;
          if (param4 < 0xff) {
            if (acStack_941[param4] != '/') {
              param4 = param4 + 1;
              memcpy(__dest,"/",2);
            }
            iVar1 = 0;
            do {
              sVar2 = strlen((char *)((int)__ptr + iVar1));
              memcpy(__dest_00 + param4,(char *)((int)__ptr + iVar1),sVar2 + 1);
              iVar4 = FUN_000144bc(__dest_00,1);
              if (iVar4 == 0) {
                iVar4 = FUN_00014bb0(__dest_00);
              }
              else {
                iVar4 = FUN_000144bc(__dest_00);
                if (iVar4 != 0) goto LAB_000163a4;
                iVar4 = FUN_00014e9c(__dest_00);
              }
              if ((iVar4 < 0) || (iVar1 = iVar1 + sVar2 + 1, (int)sVar3 <= iVar1))
              goto LAB_000163a4;
            } while( true );
          }
          snprintf((char *)&DAT_0003eb5c,0x200,": <%s> too long len=%d",param_1,param4);
          if ((DAT_00040268 != (char *)0x0) &&
             (('\x01' < *DAT_00040268 &&
              (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)))) {
            dlt_user_log_write_string(auStack_840,"FILE >> ");
            dlt_user_log_write_string(auStack_840,"persadmin_delete_folder_content");
            dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
            dlt_user_log_write_finish(auStack_840);
          }
        }
LAB_000163a4:
        free(__ptr);
      }
    }
  }
  return;
}



//==== FUN_00016608 @ 00016608 size=328

undefined1 * FUN_00016608(int param_1,undefined4 *param_2,undefined4 param_3,undefined4 param_4)

{
  undefined1 *__size;
  void *pvVar1;
  undefined1 *puVar2;
  int iVar3;
  undefined1 auStack_830 [2072];
  
  if (param_2 == (undefined4 *)0x0 || param_1 == 0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'i';
    DAT_0003eb5c._3_1_ = 'n';
    DAT_0003eb60._0_1_ = 'v';
    DAT_0003eb60._1_1_ = 'a';
    DAT_0003eb60._2_1_ = 'l';
    DAT_0003eb60._3_1_ = 'i';
    DAT_0003eb64._0_1_ = 'd';
    DAT_0003eb64._1_1_ = ' ';
    DAT_0003eb64._2_1_ = 'p';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_1_ = 'r';
    DAT_0003eb68._1_1_ = 'a';
    DAT_0003eb68._2_1_ = 'm';
    DAT_0003eb68._3_1_ = 's';
    DAT_0003eb6c._0_1_ = 0;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_830,"FILE >> ");
      dlt_user_log_write_string(auStack_830,"persadmin_list_folder__dyn");
      dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_830);
    }
    __size = (undefined1 *)0xffecffff;
  }
  else {
    __size = (undefined1 *)FUN_00015ef8(param_1,param_3,param_4);
    if ((int)__size < 1) {
      if (__size == (undefined1 *)0x0) {
        return (undefined1 *)0x0;
      }
    }
    else {
      pvVar1 = malloc((size_t)__size);
      *param_2 = pvVar1;
      if (pvVar1 == (void *)0x0) {
        __size = (undefined1 *)0xffecfffd;
      }
      else {
        puVar2 = (undefined1 *)FUN_00016100(param_1,pvVar1,__size,param_3,param_4);
        if (__size == puVar2) {
          return __size;
        }
        __size = &DAT_ffec0001;
        if ((int)puVar2 < 0) {
          __size = puVar2;
        }
      }
    }
  }
  if ((void *)*param_2 != (void *)0x0) {
    free((void *)*param_2);
    *param_2 = 0;
  }
  return __size;
}



//==== FUN_00016754 @ 00016754 size=1084

undefined1 * FUN_00016754(char *param_1)

{
  int iVar1;
  undefined1 *param4;
  void *__ptr;
  undefined1 *param4_00;
  size_t sVar2;
  size_t sVar3;
  int iVar4;
  undefined1 *puVar5;
  char cVar6;
  bool bVar7;
  stat sStack_898;
  char acStack_840 [2076];
  
  if (param_1 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'i';
    DAT_0003eb5c._3_1_ = 'n';
    DAT_0003eb60._0_1_ = 'v';
    DAT_0003eb60._1_1_ = 'a';
    DAT_0003eb60._2_1_ = 'l';
    DAT_0003eb60._3_1_ = 'i';
    DAT_0003eb64._0_1_ = 'd';
    DAT_0003eb64._1_1_ = ' ';
    DAT_0003eb64._2_1_ = 'p';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_1_ = 'r';
    DAT_0003eb68._1_1_ = 'a';
    DAT_0003eb68._2_1_ = 'm';
    DAT_0003eb68._3_1_ = 's';
    DAT_0003eb6c._0_1_ = 0;
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,acStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(acStack_840,"FILE >> ");
      dlt_user_log_write_string(acStack_840,"persadmin_get_folder_size");
      dlt_user_log_write_string(acStack_840,&DAT_0003eb5c);
      dlt_user_log_write_finish(acStack_840);
    }
  }
  else {
    iVar1 = FUN_000144bc(param_1,1);
    if (-1 < iVar1) {
      param4 = (undefined1 *)FUN_00015ef8(param_1,2,1);
      if ((int)param4 < 1) {
        if (((param4 != (undefined1 *)0x0) &&
            (snprintf((char *)&DAT_0003eb5c,0x200,
                      ": persadmin_list_folder_get_size(%s) failed err=(%X)",param_1,(uint)param4),
            DAT_00040268 != (char *)0x0)) &&
           (('\x01' < *DAT_00040268 &&
            (iVar1 = dlt_user_log_write_start(&DAT_00040260,acStack_840,2), 0 < iVar1)))) {
          dlt_user_log_write_string(acStack_840,"FILE >> ");
          dlt_user_log_write_string(acStack_840,"persadmin_get_folder_size");
          dlt_user_log_write_string(acStack_840,&DAT_0003eb5c);
          dlt_user_log_write_finish(acStack_840);
        }
      }
      else {
        __ptr = malloc((size_t)param4);
        if (__ptr != (void *)0x0) {
          param4_00 = (undefined1 *)FUN_00016100(param_1,__ptr,param4,2,1);
          if (param4 == param4_00) {
            strncpy(acStack_840,param_1,0x100);
            sVar2 = strlen(acStack_840);
            iVar1 = 0;
            puVar5 = (undefined1 *)0x0;
            cVar6 = acStack_840[sVar2 - 1];
            bVar7 = cVar6 != '/';
            sVar3 = sVar2;
            if (bVar7) {
              sVar3 = sVar2 + 1;
            }
            if (bVar7) {
              cVar6 = '/';
            }
            if (bVar7) {
              acStack_840[sVar2] = cVar6;
            }
            do {
              sVar2 = strlen((char *)((int)__ptr + iVar1));
              strncpy(acStack_840 + sVar3,(char *)((int)__ptr + iVar1),0x101 - sVar3);
              iVar4 = __xstat(3,acStack_840,&sStack_898);
              iVar1 = iVar1 + sVar2 + 1;
              if ((iVar4 != 0) || (puVar5 = puVar5 + sStack_898.st_size, sStack_898.st_size < 0)) {
                free(__ptr);
                return &DAT_ffec0001;
              }
            } while (iVar1 < (int)param4);
          }
          else {
            puVar5 = param4_00;
            if (-1 < (int)param4_00) {
              puVar5 = &DAT_ffec0001;
            }
            snprintf((char *)&DAT_0003eb5c,0x200,
                     ": persadmin_list_folder(%s) returned=(%d) - expected (%d)",param_1,
                     (int)param4_00,(int)param4);
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar1 = dlt_user_log_write_start(&DAT_00040260,acStack_840,2), 0 < iVar1)) {
              dlt_user_log_write_string(acStack_840,"FILE >> ");
              dlt_user_log_write_string(acStack_840,"persadmin_get_folder_size");
              dlt_user_log_write_string(acStack_840,&DAT_0003eb5c);
              dlt_user_log_write_finish(acStack_840);
            }
          }
          free(__ptr);
          return puVar5;
        }
        snprintf((char *)&DAT_0003eb5c,0x200,": malloc(%d) failed",(int)param4);
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,acStack_840,2), 0 < iVar1)) {
          dlt_user_log_write_string(acStack_840,"FILE >> ");
          dlt_user_log_write_string(acStack_840,"persadmin_get_folder_size");
          dlt_user_log_write_string(acStack_840,&DAT_0003eb5c);
          dlt_user_log_write_finish(acStack_840);
        }
        param4 = (undefined1 *)0xffecfffd;
      }
      return param4;
    }
    snprintf((char *)&DAT_0003eb5c,0x200,": Folder <<%s>> not found",param_1);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,acStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(acStack_840,"FILE >> ");
      dlt_user_log_write_string(acStack_840,"persadmin_get_folder_size");
      dlt_user_log_write_string(acStack_840,&DAT_0003eb5c);
      dlt_user_log_write_finish(acStack_840);
    }
  }
  return (undefined1 *)0xffecffff;
}



//==== FUN_00016b94 @ 00016b94 size=1340

undefined4 FUN_00016b94(char *param_1,char *param_2)

{
  __off_t __len;
  int iVar1;
  int iVar2;
  void *__s1;
  void *__s2;
  int iVar3;
  char *__format;
  stat sStack_898;
  undefined1 auStack_840 [2076];
  
  if (param_1 == (char *)0x0 && param_2 == (char *)0x0) {
    DAT_0003eb5c._0_1_ = ':';
    DAT_0003eb5c._1_1_ = ' ';
    DAT_0003eb5c._2_1_ = 'i';
    DAT_0003eb5c._3_1_ = 'n';
    DAT_0003eb60._0_1_ = 'v';
    DAT_0003eb60._1_1_ = 'a';
    DAT_0003eb60._2_1_ = 'l';
    DAT_0003eb60._3_1_ = 'i';
    DAT_0003eb64._0_1_ = 'd';
    DAT_0003eb64._1_1_ = ' ';
    DAT_0003eb64._2_1_ = 'p';
    DAT_0003eb64._3_1_ = 'a';
    DAT_0003eb68._0_1_ = 'r';
    DAT_0003eb68._1_1_ = 'a';
    DAT_0003eb68._2_1_ = 'm';
    DAT_0003eb68._3_1_ = 's';
    DAT_0003eb6c._0_1_ = 0;
    if (DAT_00040268 == (char *)0x0) {
      DAT_0003eb5c._0_1_ = ':';
      DAT_0003eb5c._1_1_ = ' ';
      DAT_0003eb5c._2_1_ = 'i';
      DAT_0003eb5c._3_1_ = 'n';
      DAT_0003eb60._0_1_ = 'v';
      DAT_0003eb60._1_1_ = 'a';
      DAT_0003eb60._2_1_ = 'l';
      DAT_0003eb60._3_1_ = 'i';
      DAT_0003eb64._0_1_ = 'd';
      DAT_0003eb64._1_1_ = ' ';
      DAT_0003eb64._2_1_ = 'p';
      DAT_0003eb64._3_1_ = 'a';
      DAT_0003eb68._0_1_ = 'r';
      DAT_0003eb68._1_1_ = 'a';
      DAT_0003eb68._2_1_ = 'm';
      DAT_0003eb68._3_1_ = 's';
      DAT_0003eb6c._0_1_ = 0;
      return 0;
    }
    if (*DAT_00040268 < '\x02') {
      DAT_0003eb5c._0_1_ = ':';
      DAT_0003eb5c._1_1_ = ' ';
      DAT_0003eb5c._2_1_ = 'i';
      DAT_0003eb5c._3_1_ = 'n';
      DAT_0003eb60._0_1_ = 'v';
      DAT_0003eb60._1_1_ = 'a';
      DAT_0003eb60._2_1_ = 'l';
      DAT_0003eb60._3_1_ = 'i';
      DAT_0003eb64._0_1_ = 'd';
      DAT_0003eb64._1_1_ = ' ';
      DAT_0003eb64._2_1_ = 'p';
      DAT_0003eb64._3_1_ = 'a';
      DAT_0003eb68._0_1_ = 'r';
      DAT_0003eb68._1_1_ = 'a';
      DAT_0003eb68._2_1_ = 'm';
      DAT_0003eb68._3_1_ = 's';
      DAT_0003eb6c._0_1_ = 0;
      return 0;
    }
    iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
    if (iVar1 < 1) {
      return 0;
    }
    dlt_user_log_write_string(auStack_840,"FILE >> ");
    dlt_user_log_write_string(auStack_840,"persadmin_check_for_same_file_content");
    dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_840);
    return 0;
  }
  iVar1 = FUN_000144bc(param_1,0);
  iVar2 = FUN_000144bc(param_2,0);
  if (iVar1 < 0 && iVar2 < 0) {
    snprintf((char *)&DAT_0003eb5c,0x200,":WARNING both <%s> and <%s> not found",param_1,param_2);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"FILE >> ");
      dlt_user_log_write_string(auStack_840,"persadmin_check_for_same_file_content");
      dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_840);
    }
    return 1;
  }
  memset(&sStack_898,0,0x58);
  iVar1 = __xstat(3,param_1,&sStack_898);
  __len = sStack_898.st_size;
  if (iVar1 == 0) {
    memset(&sStack_898,0,0x58);
    iVar1 = __xstat(3,param_2,&sStack_898);
    if (iVar1 == 0) {
      if (__len >> 0x1f != sStack_898.st_size >> 0x1f || __len != sStack_898.st_size) {
        return 0;
      }
      iVar1 = open(param_1,0);
      if (-1 < iVar1) {
        iVar2 = open(param_2,0);
        if (iVar2 < 0) {
          snprintf((char *)&DAT_0003eb5c,0x200,":Failed opening file <%s>",param_2);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_840,"FILE >> ");
            dlt_user_log_write_string(auStack_840,"persadmin_check_for_same_file_content");
            dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
            dlt_user_log_write_finish(auStack_840);
          }
          close(iVar1);
          return 0;
        }
        __s1 = mmap((void *)0x0,__len,1,2,iVar1,0);
        if (__s1 == (void *)0xffffffff) {
          snprintf((char *)&DAT_0003eb5c,0x200,":Failed mapping file <%s>",param_1);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar3)) {
            dlt_user_log_write_string(auStack_840,"FILE >> ");
            dlt_user_log_write_string(auStack_840,"persadmin_check_for_same_file_content");
            dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        else {
          __s2 = mmap((void *)0x0,__len,1,2,iVar2,0);
          if (__s2 == (void *)0xffffffff) {
            snprintf((char *)&DAT_0003eb5c,0x200,":Failed mapping file <%s>",param_2);
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar3)) {
              dlt_user_log_write_string(auStack_840,"FILE >> ");
              dlt_user_log_write_string(auStack_840,"persadmin_check_for_same_file_content");
              dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          else {
            iVar3 = memcmp(__s1,__s2,__len);
            if (iVar3 == 0) {
              munmap(__s1,__len);
              munmap(__s2,__len);
              close(iVar1);
              close(iVar2);
              return 1;
            }
            munmap(__s1,__len);
            __s1 = __s2;
          }
          munmap(__s1,__len);
        }
        close(iVar1);
        close(iVar2);
        return 0;
      }
      __format = ":Failed opening file <%s>";
      param_2 = param_1;
    }
    else {
      __format = ":failed to get size for <%s>";
    }
  }
  else {
    __format = ":failed to get size for <%s>";
    param_2 = param_1;
  }
  snprintf((char *)&DAT_0003eb5c,0x200,__format,param_2);
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_840,"FILE >> ");
    dlt_user_log_write_string(auStack_840,"persadmin_check_for_same_file_content");
    dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_840);
  }
  return 0;
}



//==== FUN_000170d4 @ 000170d4 size=764

undefined1 *
FUN_000170d4(char *param_1,char *param_2,char *param_3,int param_4,char param_5,__mode_t param_6)

{
  int iVar1;
  passwd *ppVar2;
  group *pgVar3;
  undefined1 *puVar4;
  int *piVar5;
  char *pcVar6;
  __gid_t __group;
  __uid_t __owner;
  stat sStack_888;
  undefined1 auStack_830 [2072];
  
  if ((param_2 == (char *)0x0 || param_1 == (char *)0x0) || (param_3 == (char *)0x0)) {
    return (undefined1 *)0xffecffff;
  }
  iVar1 = __lxstat(3,param_1,&sStack_888);
  if (iVar1 != 0) {
    piVar5 = __errno_location();
    pcVar6 = strerror(*piVar5);
    snprintf((char *)&DAT_0003eb5c,0x200,": lstat(%s) errno=<%s>",param_1,pcVar6);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"FILE >> ");
      dlt_user_log_write_string(auStack_830,"persadmin_setAccessRightsForFile");
      dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_830);
    }
    return (undefined1 *)0xffecfffb;
  }
  if (param_4 == 1) {
    __owner = strtol(param_2,(char **)0x0,10);
    if (param_5 != '\x01') goto LAB_00017140;
LAB_00017258:
    __group = strtol(param_3,(char **)0x0,10);
    puVar4 = (undefined1 *)FUN_000146b8(param_1);
    if (puVar4 != (undefined1 *)0x0) goto LAB_00017164;
LAB_0001727c:
    iVar1 = chmod(param_1,param_6);
    if (iVar1 < 0) {
      piVar5 = __errno_location();
      pcVar6 = strerror(*piVar5);
      snprintf((char *)&DAT_0003eb5c,0x200,": chmod(<%s>, %o) errno=<%s>",param_1,param_6,pcVar6);
      goto LAB_000171b4;
    }
  }
  else {
    ppVar2 = getpwnam(param_2);
    if (ppVar2 == (passwd *)0x0) {
      piVar5 = __errno_location();
      pcVar6 = strerror(*piVar5);
      snprintf((char *)&DAT_0003eb5c,0x200,": getpwnam(%s) errno=<%s>",param_2,pcVar6);
      goto LAB_000171b4;
    }
    __owner = ppVar2->pw_uid;
    if (param_5 == '\x01') goto LAB_00017258;
LAB_00017140:
    pgVar3 = getgrnam(param_3);
    if (pgVar3 == (group *)0x0) {
      piVar5 = __errno_location();
      pcVar6 = strerror(*piVar5);
      snprintf((char *)&DAT_0003eb5c,0x200,": getgrnam(%s) errno=<%s>",param_3,pcVar6);
      goto LAB_000171b4;
    }
    __group = pgVar3->gr_gid;
    puVar4 = (undefined1 *)FUN_000146b8(param_1);
    if (puVar4 == (undefined1 *)0x0) goto LAB_0001727c;
LAB_00017164:
    if ((int)puVar4 < 0) {
      return puVar4;
    }
  }
  iVar1 = lchown(param_1,__owner,__group);
  if (-1 < iVar1) {
    return puVar4;
  }
  piVar5 = __errno_location();
  pcVar6 = strerror(*piVar5);
  snprintf((char *)&DAT_0003eb5c,0x200,": lchown(<%s>, %d, %d) errno=<%s>",param_1,__owner,__group,
           pcVar6);
LAB_000171b4:
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"FILE >> ");
    dlt_user_log_write_string(auStack_830,"persadmin_setAccessRightsForFile");
    dlt_user_log_write_string(auStack_830,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_830);
  }
  return &DAT_ffec0001;
}



//==== FUN_000173d4 @ 000173d4 size=1096

undefined1 *
FUN_000173d4(char *param_1,char *param_2,char *param_3,int param_4,char param_5,__mode_t param_6)

{
  int iVar1;
  passwd *ppVar2;
  group *pgVar3;
  undefined1 *puVar4;
  void *__ptr;
  undefined1 *puVar5;
  size_t sVar6;
  int iVar7;
  int *piVar8;
  char *pcVar9;
  __uid_t __owner;
  __gid_t __group;
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  if ((param_2 == (char *)0x0 || param_1 == (char *)0x0) || (param_3 == (char *)0x0)) {
    return (undefined1 *)0xffecffff;
  }
  iVar1 = FUN_000144bc(param_1,1);
  if (iVar1 < 0) {
    return (undefined1 *)0xffecfffb;
  }
  if (param_4 == 1) {
    __owner = strtol(param_2,(char **)(uint)(param_2 == (char *)0x0 || param_1 == (char *)0x0),10);
    if (param_5 != '\x01') goto LAB_00017444;
LAB_00017560:
    __group = strtol(param_3,(char **)0x0,10);
    puVar4 = (undefined1 *)FUN_000146b8(param_1);
    if (puVar4 != (undefined1 *)0x0) goto LAB_00017468;
LAB_00017584:
    iVar1 = chmod(param_1,param_6);
    if (iVar1 < 0) {
      piVar8 = __errno_location();
      pcVar9 = strerror(*piVar8);
      snprintf((char *)&DAT_0003eb5c,0x200,": chmod(<%s>, %o) errno=<%s>",param_1,param_6,pcVar9);
      goto LAB_000175cc;
    }
  }
  else {
    ppVar2 = getpwnam(param_2);
    if (ppVar2 == (passwd *)0x0) {
      piVar8 = __errno_location();
      pcVar9 = strerror(*piVar8);
      snprintf((char *)&DAT_0003eb5c,0x200,": getpwnam(%s) errno=<%s>",param_2,pcVar9);
      goto LAB_000175cc;
    }
    __owner = ppVar2->pw_uid;
    if (param_5 == '\x01') goto LAB_00017560;
LAB_00017444:
    pgVar3 = getgrnam(param_3);
    if (pgVar3 == (group *)0x0) {
      piVar8 = __errno_location();
      pcVar9 = strerror(*piVar8);
      snprintf((char *)&DAT_0003eb5c,0x200,": getgrnam(%s) errno=<%s>",param_3,pcVar9);
      goto LAB_000175cc;
    }
    __group = pgVar3->gr_gid;
    puVar4 = (undefined1 *)FUN_000146b8(param_1);
    if (puVar4 == (undefined1 *)0x0) goto LAB_00017584;
LAB_00017468:
    if ((int)puVar4 < 0) {
      return puVar4;
    }
  }
  iVar1 = lchown(param_1,__owner,__group);
  if (-1 < iVar1) {
    puVar4 = (undefined1 *)FUN_00015ef8(param_1,0,1);
    if (0 < (int)puVar4) {
      __ptr = malloc((size_t)puVar4);
      if (__ptr == (void *)0x0) {
        puVar4 = (undefined1 *)0xffecfffd;
      }
      else {
        puVar5 = (undefined1 *)FUN_00016100(param_1,__ptr,puVar4,0,1);
        if (-1 < (int)puVar5) {
          iVar1 = 0;
          do {
            sVar6 = strlen((char *)((int)__ptr + iVar1));
            snprintf(acStack_940,0x100,"%s/%s",param_1,(char *)((int)__ptr + iVar1));
            puVar5 = (undefined1 *)FUN_000146b8(acStack_940);
            if (puVar5 == (undefined1 *)0x0) {
              iVar7 = chmod(acStack_940,param_6);
              if (-1 < iVar7) goto LAB_00017658;
              piVar8 = __errno_location();
              pcVar9 = strerror(*piVar8);
              snprintf((char *)&DAT_0003eb5c,0x200,": chmod(<%s>, %o) errno=<%s>",acStack_940,
                       param_6,pcVar9);
LAB_000176cc:
              if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                 (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
                dlt_user_log_write_string(auStack_840,"FILE >> ");
                dlt_user_log_write_string(auStack_840,"persadmin_setAccessRightsForFolderRecursive")
                ;
                dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
                dlt_user_log_write_finish(auStack_840);
              }
              puVar5 = &DAT_ffec0001;
              break;
            }
            if ((int)puVar5 < 0) break;
LAB_00017658:
            iVar7 = lchown(acStack_940,__owner,__group);
            iVar1 = iVar1 + sVar6 + 1;
            if (iVar7 < 0) {
              piVar8 = __errno_location();
              pcVar9 = strerror(*piVar8);
              snprintf((char *)&DAT_0003eb5c,0x200,": lchown(<%s>, %d, %d) errno=<%s>",acStack_940,
                       __owner,__group,pcVar9);
              goto LAB_000176cc;
            }
          } while (iVar1 < (int)puVar4);
        }
        puVar4 = puVar5;
        if (__ptr != (void *)0x0) {
          free(__ptr);
          return puVar5;
        }
      }
    }
    return puVar4;
  }
  piVar8 = __errno_location();
  pcVar9 = strerror(*piVar8);
  snprintf((char *)&DAT_0003eb5c,0x200,": lchown(<%s>, %d, %d) errno=<%s>",param_1,__owner,__group,
           pcVar9);
LAB_000175cc:
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_840,"FILE >> ");
    dlt_user_log_write_string(auStack_840,"persadmin_setAccessRightsForFolderRecursive");
    dlt_user_log_write_string(auStack_840,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_840);
  }
  return &DAT_ffec0001;
}



//==== FUN_00017820 @ 00017820 size=868

undefined1 * FUN_00017820(char *param_1)

{
  char *pcVar1;
  char *__fd;
  int iVar2;
  int iVar3;
  char *pcVar4;
  char *pcVar5;
  int *piVar6;
  char *__format;
  undefined1 *puVar7;
  char acStack_938 [256];
  undefined1 auStack_838 [2076];
  
  snprintf(acStack_938,0xff,"%s",param_1);
  pcVar1 = dirname(acStack_938);
  __fd = (char *)open(param_1,0);
  if ((int)__fd < 0) {
    piVar6 = __errno_location();
    pcVar5 = strerror(*piVar6);
    __format = ":open(%s) errno=<%s>";
    pcVar4 = param_1;
LAB_00017984:
    snprintf((char *)&DAT_0003eb5c,0x200,__format,pcVar4,pcVar5);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"persadmin_syncFile");
      dlt_user_log_write_string(auStack_838,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_838);
    }
    puVar7 = &DAT_ffec0001;
  }
  else {
    iVar2 = fsync((int)__fd);
    if (iVar2 < 0) {
      piVar6 = __errno_location();
      pcVar5 = strerror(*piVar6);
      __format = ":fsync(%d) errno=<%s>";
      pcVar4 = __fd;
      goto LAB_00017984;
    }
    puVar7 = (undefined1 *)0x0;
  }
  iVar2 = open(pcVar1,0x4000);
  if (iVar2 < 0) {
    piVar6 = __errno_location();
    pcVar4 = strerror(*piVar6);
    snprintf((char *)&DAT_0003eb5c,0x200,":open(%s) errno=<%s>",pcVar1,pcVar4);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"persadmin_syncFile");
      dlt_user_log_write_string(auStack_838,&DAT_0003eb5c);
      dlt_user_log_write_finish(auStack_838);
    }
    puVar7 = &DAT_ffec0001;
  }
  else {
    iVar3 = fsync(iVar2);
    if (iVar3 < 0) {
      piVar6 = __errno_location();
      pcVar1 = strerror(*piVar6);
      snprintf((char *)&DAT_0003eb5c,0x200,":fsync(%d) errno=<%s>",iVar2,pcVar1);
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_838,"persadmin_syncFile");
        dlt_user_log_write_string(auStack_838,&DAT_0003eb5c);
        dlt_user_log_write_finish(auStack_838);
      }
      puVar7 = &DAT_ffec0001;
    }
    close(iVar2);
  }
  if (-1 < (int)__fd) {
    close((int)__fd);
  }
  if (puVar7 == (undefined1 *)0x0) {
    snprintf((char *)&DAT_0003eb5c,0x200,"- %s %s",param_1,"synced ");
    if (DAT_00040268 == (char *)0x0) {
      return (undefined1 *)0x0;
    }
    if (*DAT_00040268 < '\x06') {
      return (undefined1 *)0x0;
    }
  }
  else {
    snprintf((char *)&DAT_0003eb5c,0x200,"- %s %s",param_1," failed to sync ");
    if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_00017940;
  }
  iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838);
  if (0 < iVar2) {
    dlt_user_log_write_string(auStack_838,"persadmin_syncFile");
    dlt_user_log_write_string(auStack_838,&DAT_0003eb5c);
    dlt_user_log_write_finish(auStack_838);
  }
LAB_00017940:
  if (puVar7 == (undefined1 *)0x0) {
    return (undefined1 *)0x0;
  }
  return &DAT_ffec0001;
}



//==== FUN_00017b88 @ 00017b88 size=1080

undefined4 FUN_00017b88(int param_1,int param_2,uint param_3)

{
  int *piVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 auStack_830 [2072];
  
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar2)) {
    dlt_user_log_write_string
              (auStack_830,"PersistenceAdminRequestCompleted called by client with ID :");
    dlt_user_log_write_int(auStack_830,param_1);
    dlt_user_log_write_string(auStack_830,"for request with ID :");
    dlt_user_log_write_int(auStack_830,param_2);
    dlt_user_log_write_string(auStack_830,"with status :");
    dlt_user_log_write_uint(auStack_830,param_3);
    dlt_user_log_write_finish(auStack_830);
  }
  iVar2 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
  if (iVar2 != 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"Failed to lock client list mutex.");
      dlt_user_log_write_finish(auStack_830);
    }
    return 0xffeb0001;
  }
  piVar1 = DAT_0003ed7c;
  if (param_2 == DAT_0003ed78) {
    for (; piVar1 != (int *)0x0; piVar1 = (int *)piVar1[5]) {
      if (*piVar1 == param_1) {
        if ((DAT_0003ed80 & piVar1[2]) == 0) {
          if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,3), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_830,"Invalid client confirmed the request.");
            dlt_user_log_write_int32(auStack_830,*piVar1);
            dlt_user_log_write_string(auStack_830,"registered with flags");
            dlt_user_log_write_uint32(auStack_830,piVar1[2]);
            dlt_user_log_write_finish(auStack_830);
          }
LAB_00017d48:
          uVar3 = 0;
          goto LAB_00017c64;
        }
        if ((param_3 & 0x8000) == 0) {
          if ((((DAT_0003ed80 & 1) == 0) || ((piVar1[2] & 1U) == 0)) || ((param_3 & 1) != 0)) {
            *(undefined1 *)((int)piVar1 + 0x11) = 1;
            goto LAB_00017d48;
          }
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
            dlt_user_log_write_string
                      (auStack_830,"PersAdminRequestCompleted called by client with ID :");
            dlt_user_log_write_int(auStack_830,*piVar1);
            dlt_user_log_write_string(auStack_830,"reported an invalid status.");
            dlt_user_log_write_finish(auStack_830);
          }
        }
        else if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
          dlt_user_log_write_string
                    (auStack_830,"PersAdminRequestCompleted called by client with ID :");
          dlt_user_log_write_int(auStack_830,*piVar1);
          dlt_user_log_write_string(auStack_830,"reported the error code:");
          dlt_user_log_write_uint8(auStack_830,param_3 & 0xff);
          dlt_user_log_write_finish(auStack_830);
        }
        DAT_0003ed74 = 0;
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_830,"Request confirmation call failed for client ID :");
          dlt_user_log_write_int(auStack_830,*piVar1);
          dlt_user_log_write_finish(auStack_830);
        }
        goto LAB_00017dac;
      }
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"Invalid client confirmed the request. ID :");
      dlt_user_log_write_int(auStack_830,uRam00000000);
      dlt_user_log_write_finish(auStack_830);
    }
LAB_00017dac:
    uVar3 = 0xffeb0001;
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,5), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_830,
                 "PersistenceAdminRequestCompleted ignored notification with different RequestId.");
      dlt_user_log_write_finish(auStack_830);
    }
    uVar3 = 0xffebffff;
  }
LAB_00017c64:
  pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
  return uVar3;
}



//==== FUN_00017fc0 @ 00017fc0 size=480

undefined4 FUN_00017fc0(int param_1)

{
  int iVar1;
  int *piVar2;
  int *__ptr;
  undefined4 uVar3;
  undefined1 auStack_828 [2076];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
  if (iVar1 != 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"Failed to lock client list mutex.");
      dlt_user_log_write_finish(auStack_828);
    }
    return 0xffeb0001;
  }
  if (DAT_0003ed84 == '\x01') {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"Client un-register call blocked for client with ID :");
      dlt_user_log_write_int(auStack_828,param_1);
      dlt_user_log_write_finish(auStack_828);
    }
    uVar3 = 0xffeb0001;
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"Un-registering client with ID :");
      dlt_user_log_write_int(auStack_828,param_1);
      dlt_user_log_write_finish(auStack_828);
    }
    if (DAT_0003ed7c != (int *)0x0) {
      piVar2 = DAT_0003ed7c;
      if (*DAT_0003ed7c == param_1) {
        __ptr = DAT_0003ed7c;
        DAT_0003ed7c = (int *)DAT_0003ed7c[5];
LAB_000180e0:
        if ((void *)__ptr[1] != (void *)0x0) {
          free((void *)__ptr[1]);
        }
        free(__ptr);
      }
      else {
        while (__ptr = (int *)piVar2[5], __ptr != (int *)0x0) {
          if (*__ptr == param_1) {
            piVar2[5] = __ptr[5];
            goto LAB_000180e0;
          }
          piVar2 = __ptr;
        }
      }
    }
    uVar3 = 0;
  }
  pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
  return uVar3;
}



//==== FUN_000181a0 @ 000181a0 size=884

undefined4 FUN_000181a0(char *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 *__ptr;
  size_t sVar2;
  char *param0;
  undefined4 *puVar3;
  undefined4 local_844;
  undefined1 auStack_840 [2076];
  
  if (param_1 == (char *)0x0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_840,"Invalid params received in PCL client registration callback.");
      dlt_user_log_write_finish(auStack_840);
    }
    return 0xffebffff;
  }
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
  if (iVar1 != 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"Failed to lock mutex.");
      dlt_user_log_write_finish(auStack_840);
    }
    return 0xffeb0001;
  }
  if (DAT_0003ed84 == '\x01') {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"Client registration failed for client with ID :");
      dlt_user_log_write_int(auStack_840,param_2);
      dlt_user_log_write_finish(auStack_840);
    }
    local_844 = 0xffeb0001;
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"Registering client with ID :");
      dlt_user_log_write_int(auStack_840,param_2);
      dlt_user_log_write_finish(auStack_840);
    }
    if ((DAT_0003ed7c == (undefined4 *)0x0) ||
       (puVar3 = (undefined4 *)DAT_0003ed7c[5], (undefined4 *)DAT_0003ed7c[5] == (undefined4 *)0x0))
    {
      puVar3 = DAT_0003ed7c;
    }
    else {
      while ((undefined4 *)puVar3[5] != (undefined4 *)0x0) {
        puVar3 = (undefined4 *)puVar3[5];
      }
    }
    __ptr = malloc(0x18);
    if (__ptr == (undefined4 *)0x0) {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"Error allocating memory for client info data.");
        dlt_user_log_write_finish(auStack_840);
      }
      local_844 = 0xffebfffa;
    }
    else {
      *__ptr = 0;
      __ptr[1] = 0;
      __ptr[2] = 0;
      __ptr[3] = 0;
      __ptr[4] = 0;
      __ptr[5] = 0;
      local_844 = 0;
      sVar2 = strlen(param_1);
      *__ptr = param_2;
      __ptr[3] = param_4;
      __ptr[2] = param_3;
      param0 = malloc(sVar2 + 1);
      __ptr[1] = param0;
      if (param0 == (char *)0x0) {
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_840,"Error allocating memory for application name.");
          dlt_user_log_write_finish(auStack_840);
        }
        free(__ptr);
        local_844 = 0xffebfffa;
      }
      else {
        snprintf(param0,sVar2 + 1,"%s",param_1);
        if (DAT_0003ed7c == (undefined4 *)0x0) {
          local_844 = 0;
          DAT_0003ed7c = __ptr;
        }
        else {
          puVar3[5] = __ptr;
        }
      }
    }
  }
  pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
  return local_844;
}



//==== FUN_00018514 @ 00018514 size=528

undefined4 FUN_00018514(undefined4 param_1,undefined4 param_2,undefined4 *param_3)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_828 [2072];
  
  iVar1 = persIpcSendRequestToPCL(*param_3,param_2,param_1);
  if (iVar1 == 0x140001 || iVar1 == 0) {
    if (iVar1 == 0) {
      *(undefined1 *)((int)param_3 + 0x11) = 1;
    }
    if (DAT_00040268 == (char *)0x0) {
      uVar2 = 0;
    }
    else {
      if (('\x04' < *DAT_00040268) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,5), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"Notified client with ID :");
        dlt_user_log_write_int(auStack_828,*param_3);
        dlt_user_log_write_string(auStack_828,"Flags=");
        dlt_user_log_write_int(auStack_828,param_1);
        dlt_user_log_write_string(auStack_828,"RequestId=");
        dlt_user_log_write_int(auStack_828,param_2);
        dlt_user_log_write_finish(auStack_828);
      }
      uVar2 = 0;
    }
  }
  else if (iVar1 == -0x1400ff) {
    if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,3), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"Failed to notify client with ID :");
      dlt_user_log_write_int(auStack_828,*param_3);
      dlt_user_log_write_string(auStack_828,".Client not available.");
      dlt_user_log_write_finish(auStack_828);
    }
    uVar2 = 0;
    *(undefined1 *)((int)param_3 + 0x11) = 1;
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_828,"PersistenceAdminRequest call failed for client with ID :");
      dlt_user_log_write_int(auStack_828,*param_3);
      dlt_user_log_write_string(auStack_828,"Flags=");
      dlt_user_log_write_int(auStack_828,param_1);
      dlt_user_log_write_string(auStack_828,"RequestId=");
      dlt_user_log_write_int(auStack_828,param_2);
      dlt_user_log_write_finish(auStack_828);
    }
    uVar2 = 0xffeb0001;
  }
  *(undefined1 *)(param_3 + 4) = 1;
  return uVar2;
}



//==== FUN_00018724 @ 00018724 size=1636

int FUN_00018724(char *param_1,uint param_2,int param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  char *pcVar4;
  undefined4 *puVar5;
  uint uVar6;
  char cVar7;
  bool bVar8;
  char cVar9;
  int iVar10;
  bool bVar11;
  timespec local_848;
  undefined4 local_840 [2];
  uint local_838;
  undefined4 local_834;
  undefined1 local_830;
  char local_82f;
  
  uVar1 = DAT_0003ed80;
  DAT_0003ed80 = param_2;
  if (param_1 == (char *)0x0) {
    iVar2 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
    if (iVar2 == 0) {
      iVar2 = DAT_0003ed78 + 1;
      DAT_0003ed78 = iVar2;
      if (DAT_0003ed7c != (undefined4 *)0x0) {
        puVar5 = DAT_0003ed7c;
        do {
          local_840[0] = *puVar5;
          local_838 = puVar5[2];
          local_834 = puVar5[3];
          *(undefined1 *)(puVar5 + 4) = 0;
          *(undefined1 *)((int)puVar5 + 0x11) = 0;
          local_830 = 0;
          local_82f = '\0';
          pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
          if (((param_2 & local_838) != 0) &&
             (iVar10 = FUN_00018514(param_2,iVar2,local_840), iVar10 != 0)) goto LAB_00018bcc;
          pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
          if (local_82f == '\x01') {
            *(undefined1 *)((int)puVar5 + 0x11) = 1;
          }
          *(undefined1 *)(puVar5 + 4) = local_830;
          puVar5 = (undefined4 *)puVar5[5];
        } while (puVar5 != (undefined4 *)0x0);
      }
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
      goto LAB_00018848;
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,local_840,2), 0 < iVar2)) {
      dlt_user_log_write_string(local_840,"Failed to lock clients list mutex.");
      dlt_user_log_write_finish(local_840);
    }
    iVar10 = -0x14ffff;
LAB_00018bcc:
    if (DAT_00040268 == (char *)0x0) {
      DAT_0003ed80 = uVar1;
      return iVar10;
    }
    if (*DAT_00040268 < '\x02') {
      DAT_0003ed80 = uVar1;
      return iVar10;
    }
    iVar2 = dlt_user_log_write_start(&DAT_00040260,local_840,2);
    if (iVar2 < 1) {
      DAT_0003ed80 = uVar1;
      return iVar10;
    }
    pcVar4 = "Failed notifying registered clients with error code : ";
    goto LAB_00018a14;
  }
  iVar2 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
  if (iVar2 == 0) {
    iVar2 = DAT_0003ed78 + 1;
    DAT_0003ed78 = iVar2;
    if (DAT_0003ed7c == (undefined4 *)0x0) {
      iVar10 = 0;
LAB_00018b58:
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
    }
    else {
      bVar8 = true;
      iVar10 = 0;
      puVar5 = DAT_0003ed7c;
      do {
        while( true ) {
          *(undefined1 *)(puVar5 + 4) = 0;
          *(undefined1 *)((int)puVar5 + 0x11) = 0;
          iVar3 = strcmp(param_1,(char *)puVar5[1]);
          if (iVar3 == 0) break;
LAB_00018798:
          puVar5 = (undefined4 *)puVar5[5];
          if (puVar5 == (undefined4 *)0x0) goto LAB_00018838;
        }
        local_840[0] = *puVar5;
        local_838 = puVar5[2];
        local_834 = puVar5[3];
        bVar8 = true;
        local_830 = 0;
        local_82f = '\0';
        pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
        if (((param_2 & local_838) != 0) &&
           (iVar10 = FUN_00018514(param_2,iVar2,local_840), iVar10 != 0)) {
          bVar8 = false;
          goto LAB_00018798;
        }
        pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
        iVar10 = 0;
        *(undefined1 *)(puVar5 + 4) = local_830;
        if (local_82f != '\x01') goto LAB_00018798;
        *(undefined1 *)((int)puVar5 + 0x11) = 1;
        puVar5 = (undefined4 *)puVar5[5];
        iVar10 = 0;
        bVar8 = true;
      } while (puVar5 != (undefined4 *)0x0);
LAB_00018838:
      if (bVar8) goto LAB_00018b58;
    }
    if (iVar10 == 0) {
LAB_00018848:
      if (param_3 == 1) {
        local_848.tv_nsec = 5000000;
        uVar6 = 0;
        bVar8 = false;
        local_848.tv_sec = 0;
        bVar11 = true;
        cVar7 = '\x01';
        cVar9 = '\x01';
        while (DAT_0003ed74 = cVar9, bVar11) {
          iVar2 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
          if (iVar2 != 0) {
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar2 = dlt_user_log_write_start(&DAT_00040260,local_840,2), 0 < iVar2)) {
              dlt_user_log_write_string(local_840,"Failed to lock mutex.");
              dlt_user_log_write_finish(local_840);
            }
            iVar10 = -0x14ffff;
            cVar9 = cVar7;
            cVar7 = '\x01';
            if (bVar8) goto LAB_00018ab0;
LAB_0001890c:
            if (((cVar9 == '\x01') && (DAT_00040268 != (char *)0x0)) &&
               (('\x03' < *DAT_00040268 &&
                (iVar2 = dlt_user_log_write_start(&DAT_00040260,local_840,4), 0 < iVar2)))) {
              dlt_user_log_write_string(local_840,"Notified all registered clients.");
              dlt_user_log_write_finish(local_840);
            }
            if (iVar10 == 0) {
              return 0;
            }
            if (DAT_00040268 == (char *)0x0) {
              DAT_0003ed80 = uVar1;
              return iVar10;
            }
            if (*DAT_00040268 < '\x02') {
              DAT_0003ed80 = uVar1;
              return iVar10;
            }
            iVar2 = dlt_user_log_write_start(&DAT_00040260,local_840,2);
            if (iVar2 < 1) {
              DAT_0003ed80 = uVar1;
              return iVar10;
            }
            pcVar4 = "Failed waiting for notified clients with error code : ";
            goto LAB_00018a14;
          }
          puVar5 = DAT_0003ed7c;
          if (DAT_0003ed7c != (undefined4 *)0x0) {
            do {
              if ((*(char *)(puVar5 + 4) != '\0') && (*(char *)((int)puVar5 + 0x11) != '\x01')) {
                if ((uint)puVar5[3] < uVar6) {
                  if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
                     (iVar2 = dlt_user_log_write_start(&DAT_00040260,local_840,3), 0 < iVar2)) {
                    dlt_user_log_write_string
                              (local_840,"Timeout when trying to notify client with ID :");
                    dlt_user_log_write_int(local_840,*puVar5);
                    dlt_user_log_write_string(local_840," and timeout = ");
                    dlt_user_log_write_uint(local_840,puVar5[3]);
                    dlt_user_log_write_finish(local_840);
                  }
                  cVar9 = '\0';
                  *(undefined1 *)((int)puVar5 + 0x11) = 1;
                }
                else {
                  cVar9 = '\0';
                }
                goto LAB_00018aac;
              }
              puVar5 = (undefined4 *)puVar5[5];
            } while (puVar5 != (undefined4 *)0x0);
            cVar9 = '\x01';
          }
LAB_00018aac:
          iVar10 = 0;
          cVar7 = cVar9;
LAB_00018ab0:
          pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
          if (cVar7 != '\0') goto LAB_0001890c;
          if (DAT_0003ed74 == '\x01') {
            nanosleep(&local_848,(timespec *)0x0);
            uVar6 = uVar6 + 5;
          }
          bVar8 = true;
          cVar7 = '\0';
          bVar11 = DAT_0003ed74 == '\x01';
          cVar9 = DAT_0003ed74;
        }
      }
      return 0;
    }
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,local_840,2), 0 < iVar2)) {
      dlt_user_log_write_string(local_840,"Failed to lock mutex.");
      dlt_user_log_write_finish(local_840);
    }
    iVar10 = -0x14ffff;
  }
  if (DAT_00040268 == (char *)0x0) {
    DAT_0003ed80 = uVar1;
    return iVar10;
  }
  if (*DAT_00040268 < '\x02') {
    DAT_0003ed80 = uVar1;
    return iVar10;
  }
  iVar2 = dlt_user_log_write_start(&DAT_00040260,local_840,2);
  if (iVar2 < 1) {
    DAT_0003ed80 = uVar1;
    return iVar10;
  }
  dlt_user_log_write_string(local_840,"Failed to notify application :");
  dlt_user_log_write_string(local_840,param_1);
  pcVar4 = "with error code:";
LAB_00018a14:
  dlt_user_log_write_string(local_840,pcVar4);
  dlt_user_log_write_int(local_840,iVar10);
  dlt_user_log_write_finish(local_840);
  DAT_0003ed80 = uVar1;
  return iVar10;
}



//==== FUN_00018d88 @ 00018d88 size=240

int FUN_00018d88(void)

{
  int iVar1;
  int iVar2;
  code *local_82c;
  code *local_828;
  code *local_824;
  undefined1 auStack_820 [2072];
  
  local_82c = FUN_000181a0;
  local_828 = FUN_00017fc0;
  local_824 = FUN_00017b88;
  iVar1 = persIpcInitPAS(&local_82c);
  if (iVar1 == 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_820,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_820,"Successfully established IPC protocol for PAS.");
      dlt_user_log_write_finish(auStack_820);
    }
  }
  else if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
          (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_820,2), 0 < iVar2)) {
    dlt_user_log_write_string
              (auStack_820,"Failed to establish IPC protocol for PAS with error code");
    dlt_user_log_write_int(auStack_820,iVar1);
    dlt_user_log_write_finish(auStack_820);
  }
  return iVar1;
}



//==== FUN_00018e78 @ 00018e78 size=284

undefined4 FUN_00018e78(void)

{
  int iVar1;
  void *__ptr;
  void *pvVar2;
  undefined1 auStack_828 [2076];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
  if (iVar1 == 0) {
    __ptr = DAT_0003ed7c;
    if (DAT_0003ed7c != (void *)0x0) {
      do {
        pvVar2 = *(void **)((int)__ptr + 0x14);
        free(__ptr);
        __ptr = pvVar2;
      } while (pvVar2 != (void *)0x0);
      DAT_0003ed7c = (void *)0x0;
    }
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
  }
  else {
    if (DAT_00040268 == (char *)0x0) {
      return 0;
    }
    if (*DAT_00040268 < '\x03') {
      return 0;
    }
    iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,3);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"Failed to lock client list mutex.");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  if (((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x04')) ||
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), iVar1 < 1)) {
    return 0;
  }
  dlt_user_log_write_string(auStack_828,"IPC protocol for PAS de-initialized.");
  dlt_user_log_write_finish(auStack_828);
  return 0;
}



//==== FUN_00018fa8 @ 00018fa8 size=808

int FUN_00018fa8(int param_1)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_830 [2072];
  
  if ((DAT_0003ed88 & 1) == 0) {
    if (param_1 == 0) {
      iVar2 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
      if (iVar2 == 0) {
        DAT_0003ed84 = 1;
        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_830,"DBus client registration blocked.");
          dlt_user_log_write_finish(auStack_830);
        }
        pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
      }
      else if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
              (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"Failed to lock mutex.");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    DAT_0003ed88 = 1;
    iVar2 = FUN_00018724(param_1,1,1);
    if (iVar2 != 0) {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"Lock request failed with error code : ");
        dlt_user_log_write_int(auStack_830,iVar2);
        dlt_user_log_write_finish(auStack_830);
      }
      DAT_0003ed88 = 4;
      FUN_00018724(param_1,4,0);
      iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
      if (iVar1 == 0) {
        DAT_0003ed84 = 0;
        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_830,"Client registration unblocked.");
          dlt_user_log_write_finish(auStack_830);
        }
        pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
        return iVar2;
      }
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"Failed to lock mutex.");
        dlt_user_log_write_finish(auStack_830);
      }
      return -0x14ffff;
    }
    iVar2 = 0;
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"Lock performed.");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"PCL access already locked.");
      dlt_user_log_write_finish(auStack_830);
    }
    iVar2 = -0x140007;
  }
  return iVar2;
}



//==== FUN_000192d0 @ 000192d0 size=652

int FUN_000192d0(undefined4 param_1)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_828 [2072];
  
  if ((DAT_0003ed88 & 1) == 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_828,"PCL access already unlocked.");
      dlt_user_log_write_finish(auStack_828);
    }
    iVar2 = -0x140007;
  }
  else {
    DAT_0003ed88 = 4;
    iVar2 = FUN_00018724(param_1,4,0);
    if (iVar2 == 0) {
      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"Unlock performed.");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
            (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"Unlock request failed with error code : ");
      dlt_user_log_write_int(auStack_828,iVar2);
      dlt_user_log_write_finish(auStack_828);
    }
    iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ed5c);
    if (iVar1 == 0) {
      DAT_0003ed84 = 0;
      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"Client registration unblocked.");
        dlt_user_log_write_finish(auStack_828);
      }
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ed5c);
    }
    else {
      if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) {
        return -0x14ffff;
      }
      iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"Failed to lock mutex.");
        dlt_user_log_write_finish(auStack_828);
      }
      iVar2 = -0x14ffff;
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"Client registration unblocked.");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  return iVar2;
}



//==== FUN_0001955c @ 0001955c size=212

int FUN_0001955c(char *param_1,char *param_2)

{
  int iVar1;
  uint uVar2;
  char acStack_820 [2076];
  
  if (param_2 != (char *)0x0 && param_1 != (char *)0x0) {
    snprintf(acStack_820,0xff,"%s/Data/mnt-wt/%s%s",param_1,param_2,"");
    uVar2 = FUN_000144bc(acStack_820,1);
    iVar1 = 1 - uVar2;
    if (1 < uVar2) {
      iVar1 = 0;
    }
    return iVar1;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,acStack_820,2), 0 < iVar1)) {
    dlt_user_log_write_string(acStack_820,"RECOVERY >>");
    dlt_user_log_write_string
              (acStack_820,"Invalid parameter in persadmin_recovery_check_if_app_exists call.");
    dlt_user_log_write_finish(acStack_820);
  }
  return 0;
}



//==== FUN_00019630 @ 00019630 size=240

undefined4 FUN_00019630(char *param_1,char *param_2)

{
  int iVar1;
  undefined4 uVar2;
  char acStack_928 [256];
  char acStack_828 [2076];
  
  if (param_2 != (char *)0x0 && param_1 != (char *)0x0) {
    snprintf(acStack_928,0xff,"%s%s",param_1,gResTableCfg);
    snprintf(acStack_828,0xff,"%s%s",param_2,gResTableCfg);
    uVar2 = FUN_00016b94(acStack_928,acStack_828);
    return uVar2;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,acStack_828,2), 0 < iVar1)) {
    dlt_user_log_write_string(acStack_828,"RECOVERY >>");
    dlt_user_log_write_string
              (acStack_828,"Invalid parameter in persadmin_recovery_check_RCT_compatibility call.");
    dlt_user_log_write_finish(acStack_828);
  }
  return 0;
}



//==== FUN_00019720 @ 00019720 size=1592

undefined1 * FUN_00019720(undefined4 param_1,char *param_2,uint param_3,uint param_4)

{
  int iVar1;
  char *__s;
  size_t sVar2;
  int iVar3;
  undefined4 extraout_r1;
  char *pcVar4;
  undefined1 *puVar5;
  int local_b48;
  char acStack_b40 [256];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  if (param_2 == (char *)0x0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string
                (auStack_840,"Invalid parameter in persadmin_recovery_local_keys call.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string(auStack_840,"Recover local keys from ");
      dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
      dlt_user_log_write_string(auStack_840,"for App:");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,"for User:");
      dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
      dlt_user_log_write_string(auStack_840,"for Seat:");
      dlt_user_log_write_uint8(auStack_840,param_4 & 0xff);
      dlt_user_log_write_finish(auStack_840);
    }
    __s = malloc(0x8000);
    if (__s != (char *)0x0) {
      memset(__s,0,0x8000);
      iVar1 = FUN_000118f4("/tmp/PAS/recov",param_2,0,__s,0x8000);
      if (iVar1 < 1) {
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar3)) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string
                    (auStack_840,
                     "persadmin_get_all_db_paths_with_names call failed with error code:");
          dlt_user_log_write_int(auStack_840,iVar1);
          dlt_user_log_write_finish(auStack_840);
        }
LAB_00019b9c:
        free(__s);
        return &DAT_ffec0001;
      }
      if (*__s == '\0') {
        puVar5 = (undefined1 *)0x0;
      }
      else {
        puVar5 = (undefined1 *)0x0;
        pcVar4 = __s;
        do {
          memset(acStack_b40,0,0xff);
          local_b48 = FUN_00013d1c(pcVar4,acStack_b40,0xff);
          if (local_b48 < 0) {
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
              dlt_user_log_write_string(auStack_840,"RECOVERY >>");
              pcVar4 = "persadmin_get_filename call failed with error code:";
LAB_00019b80:
              dlt_user_log_write_string(auStack_840,pcVar4);
              dlt_user_log_write_int(auStack_840,local_b48);
              dlt_user_log_write_finish(auStack_840);
            }
            goto LAB_00019b9c;
          }
          snprintf(acStack_a40,0xff,"/%s",acStack_b40);
          snprintf(acStack_940,0xff,"/Data/mnt-wt/%s%s",param_2,acStack_a40);
          iVar1 = FUN_000144bc(pcVar4,0);
          if ((((iVar1 == 0) &&
               (iVar1 = FUN_00011bf0(param_1,acStack_940,param_3,param_4), iVar1 < 0)) &&
              (DAT_00040268 != (char *)0x0)) &&
             (('\x01' < *DAT_00040268 &&
              (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar3)))) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string
                      (auStack_840,"persadmin_delete_keys_by_filter call failed with error code:");
            dlt_user_log_write_int(auStack_840,iVar1);
            dlt_user_log_write_finish(auStack_840);
          }
          iVar1 = FUN_000144bc(pcVar4,0);
          if (iVar1 == 0) {
            local_b48 = FUN_00012040(param_1,acStack_940,pcVar4,param_3,param_4);
            if (local_b48 < 0) {
              if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                 (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
                dlt_user_log_write_string(auStack_840,"RECOVERY >>");
                pcVar4 = "persadmin_copy_keys_by_filter call failed with error code:";
                goto LAB_00019b80;
              }
              goto LAB_00019b9c;
            }
            puVar5 = puVar5 + local_b48;
          }
          else if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
                  (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,3), 0 < iVar1)) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"Source database does not exist (ignore):");
            dlt_user_log_write_string(auStack_840,pcVar4);
            dlt_user_log_write_finish(auStack_840);
          }
          sVar2 = strlen(pcVar4);
          pcVar4 = pcVar4 + sVar2 + 1;
        } while (*pcVar4 != '\0');
      }
      free(__s);
      if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"recovered successfully local keys from");
        dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
        dlt_user_log_write_string(auStack_840,"for App:");
        dlt_user_log_write_string(auStack_840,param_2);
        dlt_user_log_write_string(auStack_840,"for User:");
        dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
        dlt_user_log_write_string(auStack_840,"for Seat:");
        dlt_user_log_write_uint8(auStack_840,param_4 & 0xff);
        dlt_user_log_write_string(auStack_840,&DAT_00032384);
        dlt_user_log_write_int64(auStack_840,extraout_r1,puVar5,(int)puVar5 >> 0x1f);
        dlt_user_log_write_string(auStack_840,"bytes recovered");
        dlt_user_log_write_finish(auStack_840);
      }
      return puVar5;
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string(auStack_840,"Error allocating memory for DB list.");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_00019d58 @ 00019d58 size=528

void FUN_00019d58(char *param_1,int param_2,int param_3)

{
  bool bVar1;
  char *param0;
  int iVar2;
  undefined1 auStack_838 [2076];
  
  param0 = malloc(0xff);
  if (param0 == (char *)0x0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"RECOVERY >>");
      dlt_user_log_write_string(auStack_838,"Failed to allocate memory for user path.");
      dlt_user_log_write_finish(auStack_838);
    }
    return;
  }
  if (param_1 == (char *)0x0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_838,"RECOVERY >>");
      dlt_user_log_write_string
                (auStack_838,"Invalid parameter in persadmin_recovery_set_user_path call.");
      dlt_user_log_write_finish(auStack_838);
    }
    goto LAB_00019dd8;
  }
  if (param_2 == -1 && param_3 == -1) {
    snprintf(param0,0xff,"%s%s",param_1,gUser);
    if (param_2 != -1 && param_3 == -1) goto LAB_00019e20;
LAB_00019db0:
    bVar1 = param_2 != -1 && param_3 != -1;
  }
  else {
    if (param_2 == -1 || param_3 != -1) goto LAB_00019db0;
LAB_00019e20:
    snprintf(param0,0xff,"%s%s%d",param_1,gUser,param_2);
    bVar1 = param_2 != -1 && param_3 != -1;
  }
  if (bVar1) {
    snprintf(param0,0xff,"%s%s%d%s%d",param_1,gUser,param_2,gSeat,param_3);
  }
  snprintf(param_1,0xff,"%s",param0);
LAB_00019dd8:
  free(param0);
  return;
}



//==== FUN_00019f68 @ 00019f68 size=1036

undefined1 * FUN_00019f68(char *param_1,uint param_2,uint param_3)

{
  int iVar1;
  undefined1 *puVar2;
  int iVar3;
  undefined4 extraout_r1;
  char acStack_a30 [256];
  char acStack_930 [256];
  undefined1 auStack_830 [2072];
  
  if (param_1 == (char *)0x0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"RECOVERY >>");
      dlt_user_log_write_string
                (auStack_830,"Invalid parameter in persadmin_recovery_appl_user call.");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,5), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"RECOVERY >>");
      dlt_user_log_write_string(auStack_830,"Recover user content for App:");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_string(auStack_830,"User:");
      dlt_user_log_write_uint8(auStack_830,param_2 & 0xff);
      dlt_user_log_write_string(auStack_830,"Seat:");
      dlt_user_log_write_uint8(auStack_830,param_3 & 0xff);
      dlt_user_log_write_string(auStack_830,"from");
      dlt_user_log_write_string(auStack_830,"/tmp/PAS/recov");
      dlt_user_log_write_finish(auStack_830);
    }
    snprintf(acStack_a30,0xff,"%s/Data/mnt-wt/%s%s","/tmp/PAS/recov",param_1,"");
    FUN_00019d58(acStack_a30,param_2,param_3);
    snprintf(acStack_930,0xff,gLocalWtPath,param_1,"");
    FUN_00019d58(acStack_930,param_2,param_3);
    iVar1 = FUN_00014bb0(acStack_930);
    if (((iVar1 < 0) && (DAT_00040268 != (char *)0x0)) &&
       (('\x01' < *DAT_00040268 &&
        (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar3)))) {
      dlt_user_log_write_string(auStack_830,"RECOVERY >>");
      dlt_user_log_write_string(auStack_830,"persadmin_delete_folder call failed with error code:");
      dlt_user_log_write_int(auStack_830,iVar1);
      dlt_user_log_write_string(auStack_830,&DAT_000311f0);
      dlt_user_log_write_string(auStack_830,acStack_930);
      dlt_user_log_write_finish(auStack_830);
    }
    puVar2 = (undefined1 *)FUN_00015c34(acStack_a30,acStack_930,0,1);
    if (-1 < (int)puVar2) {
      if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,5), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"RECOVERY >>");
        dlt_user_log_write_string(auStack_830,"recovered successfully user content for App:");
        dlt_user_log_write_string(auStack_830,param_1);
        dlt_user_log_write_string(auStack_830,"User:");
        dlt_user_log_write_uint8(auStack_830,param_2 & 0xff);
        dlt_user_log_write_string(auStack_830,"Seat:");
        dlt_user_log_write_uint8(auStack_830,param_3 & 0xff);
        dlt_user_log_write_string(auStack_830,"from");
        dlt_user_log_write_string(auStack_830,"/tmp/PAS/recov");
        dlt_user_log_write_string(auStack_830,&DAT_00032384);
        dlt_user_log_write_int64(auStack_830,extraout_r1,puVar2,(int)puVar2 >> 0x1f);
        dlt_user_log_write_string(auStack_830,"bytes recovered.");
        dlt_user_log_write_finish(auStack_830);
      }
      return puVar2;
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"RECOVERY >>");
      dlt_user_log_write_string(auStack_830,"persadmin_copy_folder call failed with error code:");
      dlt_user_log_write_int(auStack_830,puVar2);
      dlt_user_log_write_string(auStack_830,"from");
      dlt_user_log_write_string(auStack_830,acStack_a30);
      dlt_user_log_write_string(auStack_830,&DAT_0002e594);
      dlt_user_log_write_string(auStack_830,acStack_930);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_0001a374 @ 0001a374 size=5704

undefined1 * FUN_0001a374(undefined4 param_1,uint param_2,uint param_3)

{
  char cVar1;
  int iVar2;
  size_t sVar3;
  char *pcVar4;
  int iVar5;
  char *param4;
  size_t sVar6;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  undefined4 extraout_r1_01;
  undefined4 extraout_r1_02;
  char *pcVar7;
  undefined1 *puVar8;
  undefined1 *local_d4c;
  char acStack_d40 [256];
  char acStack_c40 [256];
  char local_b40 [24];
  undefined2 uStack_b28;
  undefined1 local_b26;
  char acStack_a40 [256];
  char local_940 [24];
  undefined2 uStack_928;
  undefined1 local_926;
  undefined1 auStack_840 [2076];
  
  if (DAT_00040268 != (char *)0x0) {
    if (*DAT_00040268 < '\x05') {
LAB_0001a3ac:
      cVar1 = *DAT_00040268;
    }
    else {
      iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"Recover (of type");
        dlt_user_log_write_int(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840,") user shared data from");
        dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
        dlt_user_log_write_string(auStack_840,"for User:");
        dlt_user_log_write_uint8(auStack_840,param_2 & 0xff);
        dlt_user_log_write_string(auStack_840,"for Seat:");
        dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
        dlt_user_log_write_finish(auStack_840);
      }
      if (DAT_00040268 == (char *)0x0) goto LAB_0001a3cc;
      if (*DAT_00040268 < '\x05') goto LAB_0001a3ac;
      iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"public file/folder recover...");
        dlt_user_log_write_finish(auStack_840);
      }
      if (DAT_00040268 == (char *)0x0) goto LAB_0001a3cc;
      cVar1 = *DAT_00040268;
    }
    if (cVar1 < '\x05') {
      cVar1 = *DAT_00040268;
    }
    else {
      iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"Recover user public files from");
        dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
        dlt_user_log_write_string(auStack_840,"for User:");
        dlt_user_log_write_uint8(auStack_840,param_2 & 0xff);
        dlt_user_log_write_string(auStack_840,"for Seat:");
        dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
        dlt_user_log_write_finish(auStack_840);
      }
      if (DAT_00040268 == (char *)0x0) goto LAB_0001a3cc;
      cVar1 = *DAT_00040268;
    }
    if (('\x04' < cVar1) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string(auStack_840,"public RCT compatibility check...");
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_0001a3cc:
  snprintf(acStack_c40,0xff,"%s%s","/tmp/PAS/recov","/Data/mnt-wt/shared/public");
  builtin_strncpy(local_b40,"/Data/mnt-wt/shared/publ",0x18);
  uStack_b28 = 0x6369;
  local_b26 = 0;
  iVar2 = FUN_00019630(acStack_c40,local_b40);
  if (iVar2 == 0) {
    if (DAT_00040268 == (char *)0x0) {
LAB_0001b798:
      local_d4c = &DAT_ffec0001;
    }
    else {
      if (*DAT_00040268 < '\x02') goto LAB_0001a448;
      iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"Incompatible public RCT files:");
        dlt_user_log_write_string(auStack_840,acStack_c40);
        dlt_user_log_write_string(auStack_840,&DAT_00031338);
        dlt_user_log_write_string(auStack_840,local_b40);
        dlt_user_log_write_finish(auStack_840);
      }
LAB_0001ac38:
      if (DAT_00040268 != (char *)0x0) {
        cVar1 = *DAT_00040268;
        goto joined_r0x0001ac58;
      }
      local_d4c = &DAT_ffec0001;
    }
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string(auStack_840,"public file/folder recovery...");
      dlt_user_log_write_finish(auStack_840);
    }
    snprintf(acStack_a40,0xff,"%s%s","/tmp/PAS/recov","/Data/mnt-wt/shared/public");
    FUN_00019d58(acStack_a40,param_2,param_3);
    builtin_strncpy(local_940,"/Data/mnt-wt/shared/publ",0x18);
    uStack_928 = 0x6369;
    local_926 = 0;
    FUN_00019d58(local_940,param_2,param_3);
    iVar2 = FUN_00014bb0(local_940);
    if (((iVar2 < 0) && (DAT_00040268 != (char *)0x0)) &&
       (('\x01' < *DAT_00040268 &&
        (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar5)))) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string(auStack_840,"persadmin_delete_folder call failed with error code:");
      dlt_user_log_write_int(auStack_840,iVar2);
      dlt_user_log_write_finish(auStack_840);
    }
    local_d4c = (undefined1 *)FUN_00015c34(acStack_a40,local_940,0,1);
    if ((int)local_d4c < 0) {
      if (DAT_00040268 == (char *)0x0) goto LAB_0001b798;
      if ('\x01' < *DAT_00040268) {
        iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string
                    (auStack_840,"persadmin_copy_folder call failed with error code:");
          dlt_user_log_write_int(auStack_840,local_d4c);
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_0001ac38;
      }
LAB_0001a448:
      cVar1 = *DAT_00040268;
joined_r0x0001ac58:
      if ('\x01' < cVar1) {
        iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string
                    (auStack_840,"persadmin_recovery_user_public_files call failed with error code:"
                    );
          dlt_user_log_write_int(auStack_840,&DAT_ffec0001);
          dlt_user_log_write_finish(auStack_840);
        }
        local_d4c = &DAT_ffec0001;
        goto LAB_0001a588;
      }
      local_d4c = &DAT_ffec0001;
    }
    else {
      if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"recovered successfully user public files from");
        dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
        dlt_user_log_write_string(auStack_840,"for User:");
        dlt_user_log_write_uint8(auStack_840,param_2 & 0xff);
        dlt_user_log_write_string(auStack_840,"for Seat:");
        dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
        dlt_user_log_write_string(auStack_840,&DAT_00032384);
        dlt_user_log_write_int64(auStack_840,extraout_r1_01,local_d4c,(int)local_d4c >> 0x1f);
        dlt_user_log_write_string(auStack_840,"bytes recovered");
        dlt_user_log_write_finish(auStack_840);
      }
LAB_0001a588:
      if (DAT_00040268 == (char *)0x0) goto LAB_0001a5ac;
      if ('\x04' < *DAT_00040268) {
        iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string(auStack_840,"group file/folder recovery...");
          dlt_user_log_write_finish(auStack_840);
        }
        if (DAT_00040268 == (char *)0x0) goto LAB_0001a5ac;
      }
    }
    if (('\x04' < *DAT_00040268) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string(auStack_840,"Recover user group files from");
      dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
      dlt_user_log_write_string(auStack_840,"for User:");
      dlt_user_log_write_uint8(auStack_840,param_2 & 0xff);
      dlt_user_log_write_string(auStack_840,"for Seat:");
      dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
      dlt_user_log_write_finish(auStack_840);
    }
  }
LAB_0001a5ac:
  snprintf(acStack_d40,0xff,"%s%s","/tmp/PAS/recov","/Data/mnt-wt/shared/group");
  sVar3 = FUN_00015ef8(acStack_d40,6,0);
  if ((int)sVar3 < 0) {
    if (DAT_00040268 == (char *)0x0) {
LAB_0001ab4c:
      local_d4c = &DAT_ffec0001 + (int)local_d4c;
    }
    else {
      pcVar4 = DAT_00040268;
      if ('\x01' < *DAT_00040268) {
        iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string
                    (auStack_840,"persadmin_list_folder_get_size call failed with error code:");
          dlt_user_log_write_int(auStack_840,sVar3);
          dlt_user_log_write_finish(auStack_840);
        }
LAB_0001ab40:
        pcVar4 = DAT_00040268;
LAB_0001ab44:
        if (pcVar4 == (char *)0x0) goto LAB_0001ab4c;
      }
LAB_0001ab5c:
      if ('\x01' < *pcVar4) {
        iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string
                    (auStack_840,"persadmin_recovery_user_group_files call failed with error code:")
          ;
          dlt_user_log_write_int(auStack_840,&DAT_ffec0001);
          dlt_user_log_write_finish(auStack_840);
        }
        puVar8 = &DAT_ffec0001;
        pcVar4 = DAT_00040268;
        goto LAB_0001a610;
      }
      local_d4c = &DAT_ffec0001 + (int)local_d4c;
LAB_0001a62c:
      cVar1 = *DAT_00040268;
joined_r0x0001a638:
      if (('\x04' < cVar1) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"Recover shared keys from");
        dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
        dlt_user_log_write_string(auStack_840,"for App:");
        dlt_user_log_write_string(auStack_840,"");
        dlt_user_log_write_string(auStack_840,"for User:");
        dlt_user_log_write_uint8(auStack_840,param_2 & 0xff);
        dlt_user_log_write_string(auStack_840,"for Seat:");
        dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else {
    if (sVar3 == 0) {
      puVar8 = (undefined1 *)0x0;
      pcVar4 = DAT_00040268;
    }
    else {
      pcVar7 = malloc(sVar3);
      if (pcVar7 == (char *)0x0) {
        if (DAT_00040268 != (char *)0x0) {
          pcVar4 = DAT_00040268;
          if ('\x01' < *DAT_00040268) {
            iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
            if (0 < iVar2) {
              dlt_user_log_write_string(auStack_840,"RECOVERY >>");
              dlt_user_log_write_string(auStack_840,"Error allocating memory for list of folders.");
              dlt_user_log_write_finish(auStack_840);
            }
            goto LAB_0001ab40;
          }
          goto LAB_0001ab5c;
        }
        goto LAB_0001ab4c;
      }
      memset(pcVar7,0,sVar3);
      puVar8 = (undefined1 *)0x0;
      iVar2 = FUN_00016100(acStack_d40,pcVar7,sVar3,6,0);
      if (iVar2 < 0) {
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string(auStack_840,"Error obtaining the list of folders.");
          dlt_user_log_write_finish(auStack_840);
        }
LAB_0001b71c:
        pcVar4 = DAT_00040268;
        free(pcVar7);
        goto LAB_0001ab44;
      }
      pcVar4 = pcVar7;
      do {
        if (*pcVar4 == '\0') {
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"Invalid group name found.");
            dlt_user_log_write_finish(auStack_840);
          }
          break;
        }
        if ((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) {
          iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"recover user content for group");
            dlt_user_log_write_string(auStack_840,pcVar4);
            dlt_user_log_write_string(auStack_840,&DAT_000314fc);
            dlt_user_log_write_finish(auStack_840);
          }
          if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"RCT compatibility check for group");
            dlt_user_log_write_string(auStack_840,pcVar4);
            dlt_user_log_write_string(auStack_840,"...");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        snprintf(acStack_c40,0xff,"%s/Data/mnt-wt/shared/group/%s%s","/tmp/PAS/recov",pcVar4,"");
        snprintf(local_b40,0xff,"/Data/mnt-wt/shared/group/%s%s",pcVar4,"");
        iVar2 = FUN_00019630(acStack_c40,local_b40);
        if (iVar2 == 0) {
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"Incompatible group RCT files:");
            dlt_user_log_write_string(auStack_840,acStack_c40);
            dlt_user_log_write_string(auStack_840,&DAT_00031338);
            dlt_user_log_write_string(auStack_840,local_b40);
            dlt_user_log_write_finish(auStack_840);
          }
          goto LAB_0001b71c;
        }
        snprintf(acStack_a40,0xff,"%s/Data/mnt-wt/shared/group/%s%s","/tmp/PAS/recov",pcVar4,"");
        FUN_00019d58(acStack_a40,param_2,param_3);
        snprintf(local_940,0xff,"/Data/mnt-wt/shared/group/%s%s",pcVar4,"");
        FUN_00019d58(local_940,param_2,param_3);
        iVar2 = FUN_00014bb0(local_940);
        if (((iVar2 < 0) && (DAT_00040268 != (char *)0x0)) &&
           (('\x01' < *DAT_00040268 &&
            (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar5)))) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string
                    (auStack_840,"persadmin_delete_folder call failed with error code:");
          dlt_user_log_write_int(auStack_840,iVar2);
          dlt_user_log_write_finish(auStack_840);
        }
        iVar2 = FUN_00015c34(acStack_a40,local_940,0,1);
        if (iVar2 < 0) {
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar5)) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string
                      (auStack_840,"persadmin_copy_folder call failed with error code:");
            dlt_user_log_write_int(auStack_840,iVar2);
            dlt_user_log_write_finish(auStack_840);
          }
          goto LAB_0001b71c;
        }
        puVar8 = puVar8 + iVar2;
        sVar6 = strlen(pcVar4);
        sVar3 = sVar3 + ~sVar6;
        pcVar4 = pcVar4 + sVar6 + 1;
      } while (0 < (int)sVar3);
      pcVar4 = DAT_00040268;
      free(pcVar7);
    }
    if ((pcVar4 != (char *)0x0) && ('\x04' < *pcVar4)) {
      iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"recovered successfully user group files from");
        dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
        dlt_user_log_write_string(auStack_840,"for User:");
        dlt_user_log_write_uint8(auStack_840,param_2 & 0xff);
        dlt_user_log_write_string(auStack_840,"for Seat:");
        dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
        dlt_user_log_write_string(auStack_840,&DAT_00032384);
        dlt_user_log_write_int64(auStack_840,extraout_r1_00,puVar8,(int)puVar8 >> 0x1f);
        dlt_user_log_write_string(auStack_840,"bytes recovered");
        dlt_user_log_write_finish(auStack_840);
      }
      pcVar4 = DAT_00040268;
    }
LAB_0001a610:
    local_d4c = local_d4c + (int)puVar8;
    if (pcVar4 != (char *)0x0) {
      if (*pcVar4 < '\x05') goto LAB_0001a62c;
      iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"recover shared keys for User:");
        dlt_user_log_write_uint8(auStack_840,param_2 & 0xff);
        dlt_user_log_write_string(auStack_840,"for Seat:");
        dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
        dlt_user_log_write_string(auStack_840,"...");
        dlt_user_log_write_finish(auStack_840);
      }
      if (DAT_00040268 != (char *)0x0) {
        cVar1 = *DAT_00040268;
        goto joined_r0x0001a638;
      }
    }
  }
  pcVar4 = malloc(0x8000);
  if (pcVar4 == (char *)0x0) {
    if (DAT_00040268 == (char *)0x0) goto LAB_0001b398;
    pcVar7 = DAT_00040268;
    if ('\x01' < *DAT_00040268) {
      iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"Error allocating memory for DB list.");
        dlt_user_log_write_finish(auStack_840);
      }
      pcVar7 = DAT_00040268;
      goto LAB_0001b330;
    }
  }
  else {
    memset(pcVar4,0,0x8000);
    iVar2 = FUN_000118f4("/tmp/PAS/recov","",1,pcVar4,0x8000);
    if (0 < iVar2) {
      iVar2 = 0;
      if (*pcVar4 != '\0') {
        iVar2 = 0;
        pcVar7 = pcVar4;
        do {
          memset(local_b40,0,0xff);
          iVar5 = FUN_00013d1c(pcVar7,local_b40,0xff);
          if (iVar5 < 0) {
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
              dlt_user_log_write_string(auStack_840,"RECOVERY >>");
              pcVar7 = "persadmin_get_filename call failed with error code:";
LAB_0001b400:
              dlt_user_log_write_string(auStack_840,pcVar7);
              dlt_user_log_write_int(auStack_840,iVar5);
              dlt_user_log_write_finish(auStack_840);
            }
            goto LAB_0001b41c;
          }
          snprintf(acStack_a40,0xff,"/%s",local_b40);
          param4 = strstr(pcVar7,"shared/public");
          if ((param4 != (char *)0x0) ||
             (param4 = strstr(pcVar7,"shared/group"), param4 != (char *)0x0)) {
            snprintf(local_940,0xff,"%s%s","/Data/mnt-wt/",param4);
          }
          iVar5 = FUN_000144bc(pcVar7,0);
          if (iVar5 == 0) {
            iVar5 = FUN_00012040(param_1,local_940,pcVar7,param_2,param_3);
            if (iVar5 < 0) {
              if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                 (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
                dlt_user_log_write_string(auStack_840,"RECOVERY >>");
                pcVar7 = "persadmin_copy_keys_by_filter call failed with error code:";
                goto LAB_0001b400;
              }
              goto LAB_0001b41c;
            }
            iVar2 = iVar2 + iVar5;
          }
          else if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
                  (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,3), 0 < iVar5)) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"Source database does not exist (ignore):");
            dlt_user_log_write_string(auStack_840,pcVar7);
            dlt_user_log_write_finish(auStack_840);
          }
          sVar3 = strlen(pcVar7);
          pcVar7 = pcVar7 + sVar3 + 1;
        } while (*pcVar7 != '\0');
      }
      free(pcVar4);
      if (DAT_00040268 != (char *)0x0) {
        if ('\x04' < *DAT_00040268) {
          iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
          if (0 < iVar5) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"recovered successfully shared keys from");
            dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
            dlt_user_log_write_string(auStack_840,"for App:");
            dlt_user_log_write_string(auStack_840,"");
            dlt_user_log_write_string(auStack_840,"for User:");
            dlt_user_log_write_uint8(auStack_840,param_2 & 0xff);
            dlt_user_log_write_string(auStack_840,"for Seat:");
            dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
            dlt_user_log_write_string(auStack_840,&DAT_00032384);
            dlt_user_log_write_int64(auStack_840,extraout_r1_02,iVar2,iVar2 >> 0x1f);
            dlt_user_log_write_string(auStack_840,"bytes recovered");
            dlt_user_log_write_finish(auStack_840);
          }
          if (DAT_00040268 == (char *)0x0) goto LAB_0001b204;
        }
        if (('\x04' < *DAT_00040268) &&
           (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar5)) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string(auStack_840,"recovered successfully user shared data from");
          dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
          dlt_user_log_write_string(auStack_840,"for User:");
          dlt_user_log_write_uint8(auStack_840,param_2 & 0xff);
          dlt_user_log_write_string(auStack_840,"for Seat:");
          dlt_user_log_write_uint8(auStack_840,param_3 & 0xff);
          dlt_user_log_write_string(auStack_840,&DAT_00032384);
          dlt_user_log_write_int64
                    (auStack_840,extraout_r1,local_d4c + iVar2,(int)(local_d4c + iVar2) >> 0x1f);
          dlt_user_log_write_string(auStack_840,"bytes recovered");
          dlt_user_log_write_finish(auStack_840);
        }
      }
LAB_0001b204:
      return local_d4c + iVar2;
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar5)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string
                (auStack_840,"persadmin_get_all_db_paths_with_names call failed with error code:");
      dlt_user_log_write_int(auStack_840,iVar2);
      dlt_user_log_write_finish(auStack_840);
    }
LAB_0001b41c:
    pcVar7 = DAT_00040268;
    free(pcVar4);
LAB_0001b330:
    if (pcVar7 == (char *)0x0) goto LAB_0001b398;
  }
  if (('\x01' < *pcVar7) &&
     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_840,"RECOVERY >>");
    dlt_user_log_write_string
              (auStack_840,"persadmin_recovery_shared_keys call failed with error code:");
    dlt_user_log_write_int(auStack_840,&DAT_ffec0001);
    dlt_user_log_write_finish(auStack_840);
  }
LAB_0001b398:
  return &DAT_ffec0001;
}



//==== FUN_0001b9bc @ 0001b9bc size=892

undefined1 * FUN_0001b9bc(char *param_1)

{
  int iVar1;
  undefined1 *puVar2;
  int iVar3;
  undefined4 extraout_r1;
  char acStack_a28 [256];
  char acStack_928 [256];
  undefined1 auStack_828 [2072];
  
  if (param_1 == (char *)0x0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"RECOVERY >>");
      dlt_user_log_write_string
                (auStack_828,"Invalid parameter in persadmin_recovery_appl_node call.");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,5), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"RECOVERY >>");
      dlt_user_log_write_string(auStack_828,"Recover node content for:");
      dlt_user_log_write_string(auStack_828,param_1);
      dlt_user_log_write_string(auStack_828,"from");
      dlt_user_log_write_string(auStack_828,"/tmp/PAS/recov");
      dlt_user_log_write_finish(auStack_828);
    }
    snprintf(acStack_a28,0xff,"%s/Data/mnt-wt/%s%s","/tmp/PAS/recov",param_1,gNode);
    snprintf(acStack_928,0xff,gLocalWtPath,param_1,gNode);
    iVar1 = FUN_00014bb0(acStack_928);
    if (((iVar1 < 0) && (DAT_00040268 != (char *)0x0)) &&
       (('\x01' < *DAT_00040268 &&
        (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar3)))) {
      dlt_user_log_write_string(auStack_828,"RECOVERY >>");
      dlt_user_log_write_string(auStack_828,"persadmin_delete_folder call failed with error code:");
      dlt_user_log_write_int(auStack_828,iVar1);
      dlt_user_log_write_string(auStack_828,&DAT_000311f0);
      dlt_user_log_write_string(auStack_828,acStack_928);
      dlt_user_log_write_finish(auStack_828);
    }
    puVar2 = (undefined1 *)FUN_00015c34(acStack_a28,acStack_928,0,1);
    if (-1 < (int)puVar2) {
      if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,5), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"RECOVERY >>");
        dlt_user_log_write_string(auStack_828,"recovered successfully node content for:");
        dlt_user_log_write_string(auStack_828,param_1);
        dlt_user_log_write_string(auStack_828,"from");
        dlt_user_log_write_string(auStack_828,"/tmp/PAS/recov");
        dlt_user_log_write_string(auStack_828,&DAT_00032384);
        dlt_user_log_write_int64(auStack_828,extraout_r1,puVar2,(int)puVar2 >> 0x1f);
        dlt_user_log_write_string(auStack_828,"bytes recovered.");
        dlt_user_log_write_finish(auStack_828);
      }
      return puVar2;
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"RECOVERY >>");
      dlt_user_log_write_string(auStack_828,"persadmin_copy_folder call failed with error code:");
      dlt_user_log_write_int(auStack_828,puVar2);
      dlt_user_log_write_string(auStack_828,"for source:");
      dlt_user_log_write_string(auStack_828,acStack_a28);
      dlt_user_log_write_string(auStack_828,"and destination:");
      dlt_user_log_write_string(auStack_828,acStack_928);
      dlt_user_log_write_finish(auStack_828);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_0001bd38 @ 0001bd38 size=1280

undefined1 * FUN_0001bd38(char *param_1)

{
  int iVar1;
  int iVar2;
  char *pcVar3;
  undefined4 extraout_r1;
  undefined1 *puVar4;
  char acStack_a30 [256];
  char acStack_930 [256];
  undefined1 auStack_830 [2076];
  
  if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,5), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"RECOVERY >>");
    dlt_user_log_write_string(auStack_830,"Recover app data from");
    dlt_user_log_write_string(auStack_830,"/tmp/PAS/recov");
    dlt_user_log_write_string(auStack_830,"for App:");
    dlt_user_log_write_string(auStack_830,param_1);
    dlt_user_log_write_finish(auStack_830);
  }
  snprintf(acStack_a30,0xff,"%s/Data/mnt-wt/%s%s","/tmp/PAS/recov",param_1,"");
  snprintf(acStack_930,0xff,"/Data/mnt-wt/%s%s",param_1,"");
  if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,5), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"RECOVERY >>");
    dlt_user_log_write_string(auStack_830,"RCT compatibility check for App:");
    dlt_user_log_write_string(auStack_830,param_1);
    dlt_user_log_write_string(auStack_830,"...");
    dlt_user_log_write_finish(auStack_830);
  }
  iVar1 = FUN_00019630(acStack_a30,acStack_930);
  if (iVar1 == 0) {
    if (DAT_00040268 == (char *)0x0) {
      return &DAT_ffec0001;
    }
    if (*DAT_00040268 < '\x02') {
      return &DAT_ffec0001;
    }
    iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2);
    if (iVar1 < 1) {
      return &DAT_ffec0001;
    }
    dlt_user_log_write_string(auStack_830,"RECOVERY >>");
    dlt_user_log_write_string(auStack_830,"Incompatible App RCT files.");
    dlt_user_log_write_finish(auStack_830);
    return &DAT_ffec0001;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,5), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"RECOVERY >>");
    dlt_user_log_write_string(auStack_830,"local file/folder recovery...");
    dlt_user_log_write_finish(auStack_830);
  }
  iVar1 = FUN_0001955c("/tmp/PAS/recov",param_1);
  if (iVar1 == 1) {
    iVar2 = FUN_0001b9bc(param_1);
    if (iVar2 < 0) {
      if (DAT_00040268 == (char *)0x0) {
        return &DAT_ffec0001;
      }
      if (*DAT_00040268 < '\x02') {
        return &DAT_ffec0001;
      }
      iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2);
      if (iVar1 < 1) {
        return &DAT_ffec0001;
      }
      dlt_user_log_write_string(auStack_830,"RECOVERY >>");
      pcVar3 = "persadmin_recovery_appl_node call failed with error code:";
      goto LAB_0001c0dc;
    }
    iVar1 = FUN_00019f68(param_1,0xffffffff,0xffffffff);
    if (iVar1 < 0) {
      if (DAT_00040268 == (char *)0x0) {
        return &DAT_ffec0001;
      }
      if (*DAT_00040268 < '\x02') {
        return &DAT_ffec0001;
      }
      iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2);
      if (iVar2 < 1) {
        return &DAT_ffec0001;
      }
      dlt_user_log_write_string(auStack_830,"RECOVERY >>");
      dlt_user_log_write_string
                (auStack_830,"persadmin_recovery_appl_user call failed with error code:");
      dlt_user_log_write_int(auStack_830,iVar1);
      dlt_user_log_write_finish(auStack_830);
      return &DAT_ffec0001;
    }
    iVar1 = iVar2 + iVar1;
  }
  else {
    iVar1 = 0;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,5), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"RECOVERY >>");
    dlt_user_log_write_string(auStack_830,"local key/value recovery...");
    dlt_user_log_write_finish(auStack_830);
  }
  iVar2 = FUN_00019720(2,param_1,0xffffffff,0xffffffff);
  if (-1 < iVar2) {
    puVar4 = (undefined1 *)(iVar2 + iVar1);
    if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,5), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"RECOVERY >>");
      dlt_user_log_write_string(auStack_830,"recovered successfully app data from");
      dlt_user_log_write_string(auStack_830,"/tmp/PAS/recov");
      dlt_user_log_write_string(auStack_830,"for App:");
      dlt_user_log_write_string(auStack_830,param_1);
      dlt_user_log_write_string(auStack_830,&DAT_00032384);
      dlt_user_log_write_int64(auStack_830,extraout_r1,puVar4,(int)puVar4 >> 0x1f);
      dlt_user_log_write_string(auStack_830,"bytes recovered");
      dlt_user_log_write_finish(auStack_830);
    }
    return puVar4;
  }
  if (DAT_00040268 == (char *)0x0) {
    return &DAT_ffec0001;
  }
  if (*DAT_00040268 < '\x02') {
    return &DAT_ffec0001;
  }
  iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2);
  if (iVar1 < 1) {
    return &DAT_ffec0001;
  }
  dlt_user_log_write_string(auStack_830,"RECOVERY >>");
  pcVar3 = "persadmin_recovery_local_keys call failed with error code:";
LAB_0001c0dc:
  dlt_user_log_write_string(auStack_830,pcVar3);
  dlt_user_log_write_int(auStack_830,iVar2);
  dlt_user_log_write_finish(auStack_830);
  return &DAT_ffec0001;
}



//==== FUN_0001c238 @ 0001c238 size=148

undefined1 * FUN_0001c238(int param_1)

{
  int iVar1;
  undefined1 *puVar2;
  undefined1 auStack_820 [2076];
  
  if (param_1 != 0) {
    puVar2 = (undefined1 *)FUN_0001bd38();
    return puVar2;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_820,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"RECOVERY >>");
    dlt_user_log_write_string(auStack_820,"Invalid parameter in persadmin_recovery_appl_data call.")
    ;
    dlt_user_log_write_finish(auStack_820);
  }
  return &DAT_ffec0001;
}



//==== FUN_0001c2cc @ 0001c2cc size=6088

undefined1 * FUN_0001c2cc(int param_1,int param_2,int param_3,uint param_4,uint param_5)

{
  int iVar1;
  size_t sVar2;
  size_t sVar3;
  char *pcVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  size_t sVar8;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  undefined4 extraout_r1_01;
  undefined1 *puVar9;
  uint uVar10;
  char *param4;
  char *pcVar11;
  bool bVar12;
  char acStack_c40 [256];
  char acStack_b40 [256];
  char acStack_a40 [256];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  if (param_3 == 0 || param_2 == 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string
                (auStack_840,"Invalid parameter in persadmin_data_backup_recovery call.");
      dlt_user_log_write_finish(auStack_840);
    }
    puVar9 = (undefined1 *)0xffecffff;
    goto LAB_0001c35c;
  }
  iVar1 = FUN_000144bc(param_2,0);
  if (iVar1 < 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string(auStack_840,"persadmin_data_backup_recovery");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840," - NOT FOUND");
      dlt_user_log_write_finish(auStack_840);
    }
    puVar9 = (undefined1 *)0xffecfffb;
    goto LAB_0001c35c;
  }
  FUN_00016328("/tmp/PAS/recov");
  puVar9 = (undefined1 *)FUN_0000f22c(param_2,"/tmp/PAS/recov/");
  if ((int)puVar9 < 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string(auStack_840,"Failed to extract backup content from:");
      dlt_user_log_write_string(auStack_840,param_2);
      dlt_user_log_write_string(auStack_840,&DAT_0002e594);
      dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
      dlt_user_log_write_finish(auStack_840);
    }
    goto LAB_0001c520;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_840,"RECOVERY >>");
    dlt_user_log_write_string(auStack_840,"Successfully extracted backup content to:");
    dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
    dlt_user_log_write_finish(auStack_840);
  }
  if (puVar9 != (undefined1 *)0x0) goto LAB_0001c35c;
  if (param_1 == 1) {
    if (DAT_00040268 != (char *)0x0) {
      if ('\x04' < *DAT_00040268) {
        iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string(auStack_840,"Recover user data from");
          dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
          dlt_user_log_write_string(auStack_840,"for User:");
          dlt_user_log_write_uint8(auStack_840,param_4 & 0xff);
          dlt_user_log_write_string(auStack_840,"for Seat:");
          dlt_user_log_write_uint8(auStack_840,param_5 & 0xff);
          dlt_user_log_write_finish(auStack_840);
        }
        if (DAT_00040268 == (char *)0x0) goto LAB_0001c670;
        if ('\x04' < *DAT_00040268) {
          iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"local user data recovery...");
            dlt_user_log_write_finish(auStack_840);
          }
          if (DAT_00040268 == (char *)0x0) goto LAB_0001c670;
        }
      }
      if (('\x04' < *DAT_00040268) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"Recover user local data from");
        dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
        dlt_user_log_write_string(auStack_840,"for User:");
        dlt_user_log_write_uint8(auStack_840,param_4 & 0xff);
        dlt_user_log_write_string(auStack_840,"for Seat:");
        dlt_user_log_write_uint8(auStack_840,param_5 & 0xff);
        dlt_user_log_write_finish(auStack_840);
      }
    }
LAB_0001c670:
    sVar2 = FUN_0000e9b4("/tmp/PAS/recov");
    if ((int)sVar2 < 0) {
      pcVar4 = DAT_00040268;
      if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
        iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string
                    (auStack_840,
                     "persadmin_list_application_folders_get_size call failed with error code:");
          dlt_user_log_write_int(auStack_840,sVar2);
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_0001c4b0;
      }
LAB_0001c4b4:
      puVar9 = &DAT_ffec0001;
    }
    else {
      if (sVar2 == 0) {
        if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,3), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string(auStack_840,"No application found.");
          dlt_user_log_write_finish(auStack_840);
        }
        puVar9 = (undefined1 *)0x0;
        pcVar4 = DAT_00040268;
LAB_0001c6a4:
        if (((pcVar4 != (char *)0x0) && ('\x04' < *pcVar4)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string(auStack_840,"shared user data recovery...");
          dlt_user_log_write_finish(auStack_840);
        }
        sVar2 = FUN_0001a374(1,param_4,param_5);
        if (-1 < (int)sVar2) {
          puVar9 = puVar9 + sVar2;
          if (((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x05')) ||
             (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), iVar1 < 1))
          goto LAB_0001c35c;
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string(auStack_840,"recovered successfully user data from");
          dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
          dlt_user_log_write_string(auStack_840,"for User:");
          dlt_user_log_write_uint8(auStack_840,param_4 & 0xff);
          dlt_user_log_write_string(auStack_840,"for Seat:");
          dlt_user_log_write_uint8(auStack_840,param_5 & 0xff);
LAB_0001c774:
          dlt_user_log_write_string(auStack_840,&DAT_00032384);
          dlt_user_log_write_int64(auStack_840,extraout_r1,puVar9,(int)puVar9 >> 0x1f);
          dlt_user_log_write_string(auStack_840,"bytes recovered");
          dlt_user_log_write_finish(auStack_840);
          goto LAB_0001c35c;
        }
LAB_0001cb38:
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          pcVar4 = "persadmin_recovery_user_shared_data call failed with error code:";
          goto LAB_0001c8d0;
        }
        goto LAB_0001c520;
      }
      pcVar11 = malloc(sVar2);
      if (pcVar11 == (char *)0x0) {
        pcVar4 = DAT_00040268;
        if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_0001c4b4;
        iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string(auStack_840,"Error allocating memory for App name list.");
          dlt_user_log_write_finish(auStack_840);
        }
LAB_0001c4b0:
        pcVar4 = DAT_00040268;
        goto LAB_0001c4b4;
      }
      memset(pcVar11,0,sVar2);
      sVar3 = FUN_0000e834("/tmp/PAS/recov",pcVar11,sVar2);
      bVar12 = sVar2 == sVar3;
      sVar8 = sVar2 - sVar3;
      if ((int)sVar2 >= (int)sVar3) {
        bVar12 = sVar3 == 0;
        sVar8 = sVar3;
      }
      if (bVar12 || (int)sVar8 < 0 != ((int)sVar2 < (int)sVar3 && SBORROW4(sVar2,sVar3))) {
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string
                    (auStack_840,"persadmin_list_application_folders call failed with error code:");
          dlt_user_log_write_int(auStack_840,sVar3);
          dlt_user_log_write_finish(auStack_840);
        }
        free(pcVar11);
        goto LAB_0001c4b0;
      }
      puVar9 = (undefined1 *)0x0;
      param4 = pcVar11;
      do {
        pcVar4 = DAT_00040268;
        if (*param4 == '\0') {
          if (DAT_00040268 == (char *)0x0) {
            free(pcVar11);
            goto LAB_0001ccc4;
          }
          if (*DAT_00040268 < '\x02') {
            free(pcVar11);
            goto LAB_0001ccb8;
          }
          iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"Invalid app name found.");
            dlt_user_log_write_finish(auStack_840);
          }
          break;
        }
        snprintf(acStack_a40,0xff,"%s/Data/mnt-wt/%s%s","/tmp/PAS/recov",param4,"");
        snprintf(acStack_940,0xff,"/Data/mnt-wt/%s%s",param4,"");
        iVar1 = FUN_00019630(acStack_a40,acStack_940);
        if (iVar1 == 0) {
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"Incompatible App RCT files:");
            dlt_user_log_write_string(auStack_840,acStack_a40);
            dlt_user_log_write_string(auStack_840,&DAT_00031338);
            dlt_user_log_write_string(auStack_840,acStack_940);
            dlt_user_log_write_finish(auStack_840);
          }
LAB_0001d498:
          pcVar4 = DAT_00040268;
          free(pcVar11);
          goto LAB_0001c4b4;
        }
        iVar1 = FUN_00019f68(param4,param_4,param_5);
        if (iVar1 < 0) {
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2,param_5), 0 < iVar6)) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string
                      (auStack_840,"persadmin_recovery_appl_user call failed with error code:");
            dlt_user_log_write_int(auStack_840,iVar1);
            dlt_user_log_write_finish(auStack_840);
          }
          goto LAB_0001d498;
        }
        iVar6 = FUN_00019720(1,param4,param_4);
        if (iVar6 < 0) {
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string
                      (auStack_840,"persadmin_recovery_local_keys call failed with error code:");
            dlt_user_log_write_int(auStack_840,iVar6);
            dlt_user_log_write_finish(auStack_840);
          }
          goto LAB_0001d498;
        }
        iVar7 = FUN_0000df74(acStack_a40,acStack_940);
        puVar9 = puVar9 + iVar7 + iVar6 + iVar1;
        sVar2 = strlen(param4);
        sVar3 = sVar3 + ~sVar2;
        param4 = param4 + sVar2 + 1;
      } while (0 < (int)sVar3);
      pcVar4 = DAT_00040268;
      free(pcVar11);
      if (pcVar4 != (char *)0x0) {
LAB_0001ccb8:
        if ('\x04' < *pcVar4) {
          iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"recovered successfully user local data from");
            dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
            dlt_user_log_write_string(auStack_840,"for User:");
            dlt_user_log_write_uint8(auStack_840,param_4 & 0xff);
            dlt_user_log_write_string(auStack_840,"for Seat:");
            dlt_user_log_write_uint8(auStack_840,param_5 & 0xff);
            dlt_user_log_write_string(auStack_840,&DAT_00032384);
            dlt_user_log_write_int64(auStack_840,extraout_r1_00,puVar9,(int)puVar9 >> 0x1f);
            dlt_user_log_write_string(auStack_840,"bytes recovered");
            dlt_user_log_write_finish(auStack_840);
          }
          pcVar4 = DAT_00040268;
        }
      }
LAB_0001ccc4:
      if (-1 < (int)puVar9) goto LAB_0001c6a4;
    }
    if (((pcVar4 != (char *)0x0) && ('\x01' < *pcVar4)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"RECOVERY >>");
      dlt_user_log_write_string
                (auStack_840,"persadmin_recovery_user_local_data call failed with error code:");
      dlt_user_log_write_int(auStack_840,puVar9);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else if (param_1 == 0) {
    if ((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) {
      iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"Recover all data from");
        dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
        dlt_user_log_write_finish(auStack_840);
      }
      if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        dlt_user_log_write_string(auStack_840,"local data recovery...");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    sVar2 = FUN_0000e9b4("/tmp/PAS/recov");
    if ((int)sVar2 < 0) {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"RECOVERY >>");
        pcVar4 = "persadmin_list_application_folders_get_size call failed with error code:";
LAB_0001c8d0:
        dlt_user_log_write_string(auStack_840,pcVar4);
        dlt_user_log_write_int(auStack_840,sVar2);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    else {
      if (sVar2 == 0) {
        if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,3), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string(auStack_840,"No application found.");
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_0001c35c;
      }
      pcVar4 = malloc(sVar2);
      if (pcVar4 == (char *)0x0) {
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string(auStack_840,"Error allocating memory for App name list.");
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_0001c520;
      }
      memset(pcVar4,0,sVar2);
      uVar5 = FUN_0000e834("/tmp/PAS/recov",pcVar4,sVar2);
      uVar10 = uVar5 >> 0x1f;
      if ((int)sVar2 < (int)uVar5) {
        uVar10 = 1;
      }
      if (uVar10 != 0) {
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_840,"RECOVERY >>");
          dlt_user_log_write_string
                    (auStack_840,"persadmin_list_application_folders call failed with error code:");
          dlt_user_log_write_int(auStack_840,uVar5);
          dlt_user_log_write_finish(auStack_840);
        }
LAB_0001d6a4:
        free(pcVar4);
        puVar9 = &DAT_ffec0001;
        goto LAB_0001c35c;
      }
      if (uVar5 == 0) {
        iVar1 = 0;
LAB_0001cf38:
        pcVar11 = DAT_00040268;
        free(pcVar4);
        if (pcVar11 != (char *)0x0) {
LAB_0001cf48:
          if ('\x04' < *pcVar11) {
            iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
            if (0 < iVar6) {
              dlt_user_log_write_string(auStack_840,"RECOVERY >>");
              dlt_user_log_write_string(auStack_840,"recover non-user shared data...");
              dlt_user_log_write_finish(auStack_840);
            }
            if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
               (iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar6)) {
              dlt_user_log_write_string(auStack_840,"RECOVERY >>");
              dlt_user_log_write_string(auStack_840,"Recover non-user shared data from");
              dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
      }
      else {
        if (*pcVar4 == '\0') {
          iVar1 = 0;
        }
        else {
          iVar1 = 0;
          pcVar11 = pcVar4;
          do {
            snprintf(acStack_b40,0xff,"/Data/mnt-wt/%s%s",pcVar11,"");
            iVar6 = FUN_0001955c("",pcVar11);
            if (iVar6 == 1) {
              if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
                 (iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar6)) {
                dlt_user_log_write_string(auStack_840,"RECOVERY >>");
                dlt_user_log_write_string(auStack_840,"local app data recovery...");
                dlt_user_log_write_finish(auStack_840);
              }
              iVar6 = FUN_0001c238(pcVar11);
              if (iVar6 < 0) {
                if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                   (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
                  dlt_user_log_write_string(auStack_840,"RECOVERY >>");
                  dlt_user_log_write_string
                            (auStack_840,"persadmin_recovery_appl_data call failed with error code:"
                            );
                  dlt_user_log_write_int(auStack_840,iVar6);
                  dlt_user_log_write_finish(auStack_840);
                }
                goto LAB_0001d6a4;
              }
              iVar1 = iVar6 * 2 + iVar1;
              if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
                 (iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar6)) {
                dlt_user_log_write_string(auStack_840,"RECOVERY >>");
                dlt_user_log_write_string(auStack_840,"recover links to groups and public...");
                dlt_user_log_write_finish(auStack_840);
              }
              snprintf(acStack_c40,0xff,"%s/Data/mnt-wt/%s%s","/tmp/PAS/recov",pcVar11,"");
              FUN_0000df74(acStack_c40,acStack_b40);
            }
            sVar2 = strlen(pcVar11);
            uVar5 = uVar5 + ~sVar2;
            pcVar11 = pcVar11 + sVar2 + 1;
            if ((int)uVar5 < 1) goto LAB_0001cf38;
          } while (*pcVar11 != '\0');
        }
        pcVar11 = DAT_00040268;
        if (DAT_00040268 != (char *)0x0) {
          if ('\x01' < *DAT_00040268) {
            iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
            if (0 < iVar6) {
              dlt_user_log_write_string(auStack_840,"RECOVERY >>");
              dlt_user_log_write_string(auStack_840,"Invalid app name found.");
              dlt_user_log_write_finish(auStack_840);
            }
            goto LAB_0001cf38;
          }
          free(pcVar4);
          goto LAB_0001cf48;
        }
        free(pcVar4);
      }
      iVar6 = FUN_0001b9bc("shared/public");
      if (iVar6 < 0) {
        if (DAT_00040268 != (char *)0x0) {
          if ('\x01' < *DAT_00040268) {
            iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"RECOVERY >>");
              dlt_user_log_write_string
                        (auStack_840,"persadmin_recovery_appl_node call failed with error code:");
              dlt_user_log_write_int(auStack_840,iVar6);
              dlt_user_log_write_finish(auStack_840);
            }
            goto LAB_0001d2c4;
          }
LAB_0001d2d0:
          if (('\x01' < *DAT_00040268) &&
             (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string
                      (auStack_840,
                       "persadmin_recovery_non_user_shared_data call failed with error code:");
            dlt_user_log_write_int(auStack_840,&DAT_ffec0001);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      else {
        snprintf(acStack_a40,0xff,"%s%s","/tmp/PAS/recov","/Data/mnt-wt/shared/group");
        sVar2 = FUN_00015ef8(acStack_a40,6,0);
        if ((int)sVar2 < 0) {
          if (DAT_00040268 != (char *)0x0) {
            if ('\x01' < *DAT_00040268) {
              iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
              if (0 < iVar1) {
                dlt_user_log_write_string(auStack_840,"RECOVERY >>");
                dlt_user_log_write_string
                          (auStack_840,"persadmin_list_folder_get_size call failed with error code:"
                          );
                dlt_user_log_write_int(auStack_840,sVar2);
                dlt_user_log_write_finish(auStack_840);
              }
              goto LAB_0001d2c4;
            }
            goto LAB_0001d2d0;
          }
        }
        else {
          if (sVar2 == 0) {
LAB_0001d0c4:
            if (DAT_00040268 != (char *)0x0) {
              if ('\x04' < *DAT_00040268) {
                iVar7 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5);
                if (0 < iVar7) {
                  dlt_user_log_write_string(auStack_840,"RECOVERY >>");
                  dlt_user_log_write_string(auStack_840,"Recover non-user shared data from");
                  dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
                  dlt_user_log_write_string(auStack_840,&DAT_00032384);
                  dlt_user_log_write_int64(auStack_840,extraout_r1_01,iVar6,iVar6 >> 0x1f);
                  dlt_user_log_write_string(auStack_840,"bytes recovered");
                  dlt_user_log_write_finish(auStack_840);
                }
                if (DAT_00040268 == (char *)0x0) goto LAB_0001d0f0;
              }
              if (('\x04' < *DAT_00040268) &&
                 (iVar7 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar7)) {
                dlt_user_log_write_string(auStack_840,"RECOVERY >>");
                dlt_user_log_write_string(auStack_840,"recover user shared data...");
                dlt_user_log_write_finish(auStack_840);
              }
            }
LAB_0001d0f0:
            sVar2 = FUN_0001a374(0,0xffffffff,0xffffffff);
            if ((int)sVar2 < 0) goto LAB_0001cb38;
            puVar9 = (undefined1 *)(iVar6 + iVar1 + sVar2);
            if (((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x05')) ||
               (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), iVar1 < 1))
            goto LAB_0001c35c;
            dlt_user_log_write_string(auStack_840,"RECOVERY >>");
            dlt_user_log_write_string(auStack_840,"recovered successfully all data from");
            dlt_user_log_write_string(auStack_840,"/tmp/PAS/recov");
            goto LAB_0001c774;
          }
          pcVar4 = malloc(sVar2);
          if (pcVar4 == (char *)0x0) {
            if (DAT_00040268 == (char *)0x0) goto LAB_0001c520;
            if (*DAT_00040268 < '\x02') goto LAB_0001d2d0;
            iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"RECOVERY >>");
              dlt_user_log_write_string(auStack_840,"Error allocating memory for list of folders.");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          else {
            memset(pcVar4,0,sVar2);
            iVar7 = FUN_00016100(acStack_a40,pcVar4,sVar2,6,0);
            if (-1 < iVar7) {
              pcVar11 = pcVar4;
              do {
                if (*pcVar11 == '\0') {
                  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                     (iVar7 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar7)) {
                    dlt_user_log_write_string(auStack_840,"RECOVERY >>");
                    dlt_user_log_write_string(auStack_840,"Invalid folder item found.");
                    dlt_user_log_write_finish(auStack_840);
                  }
                  break;
                }
                snprintf(acStack_940,0xff,"%s/%s/%s","shared","group",pcVar11);
                iVar7 = FUN_0001b9bc(acStack_940);
                iVar6 = iVar6 + iVar7;
                if (iVar7 < 0) {
                  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
                    dlt_user_log_write_string(auStack_840,"RECOVERY >>");
                    dlt_user_log_write_string
                              (auStack_840,
                               "persadmin_recovery_appl_node call failed with error code:");
                    dlt_user_log_write_int(auStack_840,iVar7);
                    dlt_user_log_write_finish(auStack_840);
                  }
                  goto LAB_0001da1c;
                }
                sVar8 = strlen(pcVar11);
                sVar2 = sVar2 + ~sVar8;
                pcVar11 = pcVar11 + sVar8 + 1;
              } while (0 < (int)sVar2);
              free(pcVar4);
              goto LAB_0001d0c4;
            }
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)) {
              dlt_user_log_write_string(auStack_840,"RECOVERY >>");
              dlt_user_log_write_string(auStack_840,"Error obtaining the list of folders.");
              dlt_user_log_write_finish(auStack_840);
            }
LAB_0001da1c:
            free(pcVar4);
          }
LAB_0001d2c4:
          if (DAT_00040268 != (char *)0x0) goto LAB_0001d2d0;
        }
      }
    }
  }
  else if (param_1 == 2) {
    puVar9 = (undefined1 *)FUN_0001c238(param_3);
    goto LAB_0001c35c;
  }
LAB_0001c520:
  puVar9 = &DAT_ffec0001;
LAB_0001c35c:
  FUN_00016328("/tmp/PAS/recov");
  return puVar9;
}



//==== FUN_0001da94 @ 0001da94 size=708

int FUN_0001da94(char *param_1,uint param_2,uint param_3)

{
  int iVar1;
  int iVar2;
  char acStack_930 [256];
  undefined1 auStack_830 [2072];
  
  memset(acStack_930,0,0xff);
  snprintf(acStack_930,0xff,"%s/%s/%d/%s/%d",param_1,"user",param_2,"seat",param_3);
  iVar1 = FUN_000144bc(acStack_930,1);
  if (iVar1 < 0) {
    snprintf((char *)&DAT_00040160,0x100,": <%s> not found ... skip it ",acStack_930);
    if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,5), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"RESET TO DEFAULT>>");
      dlt_user_log_write_string(auStack_830,"pas_resDef_installationFolderFilesOneUserOneSeat");
      dlt_user_log_write_string(auStack_830,&DAT_00040160);
      dlt_user_log_write_finish(auStack_830);
    }
    return 0;
  }
  iVar1 = FUN_00016328(acStack_930);
  if (iVar1 < 0) {
    snprintf((char *)&DAT_00040160,0x100,": persadmin_delete_folder_content(%s) ... <%d> ... <%s> ",
             acStack_930,iVar1,"FAILED");
    if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_0001dbb8;
  }
  else {
    snprintf((char *)&DAT_00040160,0x100,": persadmin_delete_folder_content(%s) ... <%d> ... <%s> ",
             acStack_930,iVar1,"OK");
    if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x05')) goto LAB_0001dbb8;
  }
  iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830);
  if (0 < iVar2) {
    dlt_user_log_write_string(auStack_830,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_830,"pas_resDef_installationFolderFilesOneUserOneSeat");
    dlt_user_log_write_string(auStack_830,&DAT_00040160);
    dlt_user_log_write_finish(auStack_830);
  }
LAB_0001dbb8:
  if (((iVar1 < 0) &&
      (snprintf((char *)&DAT_00040160,0x100,": <%s> user=<0x%08X> seat=<0x%08X>",param_1,param_2,
                param_3), DAT_00040268 != (char *)0x0)) &&
     (('\x04' < *DAT_00040268 &&
      (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,5), 0 < iVar2)))) {
    dlt_user_log_write_string(auStack_830,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_830,"pas_resDef_installationFolderFilesOneUserOneSeat");
    dlt_user_log_write_string(auStack_830,&DAT_00040160);
    dlt_user_log_write_finish(auStack_830);
  }
  return iVar1;
}



//==== FUN_0001dd58 @ 0001dd58 size=252

int FUN_0001dd58(char *param_1,uint param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined1 auStack_830 [2072];
  
  iVar4 = 0;
  iVar2 = 1;
  do {
    iVar3 = iVar2 + 1;
    iVar1 = FUN_0001da94(param_1,param_2,iVar2);
    iVar4 = iVar4 + iVar1;
    iVar2 = iVar3;
  } while (-1 < iVar1 && iVar3 < 5);
  if (-1 < iVar1) {
    return iVar4;
  }
  snprintf((char *)&DAT_00040160,0x100,": <%s> user=<0x%08X>",param_1,param_2);
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_830,"pas_resDef_installationFolderFilesOneUserAllSeats");
    dlt_user_log_write_string(auStack_830,&DAT_00040160);
    dlt_user_log_write_finish(auStack_830);
  }
  return iVar1;
}



//==== FUN_0001de58 @ 0001de58 size=716

int FUN_0001de58(char *param_1,int param_2)

{
  int iVar1;
  size_t sVar2;
  int iVar3;
  char *pcVar4;
  undefined4 uVar5;
  int iVar6;
  char *__s2;
  int iVar7;
  void *pvVar8;
  int iVar9;
  bool bVar10;
  char *pcVar11;
  void *local_944;
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  memset(acStack_940,0,0xff);
  iVar6 = 0;
  local_944 = (void *)0x0;
  snprintf(acStack_940,0xff,"%s/%s/%d/",param_1,"user",param_2);
  iVar1 = FUN_00016608(acStack_940,&local_944,0,0);
  pvVar8 = local_944;
  if (iVar1 < 1) {
    iVar9 = 0;
    iVar7 = 0;
  }
  else {
    if (local_944 == (void *)0x0) {
      return 0;
    }
    iVar9 = 0;
    iVar7 = 0;
    do {
      __s2 = (char *)((int)pvVar8 + iVar6);
      iVar3 = strcmp("seat",__s2);
      if (iVar3 != 0) {
        pcVar11 = __s2;
        snprintf(acStack_940,0xff,"%s/%s/%d/%s",param_1,"user",param_2,__s2);
        iVar7 = FUN_000144bc(acStack_940,1);
        if (iVar7 < 0) {
          iVar7 = FUN_00014e9c(acStack_940);
          iVar9 = iVar9 + iVar7;
          if (-1 < iVar7) {
            pcVar4 = ": persadmin_delete_file(%s) ... <%d> ... <%s> ";
            goto LAB_0001dfac;
          }
          pcVar4 = ": persadmin_delete_file(%s) ... <%d> ... <%s> ";
LAB_0001e084:
          snprintf((char *)&DAT_00040160,0x100,pcVar4,acStack_940,iVar7,"FAILED",pcVar11);
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) {
            pvVar8 = local_944;
            break;
          }
          uVar5 = 2;
LAB_0001e0ac:
          iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar5);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
            dlt_user_log_write_string
                      (auStack_840,"pas_resDef_installationFolderFilesOneUserNotSeat");
            dlt_user_log_write_string(auStack_840,&DAT_00040160);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        else {
          iVar7 = FUN_00014bb0();
          iVar9 = iVar9 + iVar7;
          if (iVar7 < 0) {
            pcVar4 = ": persadmin_delete_folder(%s) ... <%d> ... <%s> ";
            goto LAB_0001e084;
          }
          pcVar4 = ": persadmin_delete_folder(%s) ... <%d> ... <%s> ";
LAB_0001dfac:
          snprintf((char *)&DAT_00040160,0x100,pcVar4,acStack_940,iVar7,&DAT_0002f76c,pcVar11);
          if ((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) {
            uVar5 = 5;
            goto LAB_0001e0ac;
          }
        }
        pvVar8 = local_944;
      }
      sVar2 = strlen(__s2);
      iVar6 = iVar6 + 1 + sVar2;
      bVar10 = iVar7 == 0;
      if (-1 < iVar7) {
        bVar10 = iVar1 == iVar6;
      }
    } while (!bVar10 && (-1 < iVar7 && iVar6 <= iVar1));
  }
  if (pvVar8 != (void *)0x0) {
    free(pvVar8);
  }
  if (iVar7 < 0) {
    return iVar7;
  }
  return iVar9;
}



//==== FUN_0001e128 @ 0001e128 size=5068

char * FUN_0001e128(char *param_1,int *param_2)

{
  int iVar1;
  char *pcVar2;
  size_t sVar3;
  void *pvVar4;
  char *pcVar5;
  size_t sVar6;
  int iVar7;
  int iVar8;
  undefined4 uVar9;
  char *__s;
  char *pcVar10;
  uint uVar11;
  char *pcVar12;
  char *pcVar13;
  void *local_b70;
  int local_b6c;
  uint local_b68;
  char *local_b60;
  undefined1 *local_b54;
  undefined1 *local_b50;
  undefined1 *local_b4c;
  undefined1 *local_b48;
  undefined1 *local_b44;
  char acStack_b40 [256];
  char *local_a40 [21];
  char acStack_9ec [64];
  undefined1 auStack_9ac [108];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  snprintf((char *)&DAT_00040160,0x100,": <%s>  ...",param_1);
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolder");
    dlt_user_log_write_string(auStack_840,&DAT_00040160);
    dlt_user_log_write_finish(auStack_840);
  }
  snprintf(acStack_b40,0xff,"%s/%s",param_1,"resource-table-cfg.itz");
  iVar1 = FUN_000144bc(acStack_b40,0);
  if (iVar1 < 0) {
    snprintf((char *)&DAT_00040160,0x100,": <%s> not found ... <%s> skipped ...",acStack_b40,param_1
            );
    if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,3), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
      dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolder");
      dlt_user_log_write_string(auStack_840,&DAT_00040160);
      dlt_user_log_write_finish(auStack_840);
    }
    pcVar13 = (char *)0x0;
    pcVar10 = (char *)0x0;
LAB_0001e928:
    pcVar12 = "OK";
    pcVar2 = pcVar10;
LAB_0001e6c4:
    snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,pcVar12);
    if (DAT_00040268 == (char *)0x0) goto LAB_0001e8d0;
    if ((int)pcVar2 < 0) {
      if (*DAT_00040268 < '\x02') {
        return pcVar2;
      }
    }
    else if (*DAT_00040268 < '\x05') {
      return pcVar13;
    }
  }
  else {
    iVar1 = param_2[1];
    local_a40[0] = "cached.itz";
    local_a40[1] = "wt.itz";
    if (iVar1 == 1) {
      local_b70 = (void *)0xffffffff;
      local_b6c = -1;
      local_b68 = 1;
LAB_0001e1f0:
      pcVar13 = (char *)0x0;
      uVar11 = 0;
      do {
        snprintf(acStack_940,0xff,"%s/%s",param_1,local_a40[uVar11]);
        pcVar2 = (char *)FUN_00011bf0(local_b68,acStack_940,local_b6c,local_b70);
        pcVar13 = pcVar13 + (int)pcVar2;
        if ((int)pcVar2 < 0) {
          snprintf((char *)&DAT_00040160,0x100,": <%s> ...<%d> ... <%s>",acStack_940,(int)pcVar13,
                   "FAILED");
          if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) goto LAB_0001e2e0;
        }
        else {
          snprintf((char *)&DAT_00040160,0x100,": <%s> ...<%d> ... <%s>",acStack_940,(int)pcVar13,
                   "OK");
          if ((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) {
LAB_0001e2e0:
            iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
              dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolderKeysRegular");
              dlt_user_log_write_string(auStack_840,&DAT_00040160);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        uVar11 = uVar11 + 1;
      } while (-1 < (int)pcVar2 && uVar11 < 2);
      if (((int)pcVar2 < 0) || (pcVar2 = pcVar13, (int)pcVar13 < 0)) goto LAB_0001e420;
      if (param_2[1] == 2) {
        snprintf((char *)&DAT_00040160,0x100,": for <%s> <%08X> <%08X>",param_1,param_2[2],
                 param_2[3]);
        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
          dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolderCustomKeysNode");
          dlt_user_log_write_string(auStack_840,&DAT_00040160);
          dlt_user_log_write_finish(auStack_840);
        }
        snprintf(acStack_940,0xff,"%s/%s",param_1,"resource-table-cfg.itz");
        iVar1 = persComRctOpen(acStack_940,0);
        if (iVar1 < 0) {
          local_b60 = &DAT_ffec0001;
          pcVar2 = (char *)0x0;
LAB_0001ede0:
          snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,"FAILED");
          if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
LAB_0001ed74:
            iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
              dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolderCustomKeysNode");
              dlt_user_log_write_string(auStack_840,&DAT_00040160);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        else {
          sVar6 = persComRctGetSizeResourcesList();
          if ((int)sVar6 < 1) {
            if (sVar6 == 0) {
              local_b60 = (char *)0x0;
              local_b70 = (void *)0x0;
              goto LAB_0001ed08;
            }
            local_b70 = (void *)0x0;
            pcVar2 = (char *)0x0;
            local_b60 = &DAT_ffec0001;
          }
          else {
            local_b70 = malloc(sVar6);
            if (local_b70 == (void *)0x0) {
              local_b60 = (char *)0xffecfffd;
            }
            else {
              sVar3 = persComRctGetResourcesList(iVar1,local_b70,sVar6);
              if (sVar6 == sVar3) {
                iVar7 = 0;
                pcVar2 = (char *)0x0;
                local_b60 = (char *)0x0;
                do {
                  pcVar10 = (char *)((int)local_b70 + iVar7);
                  iVar8 = persComRctRead(iVar1,pcVar10,local_a40);
                  if (iVar8 != 0xd4) {
                    local_b60 = &DAT_ffec0001;
                    break;
                  }
                  if (local_a40[1] == (char *)0x2) {
                    snprintf((char *)&DAT_00040160,0x100,": for <%s> ...",pcVar10);
                    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                       (iVar8 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar8)) {
                      dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
                      dlt_user_log_write_string
                                (auStack_840,"pas_resDef_installationFolderCustomOneKeyNode");
                      dlt_user_log_write_string(auStack_840,&DAT_00040160);
                      dlt_user_log_write_finish(auStack_840);
                    }
                    if (local_a40[2] == (undefined1 *)0x0) {
                      local_b54 = local_a40[2];
                      local_b50 = local_a40[2];
                      local_b4c = local_a40[2];
                      local_b48 = local_a40[2];
                      local_b44 = local_a40[2];
                      uVar9 = FUN_0002ce50(acStack_9ec);
                      local_b54 = auStack_9ac;
                      local_b60 = (char *)FUN_0002d3f8(uVar9,&local_b54);
                      if (-1 < (int)local_b60) {
                        snprintf((char *)&DAT_00040160,0x100,
                                 ": pas_custPlug_deleteData(<%s>, <%s>) ... OK",acStack_9ec,pcVar10)
                        ;
                        if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
                           (iVar8 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar8
                           )) {
                          dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
                          dlt_user_log_write_string
                                    (auStack_840,"pas_resDef_installationFolderCustomOneKeyNode");
                          dlt_user_log_write_string(auStack_840,&DAT_00040160);
                          dlt_user_log_write_finish(auStack_840);
                        }
                        goto LAB_0001f080;
                      }
                      if ((local_b60 + 0xb < (char *)0x6) &&
                         ((1 << ((uint)(local_b60 + 0xb) & 0xff) & 0x3dU) != 0)) {
                        snprintf((char *)&DAT_00040160,0x100,
                                 ": WARN: pas_custPlug_deleteData(<%s>, <%s>) failed err=<%d>",
                                 acStack_9ec,pcVar10,-0x130000 - (int)local_b60);
                        if (DAT_00040268 != (char *)0x0) {
                          if (('\x02' < *DAT_00040268) &&
                             (iVar8 = dlt_user_log_write_start(&DAT_00040260,auStack_840,3),
                             0 < iVar8)) {
                            dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
                            dlt_user_log_write_string
                                      (auStack_840,"pas_resDef_installationFolderCustomOneKeyNode");
                            dlt_user_log_write_string(auStack_840,&DAT_00040160);
                            dlt_user_log_write_finish(auStack_840);
                          }
                          goto LAB_0001f07c;
                        }
                        local_b60 = DAT_00040268;
                        goto LAB_0001f080;
                      }
                      snprintf((char *)&DAT_00040160,0x100,
                               ": ERROR: pas_custPlug_deleteData(<%s>, <%s>) failed err=<%d> => can not continue"
                               ,acStack_9ec,pcVar10,-0x130000 - (int)local_b60);
                      if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
                         (iVar8 = dlt_user_log_write_start(&DAT_00040260,auStack_840,3), 0 < iVar8))
                      {
                        dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
                        dlt_user_log_write_string
                                  (auStack_840,"pas_resDef_installationFolderCustomOneKeyNode");
                        dlt_user_log_write_string(auStack_840,&DAT_00040160);
                        dlt_user_log_write_finish(auStack_840);
                      }
                      local_b68 = 0;
                    }
                    else {
LAB_0001f07c:
                      local_b60 = (char *)0x0;
LAB_0001f080:
                      local_b68 = 1;
                    }
                    pcVar2 = pcVar2 + (int)local_b60;
                  }
                  else {
                    local_b68 = ~(uint)local_b60 >> 0x1f;
                  }
                  sVar3 = strlen(pcVar10);
                  iVar7 = iVar7 + 1 + sVar3;
                  if ((int)sVar6 <= iVar7) {
                    local_b68 = 0;
                  }
                } while (local_b68 != 0);
                goto LAB_0001ed0c;
              }
              local_b60 = &DAT_ffec0001;
            }
LAB_0001ed08:
            pcVar2 = (char *)0x0;
          }
LAB_0001ed0c:
          persComRctClose(iVar1);
          if (local_b70 != (void *)0x0) {
            free(local_b70);
          }
          if ((int)local_b60 < 0) goto LAB_0001ede0;
          snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,"OK");
          if ((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) goto LAB_0001ed74;
        }
        if ((int)local_b60 < 0) {
          pcVar2 = local_b60;
        }
        else if (-1 < (int)pcVar2) goto LAB_0001e36c;
        goto LAB_0001e424;
      }
LAB_0001e36c:
      if (*param_2 != 0) {
LAB_0001e378:
        pcVar10 = "OK";
        goto LAB_0001e380;
      }
      snprintf(acStack_940,0xff,"%s/%s",param_1,"configurable-default-data.itz");
      pcVar13 = pcVar13 + (int)pcVar2;
      iVar1 = FUN_000144bc(acStack_940,0);
      if (iVar1 < 0) goto LAB_0001e378;
      pcVar10 = (char *)persComDbOpen(acStack_940,1);
      if ((int)pcVar10 < 0) {
LAB_0001f338:
        pcVar2 = pcVar10;
        snprintf((char *)&DAT_00040160,0x100,": pas_resDef_deleteAllKeysFromDB(%s) ... <%d> ...%s",
                 acStack_940,(int)pcVar2,"FAILED");
        if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) goto LAB_0001e53c;
        pcVar13 = pcVar13 + (int)pcVar2;
      }
      else {
        pcVar12 = (char *)persComDbGetSizeKeysList();
        pcVar2 = (char *)0x0;
        if ((int)pcVar12 < 1) {
          pcVar5 = pcVar12;
          if (pcVar12 == (char *)0x0) goto LAB_0001e4c8;
        }
        else {
          pvVar4 = malloc((size_t)pcVar12);
          if (pvVar4 == (void *)0x0) {
            pcVar5 = (char *)0xffecfffd;
          }
          else {
            pcVar5 = (char *)persComDbGetKeysList(pcVar10,pvVar4,pcVar12);
            if (pcVar12 == pcVar5) {
              iVar1 = 0;
              do {
                __s = (char *)((int)pvVar4 + iVar1);
                iVar7 = persComDbGetKeySize(pcVar10,__s);
                if (0 < iVar7) {
                  pcVar5 = (char *)persComDbDeleteKey(pcVar10,__s);
                  if ((int)pcVar5 < 0) goto LAB_0001e4cc;
                  pcVar2 = pcVar2 + iVar7;
                }
                sVar6 = strlen(__s);
                iVar1 = iVar1 + 1 + sVar6;
              } while (iVar1 < (int)pcVar12);
              pcVar5 = (char *)0x0;
              goto LAB_0001e4cc;
            }
            pcVar5 = &DAT_ffec0001;
          }
LAB_0001e4c8:
          pcVar2 = (char *)0x0;
        }
LAB_0001e4cc:
        persComDbClose(pcVar10);
        pcVar10 = pcVar5;
        if ((int)pcVar5 < 0) goto LAB_0001f338;
        snprintf((char *)&DAT_00040160,0x100,": pas_resDef_deleteAllKeysFromDB(%s) ... <%d> ...%s",
                 acStack_940,(int)pcVar2,"OK");
        if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x05')) {
          pcVar13 = pcVar13 + (int)pcVar2;
          goto LAB_0001e378;
        }
LAB_0001e53c:
        iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
          dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolderKeys");
          dlt_user_log_write_string(auStack_840,&DAT_00040160);
          dlt_user_log_write_finish(auStack_840);
        }
        pcVar13 = pcVar13 + (int)pcVar2;
        if (-1 < (int)pcVar2) goto LAB_0001e378;
      }
      snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,"FAILED");
      if (DAT_00040268 != (char *)0x0) goto LAB_0001e5c8;
LAB_0001e6b8:
      pcVar12 = "FAILED";
      pcVar13 = pcVar2;
      goto LAB_0001e6c4;
    }
    if (iVar1 == 0) {
      local_b6c = param_2[2];
      local_b70 = (void *)param_2[3];
      local_b68 = 1;
      goto LAB_0001e1f0;
    }
    if (iVar1 == 2) {
      local_b70 = (void *)0xffffffff;
      local_b68 = 0;
      local_b6c = -1;
      goto LAB_0001e1f0;
    }
    pcVar2 = &DAT_ffec0001;
LAB_0001e420:
    pcVar13 = (char *)0x0;
LAB_0001e424:
    pcVar10 = "FAILED";
LAB_0001e380:
    snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,pcVar10);
    if (DAT_00040268 == (char *)0x0) {
LAB_0001e624:
      if ((int)pcVar2 < 0) goto LAB_0001e6b8;
    }
    else {
      if ((int)pcVar2 < 0) {
LAB_0001e5c8:
        if (*DAT_00040268 < '\x02') goto LAB_0001e6b8;
        uVar9 = 2;
LAB_0001e5d8:
        iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar9);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
          dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolderKeys");
          dlt_user_log_write_string(auStack_840,&DAT_00040160);
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_0001e624;
      }
      if ('\x04' < *DAT_00040268) {
        uVar9 = 5;
        goto LAB_0001e5d8;
      }
    }
    pcVar2 = pcVar13;
    if ((int)pcVar2 < 0) goto LAB_0001e6b8;
    memset(local_a40,0,0xff);
    if (param_2[1] == 0) {
      if (param_2[3] == -1) {
        pcVar10 = (char *)FUN_0001dd58(param_1,param_2[2]);
        if ((int)pcVar10 < 0) {
          pcVar12 = pcVar10;
          goto LAB_0001e664;
        }
        pcVar12 = (char *)FUN_0001de58(param_1,param_2[2]);
        pcVar10 = pcVar10 + (int)pcVar12;
      }
      else {
        pcVar10 = (char *)FUN_0001da94();
        pcVar12 = pcVar10;
      }
LAB_0001ebc4:
      if ((int)pcVar12 < 0) goto LAB_0001e664;
LAB_0001ebcc:
      if (*param_2 != 0) {
LAB_0001ebd8:
        pcVar13 = "OK";
        goto LAB_0001e66c;
      }
      snprintf((char *)local_a40,0xff,"%s/%s",param_1,"configurableDefaultData");
      iVar1 = FUN_000144bc(local_a40,1);
      if (iVar1 < 0) goto LAB_0001ebd8;
      pcVar12 = (char *)FUN_00016328(local_a40);
      if ((int)pcVar12 < 0) {
        snprintf((char *)&DAT_00040160,0x100,": persadmin_delete_folder_content(%s) ... <%d> ... %s"
                 ,(char *)local_a40,(int)pcVar12,"FAILED");
        if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) goto LAB_0001e7a4;
      }
      else {
        snprintf((char *)&DAT_00040160,0x100,": persadmin_delete_folder_content(%s) ... <%d> ... %s"
                 ,(char *)local_a40,(int)pcVar12,"OK");
        if ((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) {
LAB_0001e7a4:
          iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
            dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolderFiles");
            dlt_user_log_write_string(auStack_840,&DAT_00040160);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      pcVar10 = pcVar10 + (int)pcVar12;
      if (-1 < (int)pcVar12) goto LAB_0001ebd8;
      snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,"FAILED");
      if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) goto LAB_0001e934;
LAB_0001e83c:
      pcVar13 = pcVar12 + (int)pcVar2;
      pcVar2 = pcVar12;
    }
    else {
      if ((uint)param_2[1] < 3) {
        pcVar10 = (char *)0x0;
        iVar1 = 1;
        do {
          pcVar12 = (char *)FUN_0001dd58(param_1,iVar1);
          pcVar10 = pcVar10 + (int)pcVar12;
          if ((int)pcVar12 < 0) goto LAB_0001e664;
          pcVar12 = (char *)FUN_0001de58(param_1,iVar1);
          uVar11 = ~(uint)pcVar12 >> 0x1f;
          pcVar10 = pcVar10 + (int)pcVar12;
          if (4 < iVar1 + 1) {
            uVar11 = 0;
          }
          iVar1 = iVar1 + 1;
        } while (uVar11 != 0);
        if (-1 < (int)pcVar12) {
          if (param_2[1] == 2) {
            memset(acStack_940,0,0xff);
            snprintf(acStack_940,0xff,"%s/%s",param_1,"node");
            iVar1 = FUN_000144bc(acStack_940,1);
            if (iVar1 < 0) {
              snprintf((char *)&DAT_00040160,0x100,": <%s> not found ... skip it ",acStack_940);
              if (((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) &&
                 (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,5), 0 < iVar1)) {
                dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
                dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolderFilesNode");
                dlt_user_log_write_string(auStack_840,&DAT_00040160);
                dlt_user_log_write_finish(auStack_840);
              }
              pcVar12 = (char *)0x0;
            }
            else {
              pcVar12 = (char *)FUN_00016328(acStack_940);
              if ((int)pcVar12 < 0) {
                snprintf((char *)&DAT_00040160,0x100,
                         ": persadmin_delete_folder_content(%s) ... <%d> ... <%s> ",acStack_940,
                         (int)pcVar12,"FAILED");
                if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) goto LAB_0001eab8;
              }
              else {
                snprintf((char *)&DAT_00040160,0x100,
                         ": persadmin_delete_folder_content(%s) ... <%d> ... <%s> ",acStack_940,
                         (int)pcVar12,"OK");
                if ((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) {
LAB_0001eab8:
                  iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
                  if (0 < iVar1) {
                    dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
                    dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolderFilesNode");
                    dlt_user_log_write_string(auStack_840,&DAT_00040160);
                    dlt_user_log_write_finish(auStack_840);
                  }
                }
              }
              if ((((int)pcVar12 < 0) &&
                  (snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,"FAILED"),
                  DAT_00040268 != (char *)0x0)) &&
                 (('\x01' < *DAT_00040268 &&
                  (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar1)))) {
                dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
                dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolderFilesNode");
                dlt_user_log_write_string(auStack_840,&DAT_00040160);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            pcVar10 = pcVar10 + (int)pcVar12;
            goto LAB_0001ebc4;
          }
          goto LAB_0001ebcc;
        }
      }
      else {
        pcVar10 = (char *)0x0;
        pcVar12 = &DAT_ffec0001;
      }
LAB_0001e664:
      pcVar13 = "FAILED";
LAB_0001e66c:
      snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,pcVar13);
      if (DAT_00040268 == (char *)0x0) {
LAB_0001e984:
        if ((int)pcVar12 < 0) goto LAB_0001e83c;
      }
      else {
        if ((int)pcVar12 < 0) {
          if (*DAT_00040268 < '\x02') goto LAB_0001e83c;
LAB_0001e934:
          uVar9 = 2;
LAB_0001e938:
          iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar9);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
            dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolderFiles");
            dlt_user_log_write_string(auStack_840,&DAT_00040160);
            dlt_user_log_write_finish(auStack_840);
          }
          goto LAB_0001e984;
        }
        if ('\x04' < *DAT_00040268) {
          uVar9 = 5;
          goto LAB_0001e938;
        }
      }
      pcVar13 = pcVar10 + (int)pcVar2;
      if (-1 < (int)pcVar10) goto LAB_0001e928;
      pcVar2 = pcVar10;
    }
    snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,"FAILED");
    if (DAT_00040268 == (char *)0x0) {
      return pcVar2;
    }
    if (*DAT_00040268 < '\x02') {
      return pcVar2;
    }
  }
  iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_840,"pas_resDef_installationFolder");
    dlt_user_log_write_string(auStack_840,&DAT_00040160);
    dlt_user_log_write_finish(auStack_840);
  }
LAB_0001e8d0:
  if ((int)pcVar2 < 0) {
    pcVar13 = pcVar2;
  }
  return pcVar13;
}



//==== FUN_0001f514 @ 0001f514 size=444

int FUN_0001f514(char *param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  char acStack_928 [256];
  undefined1 auStack_828 [2072];
  
  snprintf((char *)&DAT_00040160,0x100,": <%s>  ...",param_1);
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_828,"pas_resDef_oneApplication");
    dlt_user_log_write_string(auStack_828,&DAT_00040160);
    dlt_user_log_write_finish(auStack_828);
  }
  snprintf(acStack_928,0xff,"%s/%s","/Data/mnt-wt",param_1);
  iVar1 = FUN_0001e128(acStack_928,param_2);
  if (iVar1 < 0) {
    snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,"FAILED");
    if (DAT_00040268 == (char *)0x0) {
      return iVar1;
    }
    if (*DAT_00040268 < '\x02') {
      return iVar1;
    }
  }
  else {
    snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",param_1,"OK");
    if (DAT_00040268 == (char *)0x0) {
      return iVar1;
    }
    if (*DAT_00040268 < '\x05') {
      return iVar1;
    }
  }
  iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_828);
  if (iVar2 < 1) {
    return iVar1;
  }
  dlt_user_log_write_string(auStack_828,"RESET TO DEFAULT>>");
  dlt_user_log_write_string(auStack_828,"pas_resDef_oneApplication");
  dlt_user_log_write_string(auStack_828,&DAT_00040160);
  dlt_user_log_write_finish(auStack_828);
  return iVar1;
}



//==== FUN_0001f6d4 @ 0001f6d4 size=1864

void * FUN_0001f6d4(int *param_1)

{
  void *pvVar1;
  void *pvVar2;
  uint uVar3;
  size_t sVar4;
  int iVar5;
  undefined4 uVar6;
  void *pvVar7;
  char *pcVar8;
  void *pvVar9;
  bool bVar10;
  void *local_944;
  void *local_940 [64];
  undefined1 auStack_840 [2076];
  
  DAT_00040160 = 0x2e2e203a;
  DAT_00040164 = 0x2e;
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar5)) {
    dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_840,"pas_resDef_system");
    dlt_user_log_write_string(auStack_840,&DAT_00040160);
    dlt_user_log_write_finish(auStack_840);
  }
  snprintf((char *)&DAT_00040160,0x100,": <%s>  ...","/Data/mnt-wt/shared/public");
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar5)) {
    dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_840,"pas_resDef_sharedPublic");
    dlt_user_log_write_string(auStack_840,&DAT_00040160);
    dlt_user_log_write_finish(auStack_840);
  }
  pvVar1 = (void *)FUN_0001e128("/Data/mnt-wt/shared/public",param_1);
  if ((int)pvVar1 < 0) {
    snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>","/Data/mnt-wt/shared/public","FAILED");
    if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) goto LAB_0001fd30;
  }
  else {
    snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>","/Data/mnt-wt/shared/public","OK");
    if ((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) {
LAB_0001fd30:
      iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
        dlt_user_log_write_string(auStack_840,"pas_resDef_sharedPublic");
        dlt_user_log_write_string(auStack_840,&DAT_00040160);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  if ((int)pvVar1 < 0) {
    pvVar2 = pvVar1;
  }
  else {
    local_944 = (void *)0x0;
    snprintf((char *)&DAT_00040160,0x100,": <%d> <%d> <%d> <%d>  ...",*param_1,param_1[1],param_1[2]
             ,param_1[3]);
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar5)) {
      dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
      dlt_user_log_write_string(auStack_840,"pas_resDef_sharedAllGroups");
      dlt_user_log_write_string(auStack_840,&DAT_00040160);
      dlt_user_log_write_finish(auStack_840);
    }
    pvVar2 = (void *)FUN_00016608("/Data/mnt-wt/shared/group",&local_944,6,0);
    if ((int)pvVar2 < 1) {
      if (pvVar2 == (void *)0x0) goto LAB_0001fc18;
      pvVar9 = (void *)0x0;
    }
    else if (local_944 == (void *)0x0) {
LAB_0001fc18:
      pvVar9 = (void *)0x0;
      pvVar2 = (void *)0x0;
    }
    else {
      pvVar9 = (void *)0x0;
      pvVar7 = (void *)0x0;
      do {
        pcVar8 = (char *)((int)local_944 + (int)pvVar7);
        snprintf((char *)&DAT_00040160,0x100,": <%s>  ...",pcVar8);
        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
           (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar5)) {
          dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
          dlt_user_log_write_string(auStack_840,"pas_resDef_sharedOneGroup");
          dlt_user_log_write_string(auStack_840,&DAT_00040160);
          dlt_user_log_write_finish(auStack_840);
        }
        snprintf((char *)local_940,0xff,"%s/%s","/Data/mnt-wt/shared/group",pcVar8);
        uVar3 = FUN_0001e128(local_940,param_1);
        if ((int)uVar3 < 0) {
          snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",pcVar8,"FAILED");
          if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) goto LAB_0001fdc4;
        }
        else {
          snprintf((char *)&DAT_00040160,0x100,": <%s> ... <%s>",pcVar8,"OK");
          if ((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) {
LAB_0001fdc4:
            iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
            if (0 < iVar5) {
              dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
              dlt_user_log_write_string(auStack_840,"pas_resDef_sharedOneGroup");
              dlt_user_log_write_string(auStack_840,&DAT_00040160);
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        sVar4 = strlen(pcVar8);
        pvVar9 = (void *)((int)pvVar9 + uVar3);
        pvVar7 = (void *)((int)pvVar7 + sVar4 + 1);
        bVar10 = uVar3 == 0;
        if (-1 < (int)uVar3) {
          bVar10 = pvVar2 == pvVar7;
        }
      } while (!bVar10 && (-1 < (int)uVar3 && (int)pvVar7 <= (int)pvVar2));
      pvVar2 = (void *)(uVar3 & (int)uVar3 >> 0x1f);
    }
    if (local_944 != (void *)0x0) {
      free(local_944);
    }
    if (pvVar2 == (void *)0x0) {
      pvVar1 = (void *)((int)pvVar1 + (int)pvVar9);
      if ((int)pvVar9 < 0) {
        pvVar2 = pvVar9;
      }
      else {
        local_940[0] = pvVar2;
        snprintf((char *)&DAT_00040160,0x100,": <%d> <%d> <%d> <%d>  ...",*param_1,param_1[1],
                 param_1[2],param_1[3]);
        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
           (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar5)) {
          dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
          dlt_user_log_write_string(auStack_840,"pas_resDef_allApplications");
          dlt_user_log_write_string(auStack_840,&DAT_00040160);
          dlt_user_log_write_finish(auStack_840);
        }
        pvVar9 = (void *)FUN_00016608("/Data/mnt-wt",local_940,6,0);
        if (0 < (int)pvVar9) {
          pvVar7 = (void *)0x0;
          pvVar2 = (void *)0x0;
          do {
            pcVar8 = (char *)((int)local_940[0] + (int)pvVar7);
            uVar3 = FUN_0001f514(pcVar8,param_1);
            sVar4 = strlen(pcVar8);
            pvVar2 = (void *)((int)pvVar2 + uVar3);
            pvVar7 = (void *)((int)pvVar7 + sVar4 + 1);
            bVar10 = uVar3 == 0;
            if (-1 < (int)uVar3) {
              bVar10 = pvVar9 == pvVar7;
            }
          } while (!bVar10 && (-1 < (int)uVar3 && (int)pvVar7 <= (int)pvVar9));
          pvVar9 = (void *)(uVar3 & (int)uVar3 >> 0x1f);
        }
        if (local_940[0] != (void *)0x0) {
          free(local_940[0]);
        }
        if (pvVar9 == (void *)0x0) {
          pvVar1 = (void *)((int)pvVar1 + (int)pvVar2);
          if (-1 < (int)pvVar2) {
            snprintf((char *)&DAT_00040160,0x100,": ... <%s>","OK");
            if (DAT_00040268 == (char *)0x0) {
              return pvVar1;
            }
            if (*DAT_00040268 < '\x05') {
              return pvVar1;
            }
            uVar6 = 5;
            goto LAB_0001f9b4;
          }
          goto LAB_0001fc7c;
        }
        pvVar1 = (void *)((int)pvVar1 + (int)pvVar9);
        pvVar2 = pvVar9;
      }
    }
    else {
      pvVar1 = (void *)((int)pvVar1 + (int)pvVar2);
LAB_0001fc7c:
    }
  }
  snprintf((char *)&DAT_00040160,0x100,": ... <%s>","FAILED");
  if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) {
    return pvVar2;
  }
  uVar6 = 2;
LAB_0001f9b4:
  iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar6);
  if (0 < iVar5) {
    dlt_user_log_write_string(auStack_840,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_840,"pas_resDef_system");
    dlt_user_log_write_string(auStack_840,&DAT_00040160);
    dlt_user_log_write_finish(auStack_840);
  }
  if ((int)pvVar2 < 0) {
    pvVar1 = pvVar2;
  }
  return pvVar1;
}



//==== FUN_0001fe30 @ 0001fe30 size=1100

int FUN_0001fe30(int param_1,int param_2,char *param_3,uint param_4,uint param_5)

{
  char *param5;
  int iVar1;
  int iVar2;
  int iVar3;
  int local_840;
  int local_83c;
  uint local_838;
  uint local_834;
  undefined1 auStack_830 [2072];
  
  param5 = "null";
  if (param_3 != (char *)0x0) {
    param5 = param_3;
  }
  local_834 = param_5;
  local_83c = 0;
  local_840 = param_2;
  local_838 = param_4;
  snprintf((char *)&DAT_00040160,0x100,": <%d> <%d> <%s> <%X> <%X>",param_1,param_2,param5,param_4,
           param_5);
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_830,"persadmin_data_restore_to_default");
    dlt_user_log_write_string(auStack_830,&DAT_00040160);
    dlt_user_log_write_finish(auStack_830);
  }
  if ((param_3 == (char *)0x0) || (param_1 == 1 && param_2 != 1)) {
    if ((DAT_00040268 != (char *)0x0) &&
       (('\x01' < *DAT_00040268 &&
        (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)))) {
      dlt_user_log_write_string(auStack_830,"RESET TO DEFAULT>>");
      dlt_user_log_write_string(auStack_830,"persadmin_data_restore_to_default");
      dlt_user_log_write_string(auStack_830,": invalid param");
      dlt_user_log_write_finish(auStack_830);
    }
    return -0x130001;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_830,"persadmin_data_restore_to_default");
    dlt_user_log_write_string(auStack_830,": load custom plugins ...");
    dlt_user_log_write_finish(auStack_830);
  }
  iVar1 = FUN_0002d338();
  if (iVar1 < 0) {
    return iVar1;
  }
  if (param_1 == 1) {
    if (param_4 == 0xffffffff) {
      local_83c = param_1;
    }
    else {
      local_83c = 0;
    }
    if (*param_3 == '\0') {
      iVar1 = FUN_0001f6d4(&local_840);
    }
    else {
      iVar1 = FUN_0001f514(param_3,&local_840);
    }
LAB_0001ff28:
    if (iVar1 < 0) goto LAB_00020048;
    snprintf((char *)&DAT_00040160,0x100,": ... bytes deleted <%d> ... <%s>",iVar1,"OK");
    if ((DAT_00040268 != (char *)0x0) && ('\x04' < *DAT_00040268)) goto LAB_0002008c;
  }
  else {
    if (param_1 == 0) {
      local_83c = 2;
      iVar1 = FUN_0001f6d4(&local_840);
      goto LAB_0001ff28;
    }
    if (param_1 == 2) {
      local_83c = param_1;
      iVar1 = FUN_0001f514(param_3,&local_840);
      goto LAB_0001ff28;
    }
    iVar1 = -0x130001;
LAB_00020048:
    snprintf((char *)&DAT_00040160,0x100,": ... bytes deleted <%d> ... <%s>",iVar1,"FAILED");
    if (DAT_00040268 == (char *)0x0) {
      return iVar1;
    }
    if (*DAT_00040268 < '\x02') {
      return iVar1;
    }
LAB_0002008c:
    iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_830);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_830,"RESET TO DEFAULT>>");
      dlt_user_log_write_string(auStack_830,"persadmin_data_restore_to_default");
      dlt_user_log_write_string(auStack_830,&DAT_00040160);
      dlt_user_log_write_finish(auStack_830);
    }
    if (iVar1 < 0) {
      return iVar1;
    }
  }
  iVar2 = FUN_0002d590();
  if (iVar2 < 0) {
    snprintf((char *)&DAT_00040160,0x100,": pas_custPlug_syncPlugins() ... <%s>","FAILED");
    if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_000201b4;
  }
  else {
    snprintf((char *)&DAT_00040160,0x100,": pas_custPlug_syncPlugins() ... <%s>","OK");
    if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x05')) goto LAB_000201b4;
  }
  iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_830);
  if (0 < iVar3) {
    dlt_user_log_write_string(auStack_830,"RESET TO DEFAULT>>");
    dlt_user_log_write_string(auStack_830,"persadmin_data_restore_to_default");
    dlt_user_log_write_string(auStack_830,&DAT_00040160);
    dlt_user_log_write_finish(auStack_830);
  }
LAB_000201b4:
  FUN_0002d3a0();
  if (iVar2 < 0) {
    iVar1 = iVar2;
  }
  return iVar1;
}



//==== FUN_00020280 @ 00020280 size=368

undefined4 FUN_00020280(char *param_1,char *param_2)

{
  int iVar1;
  undefined4 uVar2;
  char acStack_920 [256];
  undefined1 auStack_820 [2072];
  
  snprintf(acStack_920,0x100,"%s/%s/%s%s","/Data/mnt-wt",param_2,"shared_group_",param_1);
  iVar1 = FUN_000144bc(acStack_920,0);
  if ((iVar1 == 0) || (iVar1 = FUN_00014e9c(acStack_920), iVar1 != 0)) {
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - delete <%s> ... %s","pas_conf_removeMemberFromGroup",
             acStack_920,"OK");
    if (DAT_00040268 == (char *)0x0) {
      return 1;
    }
    uVar2 = 1;
    if (*DAT_00040268 < '\x06') {
      return 1;
    }
  }
  else {
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - delete <%s> ... %s","pas_conf_removeMemberFromGroup",
             acStack_920,"FAILED");
    if (DAT_00040268 == (char *)0x0) {
      return 0;
    }
    uVar2 = 0;
    if (*DAT_00040268 < '\x02') {
      return 0;
    }
  }
  iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_820);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"CONF >> ");
    dlt_user_log_write_string(auStack_820,&DAT_0003ed8c);
    dlt_user_log_write_finish(auStack_820);
  }
  return uVar2;
}



//==== FUN_000203f0 @ 000203f0 size=620

int FUN_000203f0(char *param_1,undefined4 param_2)

{
  size_t sVar1;
  void *__ptr;
  size_t sVar2;
  uint uVar3;
  int iVar4;
  char *__format;
  undefined4 uVar5;
  int iVar6;
  int iVar7;
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  sVar1 = FUN_00015ef8(param_1,param_2,0);
  if ((int)sVar1 < 1) {
    if (sVar1 != 0) {
      return 0;
    }
    iVar7 = 1;
  }
  else {
    __ptr = malloc(sVar1);
    if (__ptr == (void *)0x0) {
      return 0;
    }
    iVar7 = 0;
    sVar2 = FUN_00016100(param_1,__ptr,sVar1,param_2,0);
    if (sVar2 == sVar1) {
      iVar6 = 0;
      do {
        snprintf(acStack_940,0x100,"%s/%s",param_1,(char *)((int)__ptr + iVar6));
        iVar7 = FUN_000144bc(acStack_940,1);
        if (iVar7 < 0) {
          iVar7 = FUN_000144bc(acStack_940,0);
          if (-1 < iVar7) {
            uVar3 = FUN_00014e9c(acStack_940);
            __format = "%s - persadmin_delete_file(%s) returned <%d>";
            goto LAB_000204e8;
          }
          snprintf((char *)&DAT_0003ed8c,0x200,"%s - invalid path <%s>",
                   "pas_conf_deleteFolderContent",acStack_940);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar7 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar7)) {
            dlt_user_log_write_string(auStack_840,"CONF >> ");
            dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
            dlt_user_log_write_finish(auStack_840);
          }
LAB_00020640:
          iVar7 = 0;
          break;
        }
        uVar3 = FUN_00014bb0();
        __format = "%s - persadmin_delete_folder(%s) returned <%d>";
LAB_000204e8:
        iVar7 = -((int)~uVar3 >> 0x1f);
        snprintf((char *)&DAT_0003ed8c,0x200,__format,"pas_conf_deleteFolderContent",acStack_940,
                 uVar3);
        if (DAT_00040268 != (char *)0x0) {
          if (iVar7 == 0) {
            if (*DAT_00040268 < '\x02') goto LAB_00020640;
            uVar5 = 2;
          }
          else {
            if (*DAT_00040268 < '\x06') {
              iVar7 = 1;
              goto LAB_00020560;
            }
            uVar5 = 6;
          }
          iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar5);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_840,"CONF >> ");
            dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
            dlt_user_log_write_finish(auStack_840);
          }
        }
LAB_00020560:
        sVar1 = strlen((char *)((int)__ptr + iVar6));
        iVar6 = iVar6 + sVar1 + 1;
        if (iVar6 < (int)sVar2) {
          iVar4 = iVar7;
        }
        else {
          iVar4 = 0;
        }
      } while (iVar4 != 0);
    }
    free(__ptr);
  }
  return iVar7;
}



//==== FUN_00020660 @ 00020660 size=3200

undefined4 FUN_00020660(char *param_1,char *param_2,int param_3)

{
  byte bVar1;
  char cVar2;
  bool bVar3;
  int iVar4;
  void *pvVar5;
  int iVar6;
  size_t sVar7;
  undefined4 uVar8;
  int *piVar9;
  int iVar10;
  uint uVar11;
  bool bVar12;
  char *pcVar13;
  char *pcVar14;
  uint uVar15;
  int iVar16;
  undefined4 *puVar17;
  uint uVar18;
  char *param4;
  size_t sVar19;
  int iVar20;
  char *local_8b8;
  char *local_8b4;
  undefined4 local_8a4;
  char *local_8a0 [3];
  int local_894;
  char *pcStack_890;
  int local_88c;
  char *local_888;
  char *local_884;
  undefined4 uStack_880;
  int local_87c;
  char *local_878;
  undefined *puStack_874;
  undefined4 uStack_870;
  undefined4 uStack_86c;
  int local_864;
  int local_850;
  undefined1 auStack_840 [2076];
  
  pcVar13 = (char *)(param_3 + 0x10d);
  snprintf((char *)(param_3 + 5),0x100,"%s",param_1);
  snprintf(pcVar13,0x100,"%s/%s",param_1,"resource-table-cfg.itz");
  iVar4 = persComRctOpen(pcVar13,1);
  *(int *)(param_3 + 0x210) = iVar4;
  if (iVar4 < 0) {
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - persComRctOpen(%s) returned <%d>",
             "pas_conf_getContextInstallFolder",pcVar13,iVar4);
    if (DAT_00040268 == (char *)0x0) {
      return 0;
    }
    if (*DAT_00040268 < '\x02') {
      return 0;
    }
    bVar12 = false;
  }
  else {
    bVar12 = true;
    *(undefined1 *)(param_3 + 0x10c) = 1;
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - persComRctOpen(%s) returned <%d>",
             "pas_conf_getContextInstallFolder",pcVar13,iVar4);
    if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) goto LAB_00020770;
  }
  iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
  if (0 < iVar4) {
    dlt_user_log_write_string(auStack_840,"CONF >> ");
    dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
    dlt_user_log_write_finish(auStack_840);
  }
  if (!bVar12) {
    return 0;
  }
LAB_00020770:
  puVar17 = &local_8a4;
  pcVar13 = (char *)(param_3 + 0x214);
  local_8a4 = 0;
  local_8a0[1] = "cached.itz";
  local_8a0[2] = (char *)0x0;
  pcStack_890 = "wt.itz";
  local_88c = 0;
  local_884 = "default-data.itz";
  uStack_880 = 0;
  local_878 = "configurable-default-data.itz";
  local_888 = (char *)(param_3 + 0x424);
  local_87c = param_3 + 0x52c;
  local_8a0[0] = pcVar13;
  local_894 = param_3 + 0x31c;
  uVar15 = 1;
  do {
    pcVar14 = pcVar13 + 1;
    snprintf(pcVar14,0x100,"%s/%s",param_1,(char *)puVar17[2]);
    iVar4 = persComDbOpen(pcVar14,1);
    *(int *)(pcVar13 + 0x104) = iVar4;
    if (iVar4 < 0) {
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - persComDbOpen(%s) returned <%d>",
               "pas_conf_getContextInstallFolder",pcVar14,iVar4);
      if (DAT_00040268 == (char *)0x0) {
        return 0;
      }
      if (*DAT_00040268 < '\x02') {
        return 0;
      }
      bVar12 = false;
      uVar8 = 2;
      bVar3 = false;
LAB_00021288:
      iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar8);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_840,"CONF >> ");
        dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    else {
      bVar3 = true;
      *pcVar13 = '\x01';
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - persComDbOpen(%s) returned <%d>",
               "pas_conf_getContextInstallFolder",pcVar14,iVar4);
      if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
        uVar8 = 6;
        bVar12 = uVar15 < 4;
        goto LAB_00021288;
      }
      if (uVar15 < 4) {
        bVar12 = true;
      }
      else {
        bVar12 = false;
      }
    }
    puVar17 = puVar17 + 3;
    if (!bVar12) break;
    pcVar13 = local_8a0[uVar15 * 3];
    uVar15 = uVar15 + 1;
  } while( true );
  if (!bVar3) {
    return 0;
  }
  pcVar13 = (char *)(param_3 + 0x634);
  local_8a4 = 1;
  local_8a0[1] = "";
  local_8a0[2] = (char *)0x6;
  local_894 = 1;
  pcStack_890 = (char *)0x1;
  local_888 = "/file";
  local_884 = (char *)0x6;
  uStack_880 = 1;
  local_87c = 1;
  puStack_874 = &DAT_00034478;
  uStack_870 = 6;
  uStack_86c = 1;
  local_8a0[0] = pcVar13;
  local_88c = param_3 + 0x73c;
  local_878 = (char *)(param_3 + 0x844);
  uVar15 = 0;
  piVar9 = &local_88c;
  do {
    pcVar14 = pcVar13 + 1;
    snprintf(pcVar14,0x100,"%s%s",param_2,(char *)piVar9[-4]);
    iVar4 = FUN_000144bc(pcVar14,(char)piVar9[-6]);
    if (iVar4 < 0) {
      bVar1 = *(byte *)(piVar9 + -2);
      *pcVar13 = '\0';
      uVar18 = 1 - bVar1;
      if (1 < bVar1) {
        uVar18 = 0;
      }
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - %s <<%s>>","pas_conf_getContextInstallFolder",
               "Not found",pcVar14);
      if (DAT_00040268 != (char *)0x0) {
        if (uVar18 != 0) goto LAB_0002095c;
        if ('\x01' < *DAT_00040268) {
          uVar8 = 2;
          goto LAB_0002096c;
        }
      }
    }
    else {
      *pcVar13 = '\x01';
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - %s <<%s>>","pas_conf_getContextInstallFolder",
               "Found",pcVar14);
      uVar18 = 1;
      if (DAT_00040268 != (char *)0x0) {
LAB_0002095c:
        if ('\x05' < *DAT_00040268) {
          uVar8 = 6;
LAB_0002096c:
          iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar8);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_840,"CONF >> ");
            dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
    }
    uVar15 = uVar15 + 1;
    if (uVar15 < 3) {
      uVar11 = uVar18 & 1;
    }
    else {
      uVar11 = 0;
    }
    if (uVar11 == 0) break;
    pcVar13 = (char *)*piVar9;
    piVar9 = piVar9 + 5;
  } while( true );
  if (uVar18 == 0) {
    return 0;
  }
  local_8b8 = "Found";
  memcpy(&local_8a4,&DAT_00032530,100);
  pcVar13 = (char *)(param_3 + 0x94c);
  local_8a0[0] = pcVar13;
  local_88c = param_3 + 0xa54;
  local_878 = (char *)(param_3 + 0xb5c);
  local_864 = param_3 + 0xc64;
  local_850 = param_3 + 0xd6c;
  local_8b4 = "Not found";
  uVar15 = 0;
  piVar9 = &local_88c;
  do {
    param4 = (char *)piVar9[-4];
    pcVar14 = pcVar13 + 1;
    snprintf(pcVar14,0x100,"%s/%s",param_2,param4);
    iVar4 = FUN_000144bc(pcVar14,(char)piVar9[-6]);
    if (iVar4 < 0) {
      iVar4 = piVar9[-2];
      *pcVar13 = '\0';
      pcVar13[0x104] = -1;
      pcVar13[0x105] = -1;
      pcVar13[0x106] = -1;
      pcVar13[0x107] = -1;
      uVar18 = (uint)((char)iVar4 == '\0');
      pcVar13 = "Not found";
    }
    else {
      iVar4 = piVar9[-3];
      *pcVar13 = '\x01';
      uVar11 = FUN_0000fe84(pcVar14,iVar4);
      *(uint *)(pcVar13 + 0x104) = uVar11;
      uVar18 = -((int)~uVar11 >> 0x1f);
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - persAdmCfgFileOpen(<%s>, %d) returned <%d>",
               "pas_conf_getContextInstallFolder",pcVar14,iVar4,uVar11);
      if (DAT_00040268 == (char *)0x0) {
LAB_00020cdc:
        cVar2 = *pcVar13;
      }
      else {
        if (uVar18 == 0) {
          if ('\x01' < *DAT_00040268) {
            uVar8 = 2;
            goto LAB_00020c9c;
          }
          goto LAB_00020cdc;
        }
        if ('\x05' < *DAT_00040268) {
          uVar8 = 6;
LAB_00020c9c:
          iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar8);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_840,"CONF >> ");
            dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
            dlt_user_log_write_finish(auStack_840);
          }
          goto LAB_00020cdc;
        }
        cVar2 = *pcVar13;
        uVar18 = 1;
      }
      pcVar13 = local_8b4;
      if (cVar2 != '\0') {
        pcVar13 = local_8b8;
      }
    }
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - %s <<%s>>","pas_conf_getContextInstallFolder",pcVar13
             ,param4);
    if (DAT_00040268 != (char *)0x0) {
      if (uVar18 == 0) {
        if (*DAT_00040268 < '\x02') {
          return 0;
        }
        uVar8 = 2;
      }
      else {
        if (*DAT_00040268 < '\x06') goto LAB_00020c14;
        uVar8 = 6;
      }
      iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar8);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_840,"CONF >> ");
        dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
        dlt_user_log_write_finish(auStack_840);
      }
    }
LAB_00020c14:
    uVar15 = uVar15 + 1;
    if (uVar15 < 5) {
      uVar11 = uVar18 & 1;
    }
    else {
      uVar11 = 0;
    }
    if (uVar11 == 0) break;
    pcVar13 = (char *)*piVar9;
    piVar9 = piVar9 + 5;
  } while( true );
  if (uVar18 == 0) {
    return 0;
  }
  if (*(char *)(param_3 + 0x94c) == '\0') {
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - %s NOT available",
             "pas_conf_createListsForInstallFolder",(char *)(param_3 + 0x94d));
joined_r0x00020da8:
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_840,"CONF >> ");
      dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else {
    iVar4 = FUN_00010590(*(undefined4 *)(param_3 + 0xa50));
    *(int *)(param_3 + 0xe74) = iVar4;
    snprintf((char *)&DAT_0003ed8c,0x200,
             "%s - persAdmCfgRctGetSizeResourcesList(hSrcRct) returned %d",
             "pas_conf_createListsForInstallFolder",iVar4);
    if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
       (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6), 0 < iVar4)) {
      dlt_user_log_write_string(auStack_840,"CONF >> ");
      dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
      dlt_user_log_write_finish(auStack_840);
    }
    sVar19 = *(size_t *)(param_3 + 0xe74);
    if ((int)sVar19 < 1) {
      if (sVar19 == 0) {
LAB_00020ed0:
        iVar4 = persComRctGetSizeResourcesList(*(undefined4 *)(param_3 + 0x210));
        *(int *)(param_3 + 0xe7c) = iVar4;
        snprintf((char *)&DAT_0003ed8c,0x200,
                 "%s - persComRctGetSizeResourcesList(hDestRctDB) returned %d",
                 "pas_conf_createListsForInstallFolder",iVar4);
        if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
           (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6), 0 < iVar4)) {
          dlt_user_log_write_string(auStack_840,"CONF >> ");
          dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
          dlt_user_log_write_finish(auStack_840);
        }
        sVar19 = *(size_t *)(param_3 + 0xe7c);
        if ((int)sVar19 < 1) {
          if (sVar19 == 0) {
LAB_0002118c:
            snprintf((char *)&DAT_0003ed8c,0x200,"%s - No obsolete resources...",
                     "pas_conf_createListsForInstallFolder");
            if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
               (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6), 0 < iVar4)) {
              dlt_user_log_write_string(auStack_840,"CONF >> ");
              dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
              dlt_user_log_write_finish(auStack_840);
            }
            *(undefined4 *)(param_3 + 0xe84) = 0;
            *(undefined4 *)(param_3 + 0xe88) = 0;
LAB_00021060:
            snprintf((char *)&DAT_0003ed8c,0x200,"%s - create lists... %s",
                     "pas_conf_getContextInstallFolder","OK");
            if (DAT_00040268 == (char *)0x0) {
              return 1;
            }
            uVar8 = 1;
            if (*DAT_00040268 < '\x06') {
              return 1;
            }
            goto LAB_00020e44;
          }
        }
        else {
          pvVar5 = malloc(sVar19);
          *(void **)(param_3 + 0xe80) = pvVar5;
          if (pvVar5 != (void *)0x0) {
            sVar19 = persComRctGetResourcesList(*(undefined4 *)(param_3 + 0x210),pvVar5,sVar19);
            sVar7 = *(size_t *)(param_3 + 0xe7c);
            if (sVar19 != sVar7) {
              pcVar13 = "%s - persComRctGetResourcesList returned %d (expected %d)";
              goto LAB_00020d98;
            }
            if ((int)sVar19 < 1) goto LAB_0002118c;
            iVar4 = 0;
            *(undefined4 *)(param_3 + 0xe84) = 0;
            pvVar5 = malloc(sVar19);
            *(void **)(param_3 + 0xe88) = pvVar5;
            if (pvVar5 != (void *)0x0) {
              iVar20 = 0;
              do {
                iVar10 = 0;
                iVar16 = *(int *)(param_3 + 0xe74);
                pcVar13 = (char *)(*(int *)(param_3 + 0xe80) + iVar20);
                do {
                  if (iVar16 <= iVar10) {
                    strcpy((char *)(*(int *)(param_3 + 0xe88) + iVar4),pcVar13);
                    sVar19 = strlen(pcVar13);
                    iVar4 = sVar19 + 1 + *(int *)(param_3 + 0xe84);
                    *(int *)(param_3 + 0xe84) = iVar4;
                    snprintf((char *)&DAT_0003ed8c,0x200,
                             "%s - obsolete resource <<%s>> list(size=%d, pos=%d)",
                             "pas_conf_createListsForInstallFolder",pcVar13,iVar4,iVar4);
                    if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                       (iVar10 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6), 0 < iVar10))
                    {
                      dlt_user_log_write_string(auStack_840,"CONF >> ");
                      dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
                      dlt_user_log_write_finish(auStack_840);
                    }
                    break;
                  }
                  pcVar14 = (char *)(*(int *)(param_3 + 0xe78) + iVar10);
                  sVar19 = strlen(pcVar14);
                  iVar10 = iVar10 + sVar19 + 1;
                  iVar6 = strcmp(pcVar13,pcVar14);
                } while (iVar6 != 0);
                sVar19 = strlen(pcVar13);
                iVar20 = iVar20 + sVar19 + 1;
              } while (iVar20 < *(int *)(param_3 + 0xe7c));
              goto LAB_00021060;
            }
          }
        }
      }
    }
    else {
      pvVar5 = malloc(sVar19);
      *(void **)(param_3 + 0xe78) = pvVar5;
      if (pvVar5 != (void *)0x0) {
        sVar19 = FUN_0001060c(*(undefined4 *)(param_3 + 0xa50),pvVar5,sVar19);
        sVar7 = *(size_t *)(param_3 + 0xe74);
        if (sVar19 == sVar7) goto LAB_00020ed0;
        pcVar13 = "%s - persAdmCfgRctGetResourcesList returned %d (expected %d)";
LAB_00020d98:
        snprintf((char *)&DAT_0003ed8c,0x200,pcVar13,"pas_conf_createListsForInstallFolder",sVar19,
                 sVar7);
        goto joined_r0x00020da8;
      }
    }
  }
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - create lists... %s","pas_conf_getContextInstallFolder",
           "FAILED");
  if (DAT_00040268 == (char *)0x0) {
    return 0;
  }
  if (*DAT_00040268 < '\x02') {
    return 0;
  }
  uVar8 = 0;
LAB_00020e44:
  iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
  if (iVar4 < 1) {
    return uVar8;
  }
  dlt_user_log_write_string(auStack_840,"CONF >> ");
  dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
  dlt_user_log_write_finish(auStack_840);
  return uVar8;
}



//==== FUN_000212f4 @ 000212f4 size=1248

int FUN_000212f4(char *param_1,int param_2,int param_3,int *param_4,int param_5)

{
  size_t param5;
  char *pcVar1;
  int iVar2;
  size_t param6;
  int iVar3;
  int iVar4;
  char *pcVar5;
  int iVar6;
  int iVar7;
  undefined *puVar8;
  int local_958;
  int local_94c;
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  memset(acStack_940,0,0x100);
  if (DAT_0003e634 != '\0') {
    iVar4 = 1;
    iVar7 = 0;
    DAT_0003e634 = '\0';
    do {
      iVar6 = 1;
      pcVar5 = &DAT_0003f22c + iVar7;
      pcVar1 = &DAT_0003ef8c + iVar7;
      do {
        snprintf(pcVar1,0x20,"%s/%d/%s/%d/","/user",iVar4,"seat",iVar6);
        puVar8 = &DAT_0002f754;
        iVar3 = iVar6 + 1;
        iVar2 = iVar6;
        snprintf(pcVar5,0x20,"%s/%d/%s/%d/","user",iVar4,"seat",iVar6);
        iVar6 = iVar3;
        pcVar5 = pcVar5 + 0x20;
        pcVar1 = pcVar1 + 0x20;
      } while (iVar3 != 5);
      iVar4 = iVar4 + 1;
      iVar7 = iVar7 + 0x80;
    } while (iVar4 != 5);
    pcVar5 = &DAT_0003f42c;
    pcVar1 = &DAT_0003f18c;
    iVar4 = 1;
    do {
      snprintf(pcVar1,0x20,"%s/%d/","/user",iVar4);
      iVar6 = iVar4 + 1;
      iVar7 = iVar4;
      snprintf(pcVar5,0x20,"%s/%d/","user",iVar4);
      pcVar5 = pcVar5 + 0x20;
      pcVar1 = pcVar1 + 0x20;
      iVar4 = iVar6;
    } while (iVar6 != 5);
    snprintf(&DAT_0003f20c,0x20,"%s/","/node",iVar7,puVar8,iVar2);
    snprintf(&DAT_0003f4ac,0x20,"%s/","node");
    snprintf(&DAT_0003f4cc,0x20,"%s/","defaultData");
    snprintf(&DAT_0003f4ec,0x20,"%s/","configurableDefaultData");
    DAT_0003f510 = 0x17;
    DAT_0003f50c = 0x15;
  }
  if (*param_4 < 1) {
    local_94c = 0;
  }
  else {
    local_94c = 0;
    local_958 = 0;
    do {
      pcVar5 = (char *)(param_4[1] + local_958);
      param5 = strlen(pcVar5);
      snprintf((char *)&DAT_0003ed8c,0x200,"%s pos=%d len=%d <%s>","pas_conf_filterResourcesList",
               local_958,param5,pcVar5);
      if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
         (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_840,"CONF >> ");
        dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
        dlt_user_log_write_finish(auStack_840);
      }
      pcVar1 = strstr(pcVar5,param_1);
      if (pcVar1 != (char *)0x0) {
        if (param_3 == 0) {
          iVar4 = DAT_0003f510;
          if (param_2 != 0) {
            iVar4 = DAT_0003f510 + -2;
          }
        }
        else {
          iVar4 = DAT_0003f50c;
        }
        if (0 < iVar4) {
          iVar7 = 0;
          iVar6 = 0;
          do {
            puVar8 = &DAT_0003f22c;
            if (param_3 != 0) {
              puVar8 = &DAT_0003ef8c;
            }
            snprintf(acStack_940,0x100,"%s%s",puVar8 + iVar7,param_1);
            iVar6 = iVar6 + 1;
            snprintf((char *)&DAT_0003ed8c,0x200,"%s <%s> vs <%s> vs <%s>",
                     "pas_conf_filterResourcesList",acStack_940,param_1,pcVar5);
            iVar7 = iVar7 + 0x20;
            if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
              iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6);
              if (0 < iVar2) {
                dlt_user_log_write_string(auStack_840,"CONF >> ");
                dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
                dlt_user_log_write_finish(auStack_840);
              }
            }
            iVar2 = strcmp(acStack_940,pcVar5);
            if (iVar2 == 0) {
              strcpy((char *)(param_5 + local_94c),pcVar5);
              param6 = strlen(pcVar5);
              local_94c = local_94c + param5 + 1;
              snprintf((char *)&DAT_0003ed8c,0x200,"%s Filtered in <%s> <%s> size=%d pos=%d",
                       "pas_conf_filterResourcesList",pcVar5,param_1,param6,local_94c);
              if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                 (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6), 0 < iVar4)) {
                dlt_user_log_write_string(auStack_840,"CONF >> ");
                dlt_user_log_write_string(auStack_840,&DAT_0003ed8c);
                dlt_user_log_write_finish(auStack_840);
              }
              break;
            }
          } while (iVar6 != iVar4);
        }
      }
      local_958 = local_958 + param5 + 1;
    } while (local_958 < *param_4);
  }
  return local_94c;
}



//==== FUN_000217e0 @ 000217e0 size=740

int FUN_000217e0(undefined4 param_1,undefined4 param_2)

{
  size_t sVar1;
  void *__ptr;
  size_t sVar2;
  int iVar3;
  int iVar4;
  uint param5;
  undefined4 uVar5;
  int iVar6;
  char *param4;
  int iVar7;
  void *local_844;
  size_t local_840;
  void *local_83c;
  
  sVar1 = persComDbGetSizeKeysList(param_2);
  snprintf((char *)&DAT_0003ed8c,0x200,"%s persComDbGetSizeKeysList() returned <%d>",
           "pas_conf_deleteNonDefaultDataForKeyTypeResource",sVar1);
  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
     (iVar7 = dlt_user_log_write_start(&DAT_00040260,&local_840,6), 0 < iVar7)) {
    dlt_user_log_write_string(&local_840,"CONF >> ");
    dlt_user_log_write_string(&local_840,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_840);
  }
  if ((int)sVar1 < 1) {
    if (sVar1 != 0) {
      snprintf((char *)&DAT_0003ed8c,0x200,"%s persComDbGetSizeKeysList() FAILED err=<%d>",
               "pas_conf_deleteNonDefaultDataForKeyTypeResource",sVar1);
      if (DAT_00040268 == (char *)0x0) {
        return 0;
      }
      if (*DAT_00040268 < '\x02') {
        return 0;
      }
      iVar7 = dlt_user_log_write_start(&DAT_00040260,&local_840,2);
      if (iVar7 < 1) {
        return 0;
      }
      dlt_user_log_write_string(&local_840,"CONF >> ");
      dlt_user_log_write_string(&local_840,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_840);
      return 0;
    }
    iVar7 = 1;
    local_844 = (void *)0x0;
  }
  else {
    local_844 = malloc(sVar1);
    if (local_844 == (void *)0x0) {
      return 0;
    }
    __ptr = malloc(sVar1);
    if (__ptr != (void *)0x0) {
      sVar2 = persComDbGetKeysList(param_2,local_844,sVar1);
      if (sVar2 == sVar1) {
        iVar6 = 0;
        local_840 = sVar1;
        local_83c = local_844;
        iVar3 = FUN_000212f4(param_1,0,1,&local_840,__ptr);
        if (iVar3 < 1) {
          iVar7 = 1;
        }
        else {
          do {
            param4 = (char *)((int)__ptr + iVar6);
            param5 = persComDbDeleteKey(param_2,param4);
            snprintf((char *)&DAT_0003ed8c,0x200,"%s persComDbDeleteKey(<%s>)returned <%d>",
                     "pas_conf_deleteNonDefaultDataForKeyTypeResource",param4,param5);
            iVar7 = -((int)~param5 >> 0x1f);
            if (DAT_00040268 != (char *)0x0) {
              if (iVar7 == 0) {
                if ('\x01' < *DAT_00040268) {
                  uVar5 = 2;
LAB_000219f4:
                  iVar4 = dlt_user_log_write_start(&DAT_00040260,&local_840,uVar5);
                  if (0 < iVar4) {
                    dlt_user_log_write_string(&local_840,"CONF >> ");
                    dlt_user_log_write_string(&local_840,&DAT_0003ed8c);
                    dlt_user_log_write_finish(&local_840);
                  }
                }
              }
              else if ('\x05' < *DAT_00040268) {
                uVar5 = 6;
                goto LAB_000219f4;
              }
            }
            sVar1 = strlen(param4);
            iVar6 = iVar6 + sVar1 + 1;
            iVar4 = iVar7;
            if (iVar3 <= iVar6) {
              iVar4 = 0;
            }
          } while (iVar4 != 0);
        }
      }
      else {
        iVar7 = 0;
      }
      goto LAB_00021888;
    }
    iVar7 = 0;
  }
  if (local_844 == (void *)0x0) {
    return iVar7;
  }
  __ptr = (void *)0x0;
LAB_00021888:
  free(local_844);
  if (__ptr != (void *)0x0) {
    free(__ptr);
  }
  return iVar7;
}



//==== FUN_00021ac8 @ 00021ac8 size=380

undefined4 FUN_00021ac8(int param_1)

{
  int iVar1;
  int *piVar2;
  int *piVar3;
  int **ppiVar4;
  int *local_44;
  int *local_40;
  int local_3c;
  int *local_38;
  int *local_34;
  int *local_30;
  int local_2c;
  int local_28;
  int *local_24 [2];
  
  local_3c = param_1 + 0x528;
  local_30 = (int *)(param_1 + 0xb58);
  piVar2 = (int *)(param_1 + 0x318);
  piVar3 = (int *)(param_1 + 0xa50);
  local_28 = param_1 + 0xd68;
  local_40 = (int *)(param_1 + 0x420);
  local_38 = (int *)(param_1 + 0x630);
  local_2c = param_1 + 0xc60;
  local_24[0] = (int *)(param_1 + 0xe70);
  local_44 = piVar2;
  local_34 = piVar3;
  if (-1 < *(int *)(param_1 + 0x210)) {
    persComRctClose();
    *(undefined4 *)(param_1 + 0x210) = 0xffffffff;
  }
  iVar1 = *piVar2;
  ppiVar4 = &local_44;
  while( true ) {
    if (-1 < iVar1) {
      persComDbClose();
      *piVar2 = -1;
    }
    if (ppiVar4 == &local_38) break;
    ppiVar4 = ppiVar4 + 1;
    piVar2 = *ppiVar4;
    iVar1 = *piVar2;
  }
  iVar1 = *piVar3;
  ppiVar4 = &local_34;
  while( true ) {
    if (-1 < iVar1) {
      FUN_0001011c();
      *piVar3 = -1;
    }
    if (ppiVar4 == local_24) break;
    ppiVar4 = ppiVar4 + 1;
    piVar3 = *ppiVar4;
    iVar1 = *piVar3;
  }
  if ((-1 < *(int *)(param_1 + 0xe74)) && (*(void **)(param_1 + 0xe78) != (void *)0x0)) {
    free(*(void **)(param_1 + 0xe78));
    *(undefined4 *)(param_1 + 0xe78) = 0;
    *(undefined4 *)(param_1 + 0xe74) = 0;
  }
  if ((-1 < *(int *)(param_1 + 0xe7c)) && (*(void **)(param_1 + 0xe80) != (void *)0x0)) {
    free(*(void **)(param_1 + 0xe80));
    *(undefined4 *)(param_1 + 0xe80) = 0;
    *(undefined4 *)(param_1 + 0xe7c) = 0;
  }
  if ((-1 < *(int *)(param_1 + 0xe84)) && (*(void **)(param_1 + 0xe88) != (void *)0x0)) {
    free(*(void **)(param_1 + 0xe88));
    *(undefined4 *)(param_1 + 0xe88) = 0;
    *(undefined4 *)(param_1 + 0xe84) = 0;
  }
  return 1;
}



//==== FUN_00021cb4 @ 00021cb4 size=220

undefined4 FUN_00021cb4(void)

{
  int iVar1;
  undefined4 uVar2;
  group *pgVar3;
  code *UNRECOVERED_JUMPTABLE;
  undefined1 auStack_820 [2072];
  
  pgVar3 = getgrnam("persistency");
  if (pgVar3 != (group *)0x0) {
    return 1;
  }
  snprintf((char *)&DAT_0003ed8c,0x200,": getgrnam(%s) failed => skip setting of access rights",
           "persistency");
  if (DAT_00040268 == (char *)0x0) {
    return 0;
  }
  if (*DAT_00040268 < '\x04') {
    return 0;
  }
  iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_820,4);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"CONF >> ");
    dlt_user_log_write_string(auStack_820,"pas_conf_checkIfPossibleToSetAccessRights");
    dlt_user_log_write_string(auStack_820,&DAT_0003ed8c);
    dlt_user_log_write_finish(auStack_820);
  }
                    /* WARNING: Could not recover jumptable at 0x00021cac. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  uVar2 = (*UNRECOVERED_JUMPTABLE)(0);
  return uVar2;
}



//==== FUN_00021d24 @ 00021d24 size=248

void FUN_00021d24(char *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined1 param_5)

{
  int iVar1;
  uint uVar2;
  undefined4 *puVar3;
  char *pcVar4;
  uint uVar5;
  undefined4 local_190 [3];
  char local_184 [100];
  char acStack_120 [260];
  
  memcpy(local_190,&DAT_00032638,0x70);
  iVar1 = FUN_000173d4(param_1,param_2,param_3,param_4,param_5,0x1f8);
  if (-1 < iVar1) {
    pcVar4 = local_184;
    puVar3 = local_190;
    uVar5 = 0;
    do {
      snprintf(acStack_120,0x100,"%s/%s",param_1,*(char **)(pcVar4 + -0xc));
      if (*(char *)(puVar3 + 3) == '\0') {
        uVar2 = FUN_000170d4(acStack_120,*(undefined4 *)(pcVar4 + -8),param_3,0,param_5,puVar3[2]);
      }
      else {
        uVar2 = FUN_000173d4(acStack_120,*(undefined4 *)(pcVar4 + -8),param_3,0,param_5,puVar3[2]);
      }
      uVar5 = uVar5 + 1;
      uVar2 = ~uVar2 >> 0x1f;
      puVar3 = puVar3 + 4;
      pcVar4 = pcVar4 + 0x10;
      if (6 < uVar5) {
        uVar2 = 0;
      }
    } while (uVar2 != 0);
  }
  return;
}



//==== FUN_00021e20 @ 00021e20 size=384

undefined4 FUN_00021e20(undefined4 param_1,int param_2,int param_3,int *param_4)

{
  int iVar1;
  char *__format;
  int local_82c;
  undefined1 auStack_828 [2076];
  
  if (param_3 < 0) {
LAB_00021ea0:
    *param_4 = *(int *)(&DAT_000326d4 + param_2 * 0xc);
    return 1;
  }
  iVar1 = FUN_00010c70(param_3,param_1,&local_82c);
  if (iVar1 < 0) {
    if (iVar1 == -0x130005) goto LAB_00021ea0;
    __format = "%s unexpected error =<%d>(0x%X) !!!";
    local_82c = iVar1;
  }
  else {
    if ((&UNK_000326dd)[param_2 * 0xc + local_82c] != '\0') {
      if ((local_82c == 0) || (local_82c == 2)) {
        *param_4 = local_82c;
        return 1;
      }
      *param_4 = 1;
      return 1;
    }
    __format = "%s unexpected exception <%d> for install rule <%d> !!!";
    iVar1 = param_2;
  }
  snprintf((char *)&DAT_0003ed8c,0x200,__format,"pas_conf_getConfigurationNeededForResource",iVar1,
           local_82c);
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"CONF >> ");
    dlt_user_log_write_string(auStack_828,&DAT_0003ed8c);
    dlt_user_log_write_finish(auStack_828);
  }
  return 0;
}



//==== FUN_00021fa4 @ 00021fa4 size=3344

undefined1 * FUN_00021fa4(undefined4 *param_1,int param_2,undefined4 param_3)

{
  int iVar1;
  size_t sVar2;
  int iVar3;
  size_t param5;
  uint uVar4;
  undefined4 uVar5;
  int iVar6;
  char *param4;
  int iVar7;
  char *pcVar8;
  undefined1 *local_8abc;
  int local_8ab4;
  int local_8ab0;
  undefined4 local_8aac;
  undefined4 local_8aa8;
  undefined4 local_8aa4;
  undefined4 local_8aa0;
  undefined4 local_8a9c;
  undefined1 auStack_8a98 [4];
  uint local_8a94;
  int local_8a90;
  char acStack_89c4 [256];
  char acStack_88c4 [4];
  uint local_88c0;
  int local_88bc;
  char acStack_80ac [16384];
  undefined1 auStack_40ac [132];
  undefined1 auStack_4028 [16388];
  
  local_8aac = param_1[0x84];
  local_8aa8 = 0;
  local_8aa4 = local_8aac;
  local_8aa0 = param_3;
  if (param_2 != 0) {
    local_8aa0 = param_1[0x2d6];
    local_8aa8 = param_1[0x14a];
    local_8aa4 = param_1[0x294];
  }
  iVar6 = 0;
  if (param_2 == 0) {
    local_8aa8 = param_1[0x18c];
    local_8aa4 = param_1[0x294];
    local_8aa0 = param_1[0x318];
  }
  local_8a9c = param_1[0x39c];
  local_8abc = (undefined1 *)0x0;
LAB_00022008:
  if (iVar6 < (int)param_1[0x39d]) {
    do {
      iVar7 = 1;
      param4 = (char *)(param_1[0x39e] + iVar6);
      local_8ab0 = 1;
      iVar1 = FUN_00021e20(param4,*param_1,local_8a9c,&local_8ab0);
      if (iVar1 == 0) {
        snprintf((char *)&DAT_0003ed8c,0x200,
                 "%s - pas_conf_getConfigurationNeededForResource(%s) FAILED. Skip configuration..."
                 ,"pas_conf_configureForDefault",param4);
        if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
           (iVar7 = dlt_user_log_write_start(&DAT_00040260,auStack_40ac,6), 0 < iVar7)) {
          dlt_user_log_write_string(auStack_40ac,"CONF >> ");
          dlt_user_log_write_string(auStack_40ac,&DAT_0003ed8c);
          dlt_user_log_write_finish(auStack_40ac);
        }
      }
      else if (local_8ab0 != 1) {
        if (local_8ab0 == 0) {
          iVar1 = FUN_00010170(local_8aa4,param4,auStack_8a98);
          if (iVar1 < 0) {
LAB_000222dc:
            local_8abc = local_8abc + 1;
            iVar7 = 1;
          }
          else {
            if (local_8a90 == 0) {
              sVar2 = FUN_00010fdc(local_8aa0,param4,auStack_4028,0x4000);
              uVar5 = local_8aa8;
              if (0 < (int)sVar2) {
                param5 = persComDbReadKey(local_8aa8,param4,acStack_80ac,0x4000);
                if ((int)param5 < 1) {
                  if (param5 == 0xffebfffd) goto LAB_000223e0;
                  snprintf((char *)&DAT_0003ed8c,0x200,"%s - persComDbReadKey(%s) returned %d",
                           "pas_conf_updateDefaultDataForResource",param4,param5);
                  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                     (iVar7 = dlt_user_log_write_start(&DAT_00040260,acStack_88c4,2), 0 < iVar7)) {
                    dlt_user_log_write_string(acStack_88c4,"CONF >> ");
                    dlt_user_log_write_string(acStack_88c4,&DAT_0003ed8c);
                    dlt_user_log_write_finish(acStack_88c4);
                  }
                  iVar7 = 0;
                }
                else if ((sVar2 == param5) &&
                        (iVar7 = memcmp(acStack_80ac,auStack_4028,sVar2), iVar7 == 0)) {
                  snprintf((char *)&DAT_0003ed8c,0x200,"%s - Default-data for key %s not updated",
                           "pas_conf_updateDefaultDataForResource",param4);
                  if ((DAT_00040268 != (char *)0x0) &&
                     (('\x05' < *DAT_00040268 &&
                      (iVar7 = dlt_user_log_write_start(&DAT_00040260,acStack_88c4,6), 0 < iVar7))))
                  {
                    dlt_user_log_write_string(acStack_88c4,"CONF >> ");
                    dlt_user_log_write_string(acStack_88c4,&DAT_0003ed8c);
                    dlt_user_log_write_finish(acStack_88c4);
                  }
LAB_0002297c:
                  iVar7 = 1;
                }
                else {
LAB_000223e0:
                  uVar4 = persComDbWriteKey(uVar5,param4,auStack_4028,sVar2);
                  snprintf((char *)&DAT_0003ed8c,0x200,"%s - persComDbWriteKey(%s) returned %d",
                           "pas_conf_updateDefaultDataForResource",param4,uVar4);
                  iVar7 = -((int)~uVar4 >> 0x1f);
                  if (DAT_00040268 != (char *)0x0) {
                    if (iVar7 == 0) {
                      if (*DAT_00040268 < '\x02') goto LAB_00022174;
                      uVar5 = 2;
                    }
                    else {
                      if (*DAT_00040268 < '\x06') goto LAB_0002297c;
                      uVar5 = 6;
                    }
                    iVar1 = dlt_user_log_write_start(&DAT_00040260,acStack_88c4,uVar5);
                    if (0 < iVar1) {
                      dlt_user_log_write_string(acStack_88c4,"CONF >> ");
                      dlt_user_log_write_string(acStack_88c4,&DAT_0003ed8c);
                      dlt_user_log_write_finish(acStack_88c4);
                    }
                  }
                }
              }
            }
LAB_00022174:
            if ((local_8a94 < 2) && (local_8a90 == 1)) {
              if (param_2 == 0) {
                pcVar8 = "configurableDefaultData";
              }
              else {
                pcVar8 = "defaultData";
              }
              snprintf(acStack_89c4,0x100,"%s/%s/%s",(char *)((int)param_1 + 0x73d),pcVar8,param4);
              snprintf(acStack_88c4,0x100,"%s/%s/%s",(char *)((int)param_1 + 5),pcVar8,param4);
              iVar1 = FUN_000144bc(acStack_89c4,0);
              if (iVar1 < 0) {
                snprintf((char *)&DAT_0003ed8c,0x200,"%s - no default data (<%s>) ",
                         "pas_conf_updateDefaultDataForResource",acStack_89c4);
                if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
                  uVar5 = 6;
                  goto LAB_000228d0;
                }
                goto LAB_00022180;
              }
              iVar1 = FUN_000151e0(acStack_89c4,acStack_88c4);
              if (-1 < iVar1) {
                snprintf((char *)&DAT_0003ed8c,0x200,
                         "%s - persadmin_copy_file(<%s>, <%s>) returned %d",
                         "pas_conf_updateDefaultDataForResource",acStack_89c4,acStack_88c4,iVar1);
                if (DAT_00040268 == (char *)0x0) goto LAB_00022180;
                if (iVar7 == 0) {
                  if (*DAT_00040268 < '\x02') goto LAB_00022188;
                  uVar5 = 2;
                }
                else {
                  if (*DAT_00040268 < '\x06') goto LAB_000222dc;
                  iVar7 = 1;
                  uVar5 = 6;
                }
LAB_000228d0:
                iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_40ac,uVar5);
                if (0 < iVar1) {
                  dlt_user_log_write_string(auStack_40ac,"CONF >> ");
                  dlt_user_log_write_string(auStack_40ac,&DAT_0003ed8c);
                  dlt_user_log_write_finish(auStack_40ac);
                }
                goto LAB_00022180;
              }
              snprintf((char *)&DAT_0003ed8c,0x200,
                       "%s - persadmin_copy_file(<%s>, <%s>) returned %d",
                       "pas_conf_updateDefaultDataForResource",acStack_89c4,acStack_88c4,iVar1);
              if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
                iVar7 = 0;
                uVar5 = 2;
                goto LAB_000228d0;
              }
            }
            else {
LAB_00022180:
              if (iVar7 != 0) goto LAB_000222dc;
            }
LAB_00022188:
            iVar7 = 0;
          }
          pcVar8 = "factory";
          if (param_2 == 0) {
            pcVar8 = "configurable";
          }
          if (iVar7 == 0) {
            snprintf((char *)&DAT_0003ed8c,0x200,
                     "%s - pas_conf_updateDefaultDataForResource(<%s>, <%s>) ... %s",
                     "pas_conf_configureForDefault",param4,pcVar8,"FAILED");
            if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) goto LAB_00022b6c;
          }
          else {
            snprintf((char *)&DAT_0003ed8c,0x200,
                     "%s - pas_conf_updateDefaultDataForResource(<%s>, <%s>) ... %s",
                     "pas_conf_configureForDefault",param4,pcVar8,"OK");
            if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) {
              iVar7 = 1;
            }
            else {
LAB_00022b6c:
              iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_40ac);
              if (0 < iVar1) {
                dlt_user_log_write_string(auStack_40ac,"CONF >> ");
                dlt_user_log_write_string(auStack_40ac,&DAT_0003ed8c);
                dlt_user_log_write_finish(auStack_40ac);
              }
            }
          }
        }
        if (local_8ab0 != 2) goto LAB_0002205c;
        iVar3 = FUN_00010170(local_8aa4,param4,acStack_88c4);
        iVar1 = local_88bc;
        uVar5 = local_8aa8;
        if (iVar3 < 0) {
          snprintf((char *)&DAT_0003ed8c,0x200,"%s - persAdmCfgRctRead(%s) failed err=%d",
                   "pas_conf_deleteDefaultDataForResource",param4,iVar3);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar7 = dlt_user_log_write_start(&DAT_00040260,auStack_40ac,2), 0 < iVar7)) {
            dlt_user_log_write_string(auStack_40ac,"CONF >> ");
            dlt_user_log_write_string(auStack_40ac,&DAT_0003ed8c);
            dlt_user_log_write_finish(auStack_40ac);
          }
          goto LAB_000224c8;
        }
        if (local_88c0 < 2) {
          if (local_88bc == 0) {
            iVar3 = persComDbGetKeySize(local_8aa8,param4);
            if (iVar3 < 1) {
              snprintf((char *)&DAT_0003ed8c,0x200,"%s - no default data to be deleted for <%s>",
                       "pas_conf_deleteDefaultDataForResource",param4);
              if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) {
LAB_00022a0c:
                local_8ab4 = 1;
              }
              else {
                iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_40ac,6);
                if (0 < iVar1) {
                  dlt_user_log_write_string(auStack_40ac,"CONF >> ");
                  dlt_user_log_write_string(auStack_40ac,&DAT_0003ed8c);
                  dlt_user_log_write_finish(auStack_40ac);
                }
                local_8ab4 = 1;
              }
            }
            else {
              uVar4 = persComDbDeleteKey(uVar5,param4);
              if (((uint)(uVar4 != 0xffebfffd) & uVar4 >> 0x1f) == 0) {
                snprintf((char *)&DAT_0003ed8c,0x200,"%s - persComDbDeleteKey(%s) ... %s",
                         "pas_conf_deleteDefaultDataForResource",param4,"OK");
                if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) goto LAB_00022a0c;
                uVar5 = 6;
                local_8ab4 = 1;
              }
              else {
                snprintf((char *)&DAT_0003ed8c,0x200,"%s - persComDbDeleteKey(%s) ... %s",
                         "pas_conf_deleteDefaultDataForResource",param4,"FAILED");
                local_8ab4 = 0;
                if ((DAT_00040268 == (char *)0x0) || (local_8ab4 = iVar1, *DAT_00040268 < '\x02'))
                goto LAB_00022874;
                uVar5 = 2;
              }
              iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_40ac,uVar5);
              if (0 < iVar1) {
                dlt_user_log_write_string(auStack_40ac,"CONF >> ");
                dlt_user_log_write_string(auStack_40ac,&DAT_0003ed8c);
                dlt_user_log_write_finish(auStack_40ac);
              }
            }
LAB_00022874:
            if (local_88c0 < 2) goto LAB_000224b4;
LAB_000224bc:
            if (local_8ab4 != 0) goto LAB_0002231c;
          }
          else {
            local_8ab4 = 1;
LAB_000224b4:
            iVar1 = local_88bc;
            if (local_88bc != 1) goto LAB_000224bc;
            pcVar8 = "defaultData";
            if (param_2 == 0) {
              pcVar8 = "configurableDefaultData";
            }
            snprintf(acStack_80ac,0x100,"%s/%s/%s",(char *)((int)param_1 + 5),pcVar8,param4);
            iVar3 = FUN_000144bc(acStack_80ac,0);
            if (iVar3 < 0) {
              snprintf((char *)&DAT_0003ed8c,0x200,"%s - no default data file (<%s>) to be deleted",
                       "pas_conf_deleteDefaultDataForResource",acStack_80ac);
              if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
                uVar5 = 6;
                goto LAB_00022630;
              }
              goto LAB_000224bc;
            }
            iVar3 = FUN_00014e9c(acStack_80ac);
            if (-1 < iVar3) {
              snprintf((char *)&DAT_0003ed8c,0x200,"%s - persadmin_delete_file(<%s>) returned %d",
                       "pas_conf_deleteDefaultDataForResource",acStack_80ac,iVar3);
              if (DAT_00040268 == (char *)0x0) goto LAB_000224bc;
              if (local_8ab4 == 0) {
                if (*DAT_00040268 < '\x02') goto LAB_000224c8;
                uVar5 = 2;
              }
              else {
                if (*DAT_00040268 < '\x06') goto LAB_0002231c;
                uVar5 = 6;
                local_8ab4 = iVar1;
              }
LAB_00022630:
              iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_40ac,uVar5);
              if (0 < iVar1) {
                dlt_user_log_write_string(auStack_40ac,"CONF >> ");
                dlt_user_log_write_string(auStack_40ac,&DAT_0003ed8c);
                dlt_user_log_write_finish(auStack_40ac);
              }
              goto LAB_000224bc;
            }
            snprintf((char *)&DAT_0003ed8c,0x200,"%s - persadmin_delete_file(<%s>) returned %d",
                     "pas_conf_deleteDefaultDataForResource",acStack_80ac,iVar3);
            if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
              local_8ab4 = 0;
              uVar5 = 2;
              goto LAB_00022630;
            }
          }
LAB_000224c8:
          iVar7 = 0;
        }
        else {
LAB_0002231c:
          local_8abc = local_8abc + 1;
        }
        pcVar8 = "factory";
        if (param_2 == 0) {
          pcVar8 = "configurable";
        }
        if (iVar7 == 0) {
          snprintf((char *)&DAT_0003ed8c,0x200,
                   "%s - pas_conf_deleteDefaultDataForResource(<%s>, <%s>) ... %s",
                   "pas_conf_configureForDefault",param4,pcVar8,"FAILED");
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_00022074;
          uVar5 = 2;
          goto LAB_00022c4c;
        }
        snprintf((char *)&DAT_0003ed8c,0x200,
                 "%s - pas_conf_deleteDefaultDataForResource(<%s>, <%s>) ... %s",
                 "pas_conf_configureForDefault",param4,pcVar8,"OK");
        if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) goto code_r0x0002238c;
      }
      sVar2 = strlen(param4);
      iVar6 = iVar6 + sVar2 + 1;
    } while (iVar6 < (int)param_1[0x39d]);
  }
  return local_8abc;
code_r0x0002238c:
  uVar5 = 6;
LAB_00022c4c:
  iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_40ac,uVar5);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_40ac,"CONF >> ");
    dlt_user_log_write_string(auStack_40ac,&DAT_0003ed8c);
    dlt_user_log_write_finish(auStack_40ac);
  }
LAB_0002205c:
  sVar2 = strlen(param4);
  iVar6 = iVar6 + sVar2 + 1;
  if (iVar7 == 0) {
LAB_00022074:
    return &DAT_ffec0001;
  }
  goto LAB_00022008;
}



//==== FUN_00022cc0 @ 00022cc0 size=11204

undefined1 * FUN_00022cc0(int *param_1)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  size_t sVar4;
  int iVar5;
  void *pvVar6;
  void *pvVar7;
  size_t sVar8;
  int iVar9;
  int *piVar10;
  uint uVar11;
  undefined4 uVar12;
  uint uVar13;
  int iVar14;
  char **ppcVar15;
  int iVar16;
  char *pcVar17;
  undefined1 *puVar18;
  int iVar19;
  int iVar20;
  char *pcVar21;
  undefined1 *puVar22;
  char *pcVar23;
  int iVar24;
  char *local_4a60;
  char *local_4a5c;
  undefined1 *local_4a58;
  char **local_4a54;
  int local_4a50;
  void *local_4a48;
  uint local_4a40;
  int *local_4a3c;
  int local_4a38;
  int local_4a1c;
  int local_4a18;
  size_t local_4a14;
  void *local_4a10;
  int local_4a0c;
  size_t local_4940;
  uint local_493c;
  int local_4938;
  char *pcStack_4844;
  char *local_4840 [518];
  size_t local_4028;
  void *local_4024;
  
  pcVar23 = (char *)((int)param_1 + 5);
  ppcVar15 = &pcStack_4844;
  local_4840[2] = "configurableDefaultData";
  local_4840[1] = "defaultData";
  local_4840[0] = "node";
  do {
    ppcVar15 = ppcVar15 + 1;
    snprintf((char *)&local_4028,0x100,"%s/%s",pcVar23,*ppcVar15);
    uVar2 = FUN_0001486c(&local_4028);
    if ((int)uVar2 < 0) goto LAB_00022dd4;
  } while (ppcVar15 != local_4840 + 2);
  iVar16 = 1;
  do {
    snprintf((char *)&local_4028,0x100,"%s/%s/%d",pcVar23,"user",iVar16);
    uVar2 = FUN_0001486c(&local_4028);
    if ((int)uVar2 < 0) break;
    iVar14 = 1;
    do {
      snprintf((char *)&local_4028,0x100,"%s/%s/%d/%s/%d",pcVar23,"user",iVar16,"seat",iVar14);
      uVar2 = FUN_0001486c(&local_4028);
      uVar11 = ~uVar2 >> 0x1f;
      if (iVar14 + 1 < 5) {
        uVar13 = uVar11;
      }
      else {
        uVar13 = 0;
      }
      iVar14 = iVar14 + 1;
    } while (uVar13 != 0);
    iVar16 = iVar16 + 1;
    if (4 < iVar16) {
      uVar11 = 0;
    }
  } while (uVar11 != 0);
LAB_00022dd4:
  puVar22 = (undefined1 *)(uVar2 & (int)uVar2 >> 0x1f);
  if (puVar22 != (undefined1 *)0x0) goto LAB_0002322c;
  if ((&DAT_000326d8)[*param_1 * 0xc] == '\x01') {
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - process obsolete resources ...",
             "pas_conf_configureDataForInstallFolder");
    if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
       (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
      dlt_user_log_write_string(&local_4028,"CONF >> ");
      dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_4028);
    }
    iVar16 = param_1[0x84];
    if (param_1[0x3a1] < 1) {
      local_4a54 = (char **)0x0;
    }
    else {
      iVar14 = 0;
      local_4a54 = (char **)0x0;
      do {
        pcVar17 = (char *)(param_1[0x3a2] + iVar14);
        iVar19 = persComRctRead(iVar16,pcVar17,&local_4940);
        if (iVar19 != 0xd4) {
LAB_0002413c:
          snprintf((char *)&DAT_0003ed8c,0x200,"%s - process obsolete resources ... %s",
                   "pas_conf_configureDataForInstallFolder","FAILED");
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_000241cc;
          puVar18 = &DAT_ffec0001;
          uVar12 = 2;
          goto LAB_00024180;
        }
        local_4a54 = (char **)((int)local_4a54 + 1);
        snprintf((char *)&DAT_0003ed8c,0x200,"%s - <<%s>> policy=%d type=%d",
                 "pas_conf_uninstallObsoleteResource",pcVar17,local_4940,local_4938);
        if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
           (iVar19 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar19)) {
          dlt_user_log_write_string(&local_4028,"CONF >> ");
          dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
          dlt_user_log_write_finish(&local_4028);
        }
        if (local_4938 == 0) {
          if (1 < local_493c) {
            snprintf((char *)&DAT_0003ed8c,0x200,"%s - not supported for <%s> storage=%d",
                     "pas_conf_uninstallObsoleteKey",pcVar17,local_493c);
joined_r0x0002492c:
            if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
               (iVar19 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar19)) {
              dlt_user_log_write_string(&local_4028,"CONF >> ");
              dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
              dlt_user_log_write_finish(&local_4028);
            }
            goto LAB_000244a4;
          }
          if ((char)param_1[0x109] == '\0') {
LAB_00024784:
            if ((char)param_1[0x14b] == '\0') {
LAB_0002480c:
              if (local_4940 == 0) {
                iVar19 = param_1[0xc6];
                pcVar21 = (char *)((int)param_1 + 0x215);
              }
              else {
                if (local_4940 != 1) goto LAB_0002430c;
                iVar19 = param_1[0x108];
                pcVar21 = (char *)((int)param_1 + 0x31d);
              }
              iVar19 = FUN_000217e0(pcVar17,iVar19);
              if (iVar19 == 0) {
                snprintf((char *)&DAT_0003ed8c,0x200,
                         "%s pas_conf_deleteNonDefaultDataForKeyTypeResource(<%s>, <%s>)...%s",
                         "pas_conf_uninstallObsoleteKey",pcVar17,pcVar21,"FAILED");
                if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_0002430c;
                uVar2 = 0;
              }
              else {
                snprintf((char *)&DAT_0003ed8c,0x200,
                         "%s pas_conf_deleteNonDefaultDataForKeyTypeResource(<%s>, <%s>)...%s",
                         "pas_conf_uninstallObsoleteKey",pcVar17,pcVar21,"OK");
                if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) goto LAB_000244a4;
                uVar2 = 1;
              }
              iVar19 = dlt_user_log_write_start(&DAT_00040260,&local_4028);
              if (0 < iVar19) {
                dlt_user_log_write_string(&local_4028,"CONF >> ");
                dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
                dlt_user_log_write_finish(&local_4028);
              }
              goto LAB_000248d4;
            }
            if (-1 < param_1[0x18c]) {
              uVar2 = persComDbDeleteKey(param_1[0x18c],pcVar17);
              snprintf((char *)&DAT_0003ed8c,0x200,"%s persComDbDeleteKey(<%s>, <%s>)returned <%d>",
                       "pas_conf_uninstallObsoleteKey",(char *)((int)param_1 + 0x52d),pcVar17,uVar2)
              ;
              if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                 (iVar19 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar19)) {
                dlt_user_log_write_string(&local_4028,"CONF >> ");
                dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
                dlt_user_log_write_finish(&local_4028);
              }
              uVar11 = uVar2 >> 0x1f;
              if (uVar2 == 0xffebfffd) {
                uVar11 = 0;
              }
              if (uVar11 == 0) goto LAB_0002480c;
            }
          }
          else if (-1 < param_1[0x14a]) {
            uVar2 = persComDbDeleteKey(param_1[0x14a],pcVar17);
            snprintf((char *)&DAT_0003ed8c,0x200,"%s persComDbDeleteKey(<%s>, <%s>)returned <%d>",
                     "pas_conf_uninstallObsoleteKey",(char *)((int)param_1 + 0x425),pcVar17,uVar2);
            if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
               (iVar19 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar19)) {
              dlt_user_log_write_string(&local_4028,"CONF >> ");
              dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
              dlt_user_log_write_finish(&local_4028);
            }
            uVar11 = uVar2 >> 0x1f;
            if (uVar2 == 0xffebfffd) {
              uVar11 = 0;
            }
            if (uVar11 == 0) goto LAB_00024784;
          }
LAB_0002430c:
          snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_uninstallObsoleteResource(%s)...%s",
                   "pas_conf_uninstallObsoleteDataForInstallFolder",pcVar17,"FAILED");
          if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
            bVar1 = false;
            uVar12 = 2;
LAB_00024350:
            iVar19 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
            if (0 < iVar19) {
              dlt_user_log_write_string(&local_4028,"CONF >> ");
              dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
              dlt_user_log_write_finish(&local_4028);
            }
            sVar4 = strlen(pcVar17);
            if (bVar1) goto LAB_000243a8;
          }
          goto LAB_0002413c;
        }
        if (local_4938 != 1) {
          snprintf((char *)&DAT_0003ed8c,0x200,"%s - unknown type = %d",
                   "pas_conf_uninstallObsoleteResource",local_4938);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar19 = dlt_user_log_write_start(&DAT_00040260,&local_4028,2), 0 < iVar19)) {
            dlt_user_log_write_string(&local_4028,"CONF >> ");
            dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
            dlt_user_log_write_finish(&local_4028);
          }
          goto LAB_0002430c;
        }
        if (1 < local_493c) {
          snprintf((char *)&DAT_0003ed8c,0x200,"%s - not supported for <%s> storage=%d",
                   "pas_conf_uninstallObsoleteFile",pcVar17,local_493c);
          goto joined_r0x0002492c;
        }
        sVar4 = FUN_00015ef8(pcVar23,2);
        snprintf((char *)&DAT_0003ed8c,0x200,"%s: persadmin_list_folder_get_size(%s) returned <%d>",
                 "pas_conf_uninstallObsoleteFile",pcVar23,sVar4);
        if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
           (iVar19 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar19)) {
          dlt_user_log_write_string(&local_4028,"CONF >> ");
          dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
          dlt_user_log_write_finish(&local_4028);
        }
        if ((int)sVar4 < 1) goto LAB_000244a4;
        pvVar6 = malloc(sVar4);
        pvVar7 = malloc(sVar4);
        if ((pvVar7 == (void *)0x0 || pvVar6 == (void *)0x0) ||
           (sVar8 = FUN_00016100(pcVar23,pvVar6,sVar4,2,1), sVar4 != sVar8)) {
          if (pvVar6 != (void *)0x0) {
            uVar2 = 0;
            goto LAB_00024af4;
          }
          uVar2 = 0;
        }
        else {
          local_4a14 = sVar4;
          local_4a10 = pvVar6;
          iVar19 = FUN_000212f4(pcVar17,0,0,&local_4a14,pvVar7);
          if (iVar19 < 1) {
            uVar2 = (uint)(iVar19 == 0);
          }
          else {
            local_4a50 = 0;
            do {
              pcVar21 = (char *)((int)pvVar7 + local_4a50);
              snprintf((char *)&DAT_0003ed8c,0x200,"%s: resID=<%s> filename=<%s>",
                       "pas_conf_uninstallObsoleteFile",pcVar17,pcVar21);
              if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                 (iVar20 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar20)) {
                dlt_user_log_write_string(&local_4028,"CONF >> ");
                dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
                dlt_user_log_write_finish(&local_4028);
              }
              snprintf((char *)local_4840,0x100,"%s/%s",pcVar23,pcVar21);
              uVar11 = FUN_00014e9c(local_4840);
              uVar2 = -((int)~uVar11 >> 0x1f);
              snprintf((char *)&DAT_0003ed8c,0x200,"%s persadmin_delete_file(<%s>) returned <%d>",
                       "pas_conf_uninstallObsoleteFile",(char *)local_4840,uVar11);
              if (DAT_00040268 != (char *)0x0) {
                if (uVar2 == 0) {
                  if ('\x01' < *DAT_00040268) {
                    uVar12 = 2;
                    goto LAB_00025580;
                  }
                }
                else if ('\x05' < *DAT_00040268) {
                  uVar12 = 6;
LAB_00025580:
                  iVar20 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
                  if (0 < iVar20) {
                    dlt_user_log_write_string(&local_4028,"CONF >> ");
                    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
                    dlt_user_log_write_finish(&local_4028);
                  }
                }
              }
              sVar4 = strlen(pcVar21);
              local_4a50 = local_4a50 + sVar4 + 1;
              uVar11 = uVar2;
              if (iVar19 <= local_4a50) {
                uVar11 = 0;
              }
            } while (uVar11 != 0);
          }
LAB_00024af4:
          free(pvVar6);
        }
        if (pvVar7 != (void *)0x0) {
          free(pvVar7);
        }
LAB_000248d4:
        if (uVar2 == 0) goto LAB_0002430c;
LAB_000244a4:
        snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_uninstallObsoleteResource(%s)...%s",
                 "pas_conf_uninstallObsoleteDataForInstallFolder",pcVar17,"OK");
        if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
          bVar1 = true;
          uVar12 = 6;
          goto LAB_00024350;
        }
        sVar4 = strlen(pcVar17);
LAB_000243a8:
        iVar14 = iVar14 + sVar4 + 1;
      } while (iVar14 < param_1[0x3a1]);
    }
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - Un-installed <%d> obsolete resources",
             "pas_conf_configureDataForInstallFolder",(int)local_4a54);
    if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
       (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
      dlt_user_log_write_string(&local_4028,"CONF >> ");
      dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_4028);
    }
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - process obsolete resources ... %s",
             "pas_conf_configureDataForInstallFolder","OK");
    if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) goto LAB_00022e10;
    puVar18 = (undefined1 *)0x0;
    uVar12 = 6;
LAB_00024180:
    iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
    if (0 < iVar16) {
      dlt_user_log_write_string(&local_4028,"CONF >> ");
      dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_4028);
    }
    if (puVar18 == (undefined1 *)0x0) goto LAB_00022e10;
LAB_00023228:
    puVar22 = puVar18;
    goto LAB_0002322c;
  }
LAB_00022e10:
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - process policy changes...",
           "pas_conf_configureDataForInstallFolder");
  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
  iVar16 = param_1[0x84];
  iVar14 = param_1[0xc6];
  local_4a5c = "wt -> wc";
  iVar24 = param_1[0x108];
  iVar19 = param_1[0x294];
  local_4a50 = 0;
  local_4a60 = "wc -> wt";
  for (iVar20 = 0; iVar20 < param_1[0x39d]; iVar20 = iVar20 + sVar4 + 1) {
    while( true ) {
      pcVar17 = (char *)(param_1[0x39e] + iVar20);
      iVar3 = FUN_00010170(iVar19,pcVar17,&local_4a14);
      if ((((((-1 < iVar3) && (iVar3 = persComRctRead(iVar16,pcVar17,&local_4940), -1 < iVar3)) &&
            (local_4a0c == 0)) && ((local_4938 == 0 && (local_4a10 < (void *)0x2)))) &&
          (local_493c < 2)) && (local_4940 != local_4a14)) break;
      sVar4 = strlen(pcVar17);
      iVar20 = iVar20 + sVar4 + 1;
      if (param_1[0x39d] <= iVar20) goto LAB_00022f14;
    }
    pcVar21 = local_4a60;
    if (local_4a14 == 0) {
      pcVar21 = local_4a5c;
    }
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - change policy (%s) for <%s>",
             "pas_conf_processPolicyChangesForInstallFolder",pcVar21,pcVar17);
    if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
       (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar3)) {
      dlt_user_log_write_string(&local_4028,"CONF >> ");
      dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_4028);
    }
    if (local_4a14 != 0) {
      if (local_4a14 == 1) {
        local_4a38 = iVar14;
        local_4a1c = iVar24;
        goto LAB_00024b7c;
      }
LAB_000230ec:
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_processPolicyChangesForKey(%s)...%s",
               "pas_conf_processPolicyChangesForInstallFolder",pcVar17,"FAILED");
      if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
        uVar12 = 2;
        bVar1 = false;
LAB_00023140:
        iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
        if (0 < iVar3) {
          dlt_user_log_write_string(&local_4028,"CONF >> ");
          dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
          dlt_user_log_write_finish(&local_4028);
        }
        sVar4 = strlen(pcVar17);
        if (bVar1) goto LAB_000250c4;
      }
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - process policy changes ...  %s",
               "pas_conf_configureDataForInstallFolder","FAILED");
      if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_000241cc;
      puVar18 = &DAT_ffec0001;
      uVar12 = 2;
      goto LAB_000231e0;
    }
    local_4a38 = iVar24;
    local_4a1c = iVar14;
LAB_00024b7c:
    sVar4 = persComDbGetSizeKeysList(local_4a38);
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - persComDbGetSizeKeysList() returned <%d>",
             "pas_conf_processPolicyChangesForKey",sVar4);
    if (DAT_00040268 == (char *)0x0) {
LAB_00024c10:
      if (0 < (int)sVar4) goto LAB_00024c1c;
LAB_00024cd4:
      local_4a40 = 1 - sVar4;
      if (1 < sVar4) {
        local_4a40 = 0;
      }
    }
    else {
      if ((int)sVar4 < 1) {
        if ('\x01' < *DAT_00040268) {
          uVar12 = 2;
          goto LAB_00024bd0;
        }
        goto LAB_00024cd4;
      }
      if ('\x05' < *DAT_00040268) {
        uVar12 = 6;
LAB_00024bd0:
        iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
        if (0 < iVar3) {
          dlt_user_log_write_string(&local_4028,"CONF >> ");
          dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
          dlt_user_log_write_finish(&local_4028);
        }
        goto LAB_00024c10;
      }
LAB_00024c1c:
      pvVar6 = malloc(sVar4);
      if (pvVar6 == (void *)0x0) goto LAB_000230ec;
      sVar8 = persComDbGetKeysList(local_4a38,pvVar6,sVar4);
      if (sVar4 == sVar8) {
        local_4a48 = malloc(sVar8);
        if (local_4a48 == (void *)0x0) {
          local_4a40 = 0;
        }
        else {
          local_4028 = sVar4;
          local_4024 = pvVar6;
          uVar2 = FUN_000212f4(pcVar17,0,1,&local_4028,local_4a48);
          local_4a40 = ~uVar2 >> 0x1f;
          if (0 < (int)uVar2) {
            if (local_4a14 == 1) {
              local_4a3c = param_1 + 0x85;
              piVar10 = param_1 + 199;
            }
            else {
              local_4a3c = param_1 + 199;
              piVar10 = param_1 + 0x85;
            }
            iVar3 = 0;
            do {
              pcVar21 = (char *)((int)local_4a48 + iVar3);
              iVar5 = persComDbReadKey(local_4a38,pcVar21,&local_4028,0x4000);
              if (-1 < iVar5) {
                iVar9 = persComDbWriteKey(local_4a1c,pcVar21,&local_4028,iVar5);
                if (iVar9 < 0) {
                  snprintf((char *)&DAT_0003ed8c,0x200,"%s persComDbWriteKey(<%s>, <%s>, %d) failed"
                           ,"pas_conf_processPolicyChangesForKey",(char *)((int)piVar10 + 1),pcVar21
                           ,iVar5);
                  if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
                    iVar3 = dlt_user_log_write_start(&DAT_00040260,local_4840,2);
joined_r0x000253a8:
                    if (0 < iVar3) {
                      local_4a54 = local_4840;
                      dlt_user_log_write_string(local_4a54,"CONF >> ");
                      dlt_user_log_write_string(local_4a54,&DAT_0003ed8c);
                      dlt_user_log_write_finish(local_4a54);
                    }
                  }
                }
                else {
                  snprintf((char *)&DAT_0003ed8c,0x200,"%s persComDbWriteKey(<%s>, <%s>, %d) done",
                           "pas_conf_processPolicyChangesForKey",(char *)((int)piVar10 + 1),pcVar21,
                           iVar5);
                  if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
                    iVar5 = dlt_user_log_write_start(&DAT_00040260,local_4840,6);
                    if (0 < iVar5) {
                      dlt_user_log_write_string(local_4840,"CONF >> ");
                      dlt_user_log_write_string(local_4840,&DAT_0003ed8c);
                      dlt_user_log_write_finish(local_4840);
                    }
                  }
                  iVar5 = persComDbDeleteKey(local_4a38,pcVar21);
                  if (-1 < iVar5) {
                    snprintf((char *)&DAT_0003ed8c,0x200,"%s persComDbDeleteKey(<%s>, <%s>) done",
                             "pas_conf_processPolicyChangesForKey",(char *)((int)local_4a3c + 1),
                             pcVar21);
                    if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
                      iVar5 = dlt_user_log_write_start(&DAT_00040260,local_4840,6);
                      if (0 < iVar5) {
                        dlt_user_log_write_string(local_4840,"CONF >> ");
                        dlt_user_log_write_string(local_4840,&DAT_0003ed8c);
                        dlt_user_log_write_finish(local_4840);
                      }
                    }
                    goto LAB_0002521c;
                  }
                  snprintf((char *)&DAT_0003ed8c,0x200,"%s persComDbDeleteKey(<%s>, <%s>) failed",
                           "pas_conf_processPolicyChangesForKey",(char *)((int)local_4a3c + 1),
                           pcVar21);
                  if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
                    iVar3 = dlt_user_log_write_start(&DAT_00040260,local_4840,2);
                    goto joined_r0x000253a8;
                  }
                }
                local_4a40 = 0;
                break;
              }
LAB_0002521c:
              sVar4 = strlen(pcVar21);
              iVar3 = iVar3 + sVar4 + 1;
              if (iVar3 < (int)uVar2) {
                uVar11 = local_4a40;
              }
              else {
                uVar11 = 0;
              }
            } while (uVar11 != 0);
          }
        }
      }
      else {
        local_4a40 = 0;
        local_4a48 = (void *)0x0;
      }
      free(pvVar6);
      if (local_4a48 != (void *)0x0) {
        free(local_4a48);
      }
    }
    if (local_4a40 == 0) goto LAB_000230ec;
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_processPolicyChangesForKey(%s)...%s",
             "pas_conf_processPolicyChangesForInstallFolder",pcVar17,"OK");
    if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
      uVar12 = 6;
      bVar1 = true;
      goto LAB_00023140;
    }
    sVar4 = strlen(pcVar17);
LAB_000250c4:
    local_4a50 = local_4a50 + 1;
  }
LAB_00022f14:
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - Changed policy for <%d> resources",
           "pas_conf_configureDataForInstallFolder",local_4a50);
  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - process policy changes ...  %s",
           "pas_conf_configureDataForInstallFolder","OK");
  if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
    puVar18 = (undefined1 *)0x0;
    uVar12 = 6;
LAB_000231e0:
    iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
    if (0 < iVar16) {
      dlt_user_log_write_string(&local_4028,"CONF >> ");
      dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_4028);
    }
    if (puVar18 != (undefined1 *)0x0) goto LAB_00023228;
  }
  if ((&DAT_000326d9)[*param_1 * 0xc] == '\0') goto LAB_0002322c;
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - start configuration of factory default data...",
           "pas_conf_configureDataForInstallFolder");
  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
  puVar22 = (undefined1 *)FUN_00021fa4(param_1,1);
  if (-1 < (int)puVar22) {
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_configureForDefault(factory) returned %d",
             "pas_conf_configureDataForInstallFolder",(int)puVar22);
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,4), 0 < iVar16)) {
      dlt_user_log_write_string(&local_4028,"CONF >> ");
      dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_4028);
    }
    goto LAB_00023270;
  }
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_configureForDefault(factory) FAILED",
           "pas_conf_configureDataForInstallFolder");
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,2), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
LAB_0002328c:
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - skip configuration of configurable default data...",
           "pas_conf_configureDataForInstallFolder");
  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
  if (puVar22 == (undefined1 *)0x0) {
LAB_000232d0:
    if ((&DAT_000326db)[*param_1 * 0xc] != '\0') {
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - start configuration of normal data...",
               "pas_conf_configureDataForInstallFolder");
      if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
         (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
        dlt_user_log_write_string(&local_4028,"CONF >> ");
        dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
        dlt_user_log_write_finish(&local_4028);
      }
      iVar20 = param_1[0xc6];
      iVar16 = param_1[0x108];
      iVar19 = param_1[0x294];
      iVar14 = param_1[0x39c];
      iVar24 = 0;
      local_4a5c = (char *)0x0;
LAB_000238a8:
      do {
        if (param_1[0x39d] <= iVar24) goto LAB_00024030;
        pcVar17 = (char *)(param_1[0x39e] + iVar24);
        local_4a18 = 1;
        iVar3 = FUN_00021e20(pcVar17,*param_1,iVar14,&local_4a18);
        if (iVar3 == 0) {
          snprintf((char *)&DAT_0003ed8c,0x200,
                   "%s - pas_conf_getConfigurationNeededForResource(%s) FAILED. Skip configuration..."
                   ,"pas_conf_configureForNonDefault",pcVar17);
          if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
             (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar3)) {
            dlt_user_log_write_string(&local_4028,"CONF >> ");
            dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
            dlt_user_log_write_finish(&local_4028);
          }
        }
        else if (local_4a18 != 1) {
          if (local_4a18 == 0) {
            snprintf((char *)&DAT_0003ed8c,0x200,
                     "%s - update of non-default data for <%s> not (yet) supported",
                     "pas_conf_configureForNonDefault",pcVar17);
            if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
               (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar3)) {
              dlt_user_log_write_string(&local_4028,"CONF >> ");
              dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
              dlt_user_log_write_finish(&local_4028);
            }
            if (local_4a18 != 2) goto LAB_00023898;
          }
          else if (local_4a18 != 2) goto LAB_00023898;
          iVar3 = local_4a18;
          iVar5 = FUN_00010170(iVar19,pcVar17,&local_4940);
          if (iVar5 < 0) {
            snprintf((char *)&DAT_0003ed8c,0x200,"%s - persAdmCfgRctRead(%s) failed err=%d",
                     "pas_conf_deleteNonDefaultDataForResource",pcVar17,iVar5);
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_4028,iVar3), 0 < iVar3)) {
              dlt_user_log_write_string(&local_4028,"CONF >> ");
              dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
              dlt_user_log_write_finish(&local_4028);
            }
LAB_000245d4:
            snprintf((char *)&DAT_0003ed8c,0x200,
                     "%s - pas_conf_deleteNonDefaultDataForResource(<%s>) ... %s",
                     "pas_conf_configureForNonDefault",pcVar17,"FAILED");
            if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
              bVar1 = false;
              uVar12 = 2;
              goto LAB_0002461c;
            }
LAB_00024678:
            snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_configureForNonDefault FAILED",
                     "pas_conf_configureDataForInstallFolder");
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,2), 0 < iVar16)) {
              dlt_user_log_write_string(&local_4028,"CONF >> ");
              dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
              dlt_user_log_write_finish(&local_4028);
            }
            puVar22 = &DAT_ffec0001;
            goto LAB_0002334c;
          }
          if (local_493c < 2) {
            if (local_4938 == 0) {
              iVar3 = iVar16;
              if (local_4940 == 0) {
                iVar3 = iVar20;
              }
              uVar2 = FUN_000217e0(pcVar17,iVar3);
              if (local_493c < 2) goto LAB_000245c4;
            }
            else {
              uVar2 = 1;
LAB_000245c4:
              if (local_4938 == 1) {
                sVar4 = FUN_00015ef8(pcVar23,2);
                snprintf((char *)&DAT_0003ed8c,0x200,
                         "%s: persadmin_list_folder_get_size(%s) returned <%d>",
                         "pas_conf_deleteNonDefaultDataForFileTypeResource",pcVar23,sVar4);
                if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                   (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar3)) {
                  dlt_user_log_write_string(&local_4028,"CONF >> ");
                  dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
                  dlt_user_log_write_finish(&local_4028);
                }
                if ((int)sVar4 < 1) goto LAB_000239cc;
                pvVar6 = malloc(sVar4);
                pvVar7 = malloc(sVar4);
                if ((pvVar7 == (void *)0x0 || pvVar6 == (void *)0x0) ||
                   (sVar8 = FUN_00016100(pcVar23,pvVar6,sVar4,2,1), sVar4 != sVar8)) {
                  if (pvVar6 != (void *)0x0) {
                    uVar2 = 0;
                    goto LAB_00024d9c;
                  }
                  uVar2 = 0;
                }
                else {
                  local_4a14 = sVar4;
                  local_4a10 = pvVar6;
                  iVar3 = FUN_000212f4(pcVar17,1,0,&local_4a14,pvVar7);
                  if (iVar3 < 1) {
                    uVar2 = (uint)(iVar3 == 0);
                  }
                  else {
                    iVar5 = 0;
                    do {
                      pcVar21 = (char *)((int)pvVar7 + iVar5);
                      snprintf((char *)&DAT_0003ed8c,0x200,"%s: resID=<%s> filename=<%s>",
                               "pas_conf_deleteNonDefaultDataForFileTypeResource",pcVar17,pcVar21);
                      if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                         (iVar9 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar9))
                      {
                        dlt_user_log_write_string(&local_4028,"CONF >> ");
                        dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
                        dlt_user_log_write_finish(&local_4028);
                      }
                      snprintf((char *)local_4840,0x100,"%s/%s",pcVar23,pcVar21);
                      uVar2 = FUN_00014e9c(local_4840);
                      snprintf((char *)&DAT_0003ed8c,0x200,
                               "%s persadmin_delete_file(<%s>) returned <%d>",
                               "pas_conf_deleteNonDefaultDataForFileTypeResource",(char *)local_4840
                               ,uVar2);
                      uVar2 = -((int)~uVar2 >> 0x1f);
                      if (DAT_00040268 != (char *)0x0) {
                        if (uVar2 == 0) {
                          if ('\x01' < *DAT_00040268) {
                            uVar12 = 2;
                            goto LAB_00024eb0;
                          }
                        }
                        else if ('\x05' < *DAT_00040268) {
                          uVar12 = 6;
LAB_00024eb0:
                          iVar9 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
                          if (0 < iVar9) {
                            dlt_user_log_write_string(&local_4028,"CONF >> ");
                            dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
                            dlt_user_log_write_finish(&local_4028);
                          }
                        }
                      }
                      sVar4 = strlen(pcVar21);
                      iVar5 = iVar5 + sVar4 + 1;
                      uVar11 = uVar2;
                      if (iVar3 <= iVar5) {
                        uVar11 = 0;
                      }
                    } while (uVar11 != 0);
                  }
LAB_00024d9c:
                  free(pvVar6);
                }
                if (pvVar7 != (void *)0x0) {
                  free(pvVar7);
                }
              }
            }
            if (uVar2 == 0) goto LAB_000245d4;
          }
LAB_000239cc:
          snprintf((char *)&DAT_0003ed8c,0x200,
                   "%s - pas_conf_deleteNonDefaultDataForResource(<%s>) ... %s",
                   "pas_conf_configureForNonDefault",pcVar17,"OK");
          local_4a5c = (char *)((int)local_4a5c + 1);
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) {
            sVar4 = strlen(pcVar17);
          }
          else {
            bVar1 = true;
            uVar12 = 6;
LAB_0002461c:
            iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
            if (0 < iVar3) {
              dlt_user_log_write_string(&local_4028,"CONF >> ");
              dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
              dlt_user_log_write_finish(&local_4028);
            }
            sVar4 = strlen(pcVar17);
            if (!bVar1) goto LAB_00024678;
          }
          iVar24 = iVar24 + sVar4 + 1;
          goto LAB_000238a8;
        }
LAB_00023898:
        sVar4 = strlen(pcVar17);
        iVar24 = iVar24 + sVar4 + 1;
      } while( true );
    }
    puVar22 = (undefined1 *)0x0;
  }
LAB_000232ec:
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - skip configuration of normal data...",
           "pas_conf_configureDataForInstallFolder");
  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
  if (puVar22 == (undefined1 *)0x0) {
LAB_00023330:
    if ((&DAT_000326dc)[*param_1 * 0xc] != '\0') {
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - start configuration of uncontrolled data...",
               "pas_conf_configureDataForInstallFolder");
      if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
         (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
        dlt_user_log_write_string(&local_4028,"CONF >> ");
        dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
        dlt_user_log_write_finish(&local_4028);
      }
      snprintf((char *)&local_4940,0x100,"%s/%s",(char *)((int)param_1 + 0x73d),"uncontrolledData");
      snprintf((char *)local_4840,0x100,"%s/%s",pcVar23,"uncontrolledData");
      iVar16 = FUN_000144bc(&local_4940,1);
      if (iVar16 < 0) {
        DAT_0003ed8c._0_1_ = 'n';
        DAT_0003ed8c._1_1_ = 'o';
        DAT_0003ed8c._2_1_ = ' ';
        DAT_0003ed8c._3_1_ = 'u';
        DAT_0003ed90._0_1_ = 'n';
        DAT_0003ed90._1_1_ = 'c';
        DAT_0003ed90._2_1_ = 'o';
        DAT_0003ed90._3_1_ = 'n';
        DAT_0003ed94._0_1_ = 't';
        DAT_0003ed94._1_1_ = 'r';
        DAT_0003ed94._2_1_ = 'o';
        DAT_0003ed94._3_1_ = 'l';
        DAT_0003ed98._0_1_ = 'l';
        DAT_0003ed98._1_1_ = 'e';
        DAT_0003ed98._2_1_ = 'd';
        DAT_0003ed98._3_1_ = ' ';
        DAT_0003ed9c._0_1_ = 'd';
        DAT_0003ed9c._1_1_ = 'a';
        DAT_0003ed9c._2_1_ = 't';
        DAT_0003ed9c._3_1_ = 'a';
        DAT_0003eda0._0_1_ = ' ';
        DAT_0003eda0._1_1_ = 't';
        DAT_0003eda0._2_1_ = 'o';
        DAT_0003eda0._3_1_ = ' ';
        DAT_0003eda4._0_1_ = 'b';
        DAT_0003eda4._1_1_ = 'e';
        DAT_0003eda4._2_1_ = ' ';
        DAT_0003eda4._3_1_ = 'i';
        DAT_0003eda8._0_1_ = 'n';
        DAT_0003eda8._1_1_ = 's';
        DAT_0003eda8._2_1_ = 't';
        DAT_0003eda8._3_1_ = 'a';
        DAT_0003edac._0_1_ = 'l';
        DAT_0003edac._1_1_ = 'l';
        DAT_0003edac._2_1_ = 'e';
        DAT_0003edac._3_1_ = 'd';
        DAT_0003edb0 = 0;
        if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
           (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
          dlt_user_log_write_string(&local_4028,"CONF >> ");
          dlt_user_log_write_string(&local_4028,"pas_conf_configureForUncontrolled");
          dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
          dlt_user_log_write_finish(&local_4028);
        }
        puVar22 = (undefined1 *)0x0;
      }
      else {
        puVar18 = (undefined1 *)FUN_00015c34(&local_4940,local_4840,0,1);
        if ((int)puVar18 < 0) {
          snprintf((char *)&DAT_0003ed8c,0x200,"persadmin_copy_folder(<%s>, <%s>) returned<%d>",
                   (char *)&local_4940,(char *)local_4840,(int)puVar18);
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_00025760;
          puVar22 = (undefined1 *)0x0;
          uVar12 = 2;
          bVar1 = false;
        }
        else {
          puVar22 = (undefined1 *)(uint)(0 < (int)puVar18);
          snprintf((char *)&DAT_0003ed8c,0x200,"persadmin_copy_folder(<%s>, <%s>) returned<%d>",
                   (char *)&local_4940,(char *)local_4840,(int)puVar18);
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) goto LAB_00023d50;
          bVar1 = true;
          uVar12 = 6;
        }
        iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
        if (0 < iVar16) {
          dlt_user_log_write_string(&local_4028,"CONF >> ");
          dlt_user_log_write_string(&local_4028,"pas_conf_configureForUncontrolled");
          dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
          dlt_user_log_write_finish(&local_4028);
        }
        if (!bVar1) {
          if ((int)puVar18 < 0) {
LAB_00025760:
            snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_configureForUncontrolled FAILED",
                     "pas_conf_configureDataForInstallFolder");
            if (DAT_00040268 == (char *)0x0) {
              return puVar18;
            }
            if (*DAT_00040268 < '\x02') {
              return puVar18;
            }
            iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,2);
            if (iVar16 < 1) {
              return puVar18;
            }
            dlt_user_log_write_string(&local_4028,"CONF >> ");
            dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
            dlt_user_log_write_finish(&local_4028);
            return puVar18;
          }
          puVar22 = puVar18;
        }
      }
LAB_00023d50:
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_configureForUncontrolled returned %d",
               "pas_conf_configureDataForInstallFolder",(int)puVar22);
      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
         (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,4), 0 < iVar16)) {
        dlt_user_log_write_string(&local_4028,"CONF >> ");
        dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
        dlt_user_log_write_finish(&local_4028);
      }
      goto LAB_000233a0;
    }
    puVar22 = (undefined1 *)0x0;
  }
LAB_0002334c:
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - skip configuration of uncontrolled data...",
           "pas_conf_configureDataForInstallFolder");
  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
  if (puVar22 != (undefined1 *)0x0) {
    DAT_0003edac._0_1_ = (char)DAT_0003edac;
    DAT_0003edac._1_1_ = SUB41(DAT_0003edac,1);
    DAT_0003edac._2_1_ = SUB41(DAT_0003edac,2);
    DAT_0003edac._3_1_ = SUB41(DAT_0003edac,3);
    DAT_0003eda8._0_1_ = (char)DAT_0003eda8;
    DAT_0003eda8._1_1_ = SUB41(DAT_0003eda8,1);
    DAT_0003eda8._2_1_ = SUB41(DAT_0003eda8,2);
    DAT_0003eda8._3_1_ = SUB41(DAT_0003eda8,3);
    DAT_0003eda4._0_1_ = (char)DAT_0003eda4;
    DAT_0003eda4._1_1_ = SUB41(DAT_0003eda4,1);
    DAT_0003eda4._2_1_ = SUB41(DAT_0003eda4,2);
    DAT_0003eda4._3_1_ = SUB41(DAT_0003eda4,3);
    DAT_0003eda0._0_1_ = (char)DAT_0003eda0;
    DAT_0003eda0._1_1_ = SUB41(DAT_0003eda0,1);
    DAT_0003eda0._2_1_ = SUB41(DAT_0003eda0,2);
    DAT_0003eda0._3_1_ = SUB41(DAT_0003eda0,3);
    DAT_0003ed9c._0_1_ = (char)DAT_0003ed9c;
    DAT_0003ed9c._1_1_ = SUB41(DAT_0003ed9c,1);
    DAT_0003ed9c._2_1_ = SUB41(DAT_0003ed9c,2);
    DAT_0003ed9c._3_1_ = SUB41(DAT_0003ed9c,3);
    DAT_0003ed98._0_1_ = (char)DAT_0003ed98;
    DAT_0003ed98._1_1_ = SUB41(DAT_0003ed98,1);
    DAT_0003ed98._2_1_ = SUB41(DAT_0003ed98,2);
    DAT_0003ed98._3_1_ = SUB41(DAT_0003ed98,3);
    DAT_0003ed94._0_1_ = (char)DAT_0003ed94;
    DAT_0003ed94._1_1_ = SUB41(DAT_0003ed94,1);
    DAT_0003ed94._2_1_ = SUB41(DAT_0003ed94,2);
    DAT_0003ed94._3_1_ = SUB41(DAT_0003ed94,3);
    DAT_0003ed90._0_1_ = (char)DAT_0003ed90;
    DAT_0003ed90._1_1_ = SUB41(DAT_0003ed90,1);
    DAT_0003ed90._2_1_ = SUB41(DAT_0003ed90,2);
    DAT_0003ed90._3_1_ = SUB41(DAT_0003ed90,3);
    DAT_0003ed8c._0_1_ = (char)DAT_0003ed8c;
    DAT_0003ed8c._1_1_ = SUB41(DAT_0003ed8c,1);
    DAT_0003ed8c._2_1_ = SUB41(DAT_0003ed8c,2);
    DAT_0003ed8c._3_1_ = SUB41(DAT_0003ed8c,3);
    return puVar22;
  }
LAB_000233a0:
  iVar16 = param_1[0x84];
  iVar14 = param_1[0x294];
  local_4a58 = (undefined1 *)0x0;
  if ((&DAT_000326d8)[*param_1 * 0xc] == '\x01') {
    iVar19 = 0;
LAB_00023f00:
    do {
      if (param_1[0x3a1] <= iVar19) goto LAB_000233cc;
      pcVar23 = (char *)(param_1[0x3a2] + iVar19);
      iVar20 = persComRctDelete(iVar16,pcVar23);
      if (iVar20 < 0) {
        snprintf((char *)&DAT_0003ed8c,0x200,"%s persComRctDelete(%s) %s",
                 "pas_conf_updateRctForInstallFolder",pcVar23,"FAILED");
        if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) break;
        bVar1 = false;
        uVar12 = 2;
      }
      else {
        local_4a58 = local_4a58 + 1;
        snprintf((char *)&DAT_0003ed8c,0x200,"%s persComRctDelete(%s) %s",
                 "pas_conf_updateRctForInstallFolder",pcVar23,"OK");
        if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) {
          sVar4 = strlen(pcVar23);
          iVar19 = iVar19 + sVar4 + 1;
          goto LAB_00023f00;
        }
        bVar1 = true;
        uVar12 = 6;
      }
      iVar20 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
      if (0 < iVar20) {
        dlt_user_log_write_string(&local_4028,"CONF >> ");
        dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
        dlt_user_log_write_finish(&local_4028);
      }
      sVar4 = strlen(pcVar23);
      iVar19 = iVar19 + sVar4 + 1;
    } while (bVar1);
LAB_00023444:
    local_4a58 = &DAT_ffec0001;
    puVar18 = &DAT_ffec0001;
    puVar22 = (undefined1 *)0x0;
LAB_00023454:
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_updateRctForInstallFolder returned <%d>",
             "pas_conf_configureDataForInstallFolder",(int)local_4a58);
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,4), 0 < iVar16)) {
      dlt_user_log_write_string(&local_4028,"CONF >> ");
      dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_4028);
    }
    if (puVar18 != (undefined1 *)0x0) {
      puVar22 = puVar18;
    }
    return puVar22;
  }
LAB_000233cc:
  memset(&local_4940,0,0xd4);
  iVar19 = 0;
  local_4940 = 2;
  memset(local_4840,0,0xd4);
  local_4840[0] = (char *)0x2;
LAB_00023414:
  if (iVar19 < param_1[0x39d]) {
    do {
      pcVar23 = (char *)(param_1[0x39e] + iVar19);
      iVar20 = FUN_00010170(iVar14,pcVar23,local_4840);
      if (iVar20 < 0) goto LAB_00023444;
      uVar11 = persComRctRead(iVar16,pcVar23,&local_4940);
      uVar2 = uVar11 >> 0x1f;
      if (uVar11 == 0xffebfffd) {
        uVar2 = 0;
      }
      uVar2 = uVar2 ^ 1;
      iVar20 = memcmp(local_4840,&local_4940,0xd4);
      if ((iVar20 != 0) || (uVar11 == 0xffebfffd)) {
        if (uVar2 == 0) goto LAB_00023444;
        iVar20 = persComRctWrite(iVar16,pcVar23,local_4840);
        if (iVar20 < 0) {
          snprintf((char *)&DAT_0003ed8c,0x200,"%s update of RCT for <%s> %s",
                   "pas_conf_updateRctForInstallFolder",pcVar23,"FAILED");
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_00023444;
          uVar2 = 0;
          uVar12 = 2;
        }
        else {
          snprintf((char *)&DAT_0003ed8c,0x200,"%s update of RCT for <%s> %s",
                   "pas_conf_updateRctForInstallFolder",pcVar23,"OK");
          local_4a58 = local_4a58 + 1;
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) goto LAB_00024440;
          uVar2 = 1;
          uVar12 = 6;
        }
        iVar20 = dlt_user_log_write_start(&DAT_00040260,&local_4028,uVar12);
        if (0 < iVar20) {
          dlt_user_log_write_string(&local_4028,"CONF >> ");
          dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
          dlt_user_log_write_finish(&local_4028);
        }
      }
      sVar4 = strlen(pcVar23);
      iVar19 = iVar19 + sVar4 + 1;
      if (uVar2 == 0) goto LAB_00023444;
      if (param_1[0x39d] <= iVar19) break;
    } while( true );
  }
  puVar18 = (undefined1 *)0x0;
  puVar22 = local_4a58;
  goto LAB_00023454;
LAB_000241cc:
  puVar22 = &DAT_ffec0001;
LAB_0002322c:
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - skip configuration of factory default data...",
           "pas_conf_configureDataForInstallFolder");
  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
  if (puVar22 != (undefined1 *)0x0) goto LAB_0002328c;
LAB_00023270:
  if ((&DAT_000326da)[*param_1 * 0xc] == '\0') {
    puVar22 = (undefined1 *)0x0;
    goto LAB_0002328c;
  }
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - start configuration of configurable default data...",
           "pas_conf_configureDataForInstallFolder");
  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,6), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
  puVar22 = (undefined1 *)FUN_00021fa4(param_1,0);
  if (-1 < (int)puVar22) {
    snprintf((char *)&DAT_0003ed8c,0x200,
             "%s - pas_conf_configureForDefault(configurable) returned %d",
             "pas_conf_configureDataForInstallFolder",(int)puVar22);
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,4), 0 < iVar16)) {
      dlt_user_log_write_string(&local_4028,"CONF >> ");
      dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_4028);
    }
    goto LAB_000232d0;
  }
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_configureForDefault(configurable) FAILED",
           "pas_conf_configureDataForInstallFolder");
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,2), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
  goto LAB_000232ec;
LAB_00024030:
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_configureForNonDefault returned %d",
           "pas_conf_configureDataForInstallFolder",(int)local_4a5c);
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar16 = dlt_user_log_write_start(&DAT_00040260,&local_4028,4), 0 < iVar16)) {
    dlt_user_log_write_string(&local_4028,"CONF >> ");
    dlt_user_log_write_string(&local_4028,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_4028);
  }
  goto LAB_00023330;
LAB_00024440:
  sVar4 = strlen(pcVar23);
  iVar19 = iVar19 + sVar4 + 1;
  goto LAB_00023414;
}



//==== FUN_000258d0 @ 000258d0 size=12900

/* WARNING: Type propagation algorithm not settling */
/* WARNING: Restarted to delay deadcode elimination for space: ram */

undefined1 * FUN_000258d0(char *param_1)

{
  int iVar1;
  undefined1 *puVar2;
  int iVar3;
  size_t sVar4;
  size_t sVar5;
  int iVar6;
  void *pvVar7;
  size_t sVar8;
  undefined4 uVar9;
  size_t sVar10;
  int iVar11;
  undefined *puVar12;
  char *pcVar13;
  undefined1 uVar14;
  uint uVar15;
  bool bVar16;
  uint uVar17;
  char *pcVar18;
  undefined1 *puVar19;
  void *__ptr;
  uint uVar20;
  uint uVar21;
  uint *puVar22;
  undefined1 *param4;
  bool bVar23;
  char *pcVar24;
  bool bVar25;
  int local_1d18;
  int local_1d10;
  void *local_1d0c;
  int local_1d04;
  uint local_1d00;
  void *local_1cfc;
  int local_1cf4;
  uint local_1ce4;
  uint local_1cd4;
  uint local_1cd0;
  uint local_1ccc [64];
  char acStack_1bcc [256];
  char local_1acc;
  char local_1acb;
  char local_1aca;
  char local_1ac9;
  undefined auStack_1ac8 [32];
  char acStack_1aa8 [32];
  undefined auStack_1a88 [32];
  char acStack_1a68 [156];
  char acStack_19cc [256];
  char acStack_18cc [256];
  char local_17cc [256];
  char *local_16cc;
  undefined4 local_16c8;
  uint local_16c4;
  char *pcStack_16c0;
  undefined4 uStack_16bc;
  undefined4 uStack_16b8;
  char *pcStack_16b4;
  undefined4 uStack_16b0;
  undefined4 uStack_16ac;
  char *pcStack_16a8;
  undefined4 uStack_16a4;
  undefined4 uStack_16a0;
  char *pcStack_169c;
  undefined4 uStack_1698;
  undefined4 uStack_1694;
  uint local_eb4;
  char acStack_eaf [1584];
  char acStack_87f [2139];
  
  if (param_1 == (char *)0x0) {
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - NULL param","persadmin_resource_config_add");
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2), 0 < iVar1)) {
      dlt_user_log_write_string(&local_eb4,"CONF >> ");
      dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_eb4);
    }
  }
  else {
    uVar17 = 0;
    puVar22 = &local_16c4;
    local_16cc = "/Data/mnt-wt";
    local_16c8 = 1;
    local_16c4 = 0x309;
    pcStack_16c0 = "/Data/mnt-wt/shared";
    uStack_16bc = 0;
    uStack_16b8 = 1000;
    pcStack_16b4 = "/Data/mnt-c/shared";
    uStack_16b0 = 0;
    uStack_16ac = 1000;
    pcStack_16a8 = "/Data/mnt-wt/shared/public";
    uStack_16a4 = 0;
    uStack_16a0 = 0x3f8;
    pcStack_169c = "/Data/mnt-wt/shared/group";
    uStack_1698 = 0;
    uStack_1694 = 1000;
    do {
      uVar21 = puVar22[-2];
      iVar1 = FUN_000144bc(uVar21,1);
      if (iVar1 < 0) {
        if (((char)puVar22[-1] != '\0') || (iVar1 = FUN_0001486c(uVar21), iVar1 < 0))
        goto LAB_00025a68;
LAB_00025ba4:
        iVar1 = FUN_00021cb4();
        if (iVar1 == 0) goto LAB_00025950;
        uVar21 = FUN_000170d4(uVar21,&DAT_00033b60,"persistency",0,0,*puVar22);
        uVar21 = ~uVar21 >> 0x1f;
      }
      else {
        if ((char)puVar22[-1] == '\0') goto LAB_00025ba4;
LAB_00025950:
        uVar21 = 1;
      }
      uVar17 = uVar17 + 1;
      puVar22 = puVar22 + 3;
      uVar15 = uVar21;
      if (4 < uVar17) {
        uVar15 = 0;
      }
    } while (uVar15 != 0);
    if (uVar21 == 1) {
      iVar1 = FUN_000144bc(param_1,0);
      if (iVar1 < 0) {
        snprintf((char *)&DAT_0003ed8c,0x200,"%s - archive <%s> not found",
                 "pas_conf_unarchiveResourceFile",param_1);
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2), 0 < iVar1)) {
          dlt_user_log_write_string(&local_eb4,"CONF >> ");
          dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
          dlt_user_log_write_finish(&local_eb4);
        }
      }
      else {
        puVar2 = (undefined1 *)FUN_0001486c("/tmp/PAS/cfg/");
        if ((int)puVar2 < 0) {
          snprintf((char *)&DAT_0003ed8c,0x200,"%s - persadmin_create_folder(<%s>) FAILED",
                   "pas_conf_unarchiveResourceFile",param_1);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2), 0 < iVar1)) {
            dlt_user_log_write_string(&local_eb4,"CONF >> ");
            dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
            dlt_user_log_write_finish(&local_eb4);
          }
        }
        else {
          iVar1 = FUN_000203f0("/tmp/PAS/cfg/",0);
          if (iVar1 != 0) {
            iVar1 = FUN_0000f22c(param_1,"/tmp/PAS/cfg/");
            if (iVar1 < 0) {
              puVar2 = &DAT_ffec0001;
            }
            snprintf((char *)&DAT_0003ed8c,0x200,
                     "%s - persadmin_uncompress(<%s>, <%s>) returned <%d>",
                     "pas_conf_unarchiveResourceFile",param_1,"/tmp/PAS/cfg/",iVar1);
            if ((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) {
              iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4);
              if (0 < iVar1) {
                dlt_user_log_write_string(&local_eb4,"CONF >> ");
                dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                dlt_user_log_write_finish(&local_eb4);
              }
            }
            if (-1 < (int)puVar2) {
              if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
                iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2);
                if (0 < iVar1) {
                  dlt_user_log_write_string(&local_eb4,"CONF >> ");
                  dlt_user_log_write_string(&local_eb4,"pas_conf_checkSource: NOT IMPLEMENTED !!!");
                  dlt_user_log_write_finish(&local_eb4);
                }
              }
              memset(&local_eb4,0,0xe8c);
              snprintf((char *)&DAT_0003ed8c,0x200,"%s - started...",
                       "pas_conf_configureDataForPublic");
              if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                 (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,4), 0 < iVar1)) {
                dlt_user_log_write_string(&local_16cc,"CONF >> ");
                dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                dlt_user_log_write_finish(&local_16cc);
              }
              iVar1 = FUN_0000fe84("/tmp/PAS/cfg/resource/public/installRules.json",0);
              if (iVar1 < 0) {
                snprintf((char *)&DAT_0003ed8c,0x200,"%s - persAdmCfgFileOpen(%s) Failed err=%d",
                         "pas_conf_configureDataForPublic",
                         "/tmp/PAS/cfg/resource/public/installRules.json",iVar1);
                if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                   (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,2), 0 < iVar3)) {
                  dlt_user_log_write_string(&local_16cc,"CONF >> ");
                  dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                  dlt_user_log_write_finish(&local_16cc);
                }
LAB_00027544:
                uVar17 = 0;
LAB_00027548:
                puVar2 = (undefined1 *)0x0;
                param4 = &DAT_ffec0001;
              }
              else {
                iVar3 = FUN_00010908(iVar1,"public",&local_eb4);
                if (iVar3 < 0) {
                  snprintf((char *)&DAT_0003ed8c,0x200,
                           "%s - persAdmCfgRulesGetRuleForFolder(%s) Failed err=%d => skip it",
                           "pas_conf_configureDataForPublic",
                           "/tmp/PAS/cfg/resource/public/installRules.json",iVar3);
                  if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
                    uVar9 = 2;
LAB_00027b64:
                    iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,uVar9);
                    if (0 < iVar3) {
                      dlt_user_log_write_string(&local_16cc,"CONF >> ");
                      dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                      dlt_user_log_write_finish(&local_16cc);
                    }
                  }
LAB_00027bb0:
                  uVar17 = 1;
                  goto LAB_00027548;
                }
                snprintf((char *)&DAT_0003ed8c,0x200,"%s - install rule for public = <%d>",
                         "pas_conf_configureDataForPublic",local_eb4);
                if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                   (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,4), 0 < iVar3)) {
                  dlt_user_log_write_string(&local_16cc,"CONF >> ");
                  dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                  dlt_user_log_write_finish(&local_16cc);
                }
                if (local_eb4 == 2) {
                  snprintf((char *)&DAT_0003ed8c,0x200,
                           "%s - No configuration needed for public data",
                           "pas_conf_configureDataForPublic");
                  if ((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) {
                    uVar9 = 4;
                    goto LAB_00027b64;
                  }
                  goto LAB_00027bb0;
                }
                if (local_eb4 < 2) {
                  uVar21 = local_eb4 ^ 1;
                  iVar3 = FUN_000144bc("/Data/mnt-wt/shared/public");
                  if (iVar3 < 0) {
LAB_00028210:
                    bVar25 = true;
                    uVar17 = 1;
                    pcVar18 = "OK";
                  }
                  else {
                    if ((uVar21 & 1) == 0) {
                      iVar3 = FUN_00014bb0("/Data/mnt-wt/shared/public");
                      if (-1 < iVar3) goto LAB_00028210;
                    }
                    else {
                      iVar3 = FUN_000203f0("/Data/mnt-wt/shared/public",0);
                      if (iVar3 != 0) goto LAB_00028210;
                    }
                    bVar25 = false;
                    pcVar18 = "FAILED";
                    uVar17 = 0;
                  }
                  snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_removeDataForPublic(%d)...%s",
                           "pas_conf_configureDataForPublic",uVar21,pcVar18);
                  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                     (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,2), 0 < iVar3)) {
                    dlt_user_log_write_string(&local_16cc,"CONF >> ");
                    dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                    dlt_user_log_write_finish(&local_16cc);
                  }
                  if (bVar25) goto LAB_00025fb0;
                  goto LAB_00027548;
                }
LAB_00025fb0:
                builtin_strncpy(local_17cc,"/Data/mnt-wt/shared/public",0x1b);
                iVar3 = FUN_000144bc(local_17cc,1);
                if ((iVar3 < 0) && (iVar3 = FUN_0001486c(local_17cc), iVar3 < 0)) goto LAB_00027544;
                iVar3 = FUN_00020660(local_17cc,"/tmp/PAS/cfg/resource/public/public",&local_eb4);
                if (iVar3 == 0) {
                  snprintf((char *)&DAT_0003ed8c,0x200,
                           "%s - pas_conf_getContextInstallFolder FAILED",
                           "pas_conf_configureDataForPublic");
                  if (DAT_00040268 == (char *)0x0) {
                    param4 = &DAT_ffec0001;
                    puVar2 = (undefined1 *)0x0;
                  }
                  else if (*DAT_00040268 < '\x02') {
                    param4 = &DAT_ffec0001;
                    puVar2 = (undefined1 *)0x0;
                  }
                  else {
                    iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,2);
                    if (0 < iVar3) {
                      dlt_user_log_write_string(&local_16cc,"CONF >> ");
                      dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                      dlt_user_log_write_finish(&local_16cc);
                    }
                    param4 = &DAT_ffec0001;
                    puVar2 = (undefined1 *)0x0;
                  }
LAB_000274a4:
                  uVar17 = 0;
                }
                else {
                  puVar2 = (undefined1 *)FUN_00022cc0(&local_eb4);
                  if ((int)puVar2 < 0) {
                    snprintf((char *)&DAT_0003ed8c,0x200,
                             "%s - pas_conf_configureDataForInstallFolder FAILED err=%d",
                             "pas_conf_configureDataForPublic",(int)puVar2);
                    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                       (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,2), 0 < iVar3)) {
                      dlt_user_log_write_string(&local_16cc,"CONF >> ");
                      dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                      dlt_user_log_write_finish(&local_16cc);
                    }
                    param4 = puVar2;
                    goto LAB_000274a4;
                  }
                  snprintf((char *)&DAT_0003ed8c,0x200,
                           "%s - pas_conf_configureDataForInstallFolder returned %d",
                           "pas_conf_configureDataForPublic",(int)puVar2);
                  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                     (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,6), 0 < iVar3)) {
                    dlt_user_log_write_string(&local_16cc,"CONF >> ");
                    dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                    dlt_user_log_write_finish(&local_16cc);
                  }
                  iVar3 = FUN_00021cb4();
                  if (iVar3 == 0) {
                    uVar17 = 1;
                    param4 = &DAT_ffec0001;
                  }
                  else {
                    param4 = (undefined1 *)FUN_00021d24(local_17cc,&DAT_00033b60,"persistency",0,0);
                    uVar17 = ~(uint)param4 >> 0x1f;
                  }
                }
              }
              iVar3 = FUN_00021ac8(&local_eb4);
              if (iVar3 == 0) {
                uVar17 = 0;
              }
              if (-1 < iVar1) {
                FUN_0001011c(iVar1);
              }
              if (uVar17 != 0) {
                param4 = puVar2;
              }
              if ((int)param4 < 0) {
                param4 = (undefined1 *)0x0;
                local_1d18 = 0;
                goto LAB_00025b1c;
              }
              snprintf((char *)&DAT_0003ed8c,0x200,"%s - %d resources installed for public",
                       "persadmin_resource_config_add",(int)param4);
              if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                 (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4), 0 < iVar1)) {
                dlt_user_log_write_string(&local_eb4,"CONF >> ");
                dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                dlt_user_log_write_finish(&local_eb4);
              }
              local_1cd0 = 2;
              snprintf((char *)&DAT_0003ed8c,0x200,"%s - started...",
                       "pas_conf_configureDataForGroups");
              if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                 (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4), 0 < iVar1)) {
                dlt_user_log_write_string(&local_eb4,"CONF >> ");
                dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                dlt_user_log_write_finish(&local_eb4);
              }
              iVar1 = FUN_0000fe84("/tmp/PAS/cfg/resource/groups/installRules.json",0);
              if (iVar1 < 0) {
                snprintf((char *)&DAT_0003ed8c,0x200,"%s - persAdmCfgFileOpen(%s) Failed err=%d",
                         "pas_conf_configureDataForGroups",
                         "/tmp/PAS/cfg/resource/groups/installRules.json",iVar1);
                if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                   (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2), 0 < iVar1)) {
                  dlt_user_log_write_string(&local_eb4,"CONF >> ");
                  dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                  dlt_user_log_write_finish(&local_eb4);
                }
              }
              else {
                sVar4 = FUN_00010724();
                bVar25 = sVar4 == 0;
                if ((int)sVar4 < 1) {
                  local_1cfc = (void *)0x0;
                }
                else {
                  local_1cfc = malloc(sVar4);
                  if (local_1cfc == (void *)0x0) {
                    bVar25 = false;
                  }
                  else {
                    sVar5 = FUN_00010808(iVar1,local_1cfc,sVar4);
                    if (sVar4 == sVar5) {
                      bVar25 = true;
                    }
                    else {
                      snprintf((char *)&DAT_0003ed8c,0x200,
                               "%s - persAdmCfgRulesGetFoldersList returned %d (expected %d)",
                               "pas_conf_configureDataForGroups",sVar5,sVar4);
                      bVar25 = false;
                      if (DAT_00040268 != (char *)0x0) {
                        if (('\x01' < *DAT_00040268) &&
                           (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2), 0 < iVar3)
                           ) {
                          dlt_user_log_write_string(&local_eb4,"CONF >> ");
                          dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                          dlt_user_log_write_finish(&local_eb4);
                        }
                        bVar25 = false;
                      }
                    }
                  }
                }
                snprintf((char *)&DAT_0003ed8c,0x200,
                         "%s - persAdmCfgRulesGetSizeFoldersList returned %d",
                         "pas_conf_configureDataForGroups",sVar4);
                if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                   (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2), 0 < iVar3)) {
                  dlt_user_log_write_string(&local_eb4,"CONF >> ");
                  dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                  dlt_user_log_write_finish(&local_eb4);
                }
                if (bVar25) {
                  if ((int)sVar4 < 1) {
                    bVar25 = true;
                    local_1cf4 = 0;
                  }
                  else {
                    local_1cf4 = 0;
                    local_1d10 = 0;
                    do {
                      local_16cc = (char *)0x0;
                      pcVar18 = (char *)((int)local_1cfc + local_1d10);
                      sVar5 = strlen(pcVar18);
                      if (sVar5 != 2) {
LAB_0002622c:
                        snprintf((char *)&DAT_0003ed8c,0x200,"%s - invalid group ID : <<%s>>",
                                 "pas_conf_isGroupIdValid",pcVar18);
                        if ((DAT_00040268 != (char *)0x0) &&
                           (('\x02' < *DAT_00040268 &&
                            (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,3), 0 < iVar3
                            )))) {
                          dlt_user_log_write_string(&local_eb4,"CONF >> ");
                          dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                          dlt_user_log_write_finish(&local_eb4);
                        }
                        bVar25 = false;
                        break;
                      }
                      iVar3 = sscanf(pcVar18,"%X",&local_16cc);
                      if ((iVar3 != 1) || ((char *)0x7f < local_16cc)) goto LAB_0002622c;
                      snprintf((char *)&DAT_0003ed8c,0x200,
                               "%s - Start configuration for group <<%s>>",
                               "pas_conf_configureDataForGroups",pcVar18);
                      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                         (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4), 0 < iVar3))
                      {
                        dlt_user_log_write_string(&local_eb4,"CONF >> ");
                        dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                        dlt_user_log_write_finish(&local_eb4);
                      }
                      iVar3 = FUN_00010908(iVar1,pcVar18,&local_1cd0);
                      uVar17 = local_1cd0;
                      if (iVar3 < 0) {
LAB_00026ea4:
                        bVar25 = true;
                      }
                      else {
                        if (local_1cd0 == 2) {
                          snprintf((char *)&DAT_0003ed8c,0x200,
                                   "%s - No configuration needed for group <<%s>>",
                                   "pas_conf_configureDataForGroups",pcVar18);
                          if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                             (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4),
                             0 < iVar3)) {
                            dlt_user_log_write_string(&local_eb4,"CONF >> ");
                            dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                            dlt_user_log_write_finish(&local_eb4);
                          }
                          goto LAB_00026ea4;
                        }
                        memset(&local_eb4,0,0xe8c);
                        if (uVar17 < 2) {
                          snprintf(acStack_18cc,0x100,"%s%s","/Data/mnt-wt/shared/group/",pcVar18);
                          iVar3 = FUN_000144bc(acStack_18cc,1);
                          uVar21 = uVar17 ^ 1;
                          if (iVar3 < 0) {
LAB_00026f1c:
                            snprintf(local_17cc,0x100,"%s/%s/%s","/tmp/PAS/cfg/resource/groups",
                                     pcVar18,"GroupContent.json");
                            iVar3 = FUN_000144bc(local_17cc,0);
                            if (iVar3 == 0) {
                              snprintf((char *)&DAT_0003ed8c,0x200,"%s - <%s> does not exist",
                                       "pas_conf_removeGroupMembers",local_17cc);
                              if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                                 (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,4),
                                 0 < iVar3)) {
                                dlt_user_log_write_string(&local_16cc,"CONF >> ");
                                dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                                dlt_user_log_write_finish(&local_16cc);
                              }
                            }
                            else {
                              iVar3 = FUN_0000fe84(local_17cc,4);
                              if (iVar3 < 0) {
                                bVar25 = true;
LAB_00026f84:
                                if (-1 < iVar3) {
                                  pvVar7 = (void *)0x0;
                                  goto LAB_000287b4;
                                }
                              }
                              else {
                                sVar5 = FUN_00010dfc();
                                if ((int)sVar5 < 0) {
                                  bVar25 = false;
                                  goto LAB_00026f84;
                                }
                                if (sVar5 == 0) {
                                  bVar25 = true;
                                  pvVar7 = (void *)0x0;
                                }
                                else {
                                  pvVar7 = malloc(sVar5);
                                  if ((pvVar7 == (void *)0x0) ||
                                     (sVar8 = FUN_00010edc(iVar3,pvVar7,sVar5), sVar5 != sVar8)) {
                                    bVar25 = false;
                                  }
                                  else {
                                    iVar6 = 0;
                                    do {
                                      pcVar13 = (char *)((int)pvVar7 + iVar6);
                                      iVar11 = FUN_00020280(pcVar18,pcVar13);
                                      if (iVar11 == 0) {
                                        snprintf((char *)&DAT_0003ed8c,0x200,
                                                 "%s - pas_conf_removeMemberFromGroup(<%s>, <%s>)...%s"
                                                 ,"pas_conf_removeGroupMembers",pcVar18,pcVar13,
                                                 "FAILED");
                                        bVar25 = false;
                                        if ((DAT_00040268 == (char *)0x0) ||
                                           (bVar25 = false, *DAT_00040268 < '\x02')) break;
                                        uVar9 = 2;
LAB_0002885c:
                                        iVar11 = dlt_user_log_write_start
                                                           (&DAT_00040260,&local_16cc,uVar9);
                                        if (0 < iVar11) {
                                          dlt_user_log_write_string(&local_16cc,"CONF >> ");
                                          dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                                          dlt_user_log_write_finish(&local_16cc);
                                        }
                                      }
                                      else {
                                        snprintf((char *)&DAT_0003ed8c,0x200,
                                                 "%s - pas_conf_removeMemberFromGroup(<%s>, <%s>)...%s"
                                                 ,"pas_conf_removeGroupMembers",pcVar18,pcVar13,"OK"
                                                );
                                        if ((DAT_00040268 != (char *)0x0) &&
                                           ('\x05' < *DAT_00040268)) {
                                          uVar9 = 6;
                                          bVar25 = true;
                                          goto LAB_0002885c;
                                        }
                                        bVar25 = true;
                                      }
                                      sVar8 = strlen(pcVar13);
                                      iVar6 = iVar6 + sVar8 + 1;
                                      if (iVar6 < (int)sVar5) {
                                        bVar23 = bVar25;
                                      }
                                      else {
                                        bVar23 = false;
                                      }
                                    } while (bVar23);
                                  }
                                }
LAB_000287b4:
                                FUN_0001011c(iVar3);
                                if (pvVar7 != (void *)0x0) {
                                  free(pvVar7);
                                }
                              }
                              if (!bVar25) goto LAB_00026f98;
                            }
                            uVar15 = 1;
                            pcVar13 = "OK";
                            uVar20 = uVar21 & 1;
                          }
                          else {
                            if ((uVar21 & 1) == 0) {
                              iVar3 = FUN_00014bb0(acStack_18cc);
                              if (-1 < iVar3) goto LAB_00026f1c;
                            }
                            else {
                              iVar3 = FUN_000203f0(acStack_18cc,0);
                              if (iVar3 != 0) goto LAB_00026f1c;
                            }
LAB_00026f98:
                            uVar20 = 0;
                            pcVar13 = "FAILED";
                            uVar15 = 0;
                          }
                          local_1ce4 = uVar21 & 1;
                          snprintf((char *)&DAT_0003ed8c,0x200,
                                   "%s - pas_conf_removeDataForGroup(%s, %d)...%s",
                                   "pas_conf_configureDataForGroup",pcVar18,uVar21,pcVar13);
                          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                             (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,2),
                             0 < iVar3)) {
                            dlt_user_log_write_string(&local_16cc,"CONF >> ");
                            dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                            dlt_user_log_write_finish(&local_16cc);
                          }
                          if (uVar20 != 0) goto LAB_00026b54;
LAB_00027044:
                          puVar19 = (undefined1 *)0x0;
                          puVar2 = &DAT_ffec0001;
LAB_00026d70:
                          iVar3 = FUN_00021ac8(&local_eb4);
                          if ((iVar3 != 0) && (uVar15 != 0)) {
                            puVar2 = puVar19;
                          }
LAB_00026d88:
                          bVar25 = -1 < (int)puVar2;
                          if (bVar25) {
                            local_1cf4 = local_1cf4 + (int)puVar2;
                          }
                        }
                        else {
                          local_1ce4 = 1;
LAB_00026b54:
                          local_eb4 = uVar17;
                          snprintf((char *)local_1ccc,0x100,"%s/%s","/Data/mnt-wt/shared/group",
                                   pcVar18);
                          snprintf(acStack_1bcc,0x100,"%s/%s","/tmp/PAS/cfg/resource/groups",pcVar18
                                  );
                          iVar3 = FUN_000144bc(local_1ccc,1);
                          if ((iVar3 < 0) && (iVar3 = FUN_0001486c(local_1ccc), iVar3 < 0)) {
LAB_00027cc4:
                            uVar15 = 0;
                            goto LAB_00027044;
                          }
                          iVar3 = FUN_00020660(local_1ccc,acStack_1bcc,&local_eb4);
                          if (iVar3 == 0) {
                            snprintf((char *)&DAT_0003ed8c,0x200,
                                     "%s - pas_conf_getContextInstallFolder FAILED",
                                     "pas_conf_configureDataForGroup");
                            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                               (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,2),
                               0 < iVar3)) {
                              dlt_user_log_write_string(&local_16cc,"CONF >> ");
                              dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                              dlt_user_log_write_finish(&local_16cc);
                            }
                            goto LAB_00027cc4;
                          }
                          snprintf(&local_1acc,0x100,"%s/%s",acStack_eaf,"GroupContent.json");
                          snprintf(acStack_19cc,0x100,"%s/%s",acStack_87f,"GroupContent.json");
                          iVar3 = FUN_000144bc(acStack_19cc,0);
                          if (-1 < iVar3) {
                            iVar3 = FUN_0000fe84(acStack_19cc,4);
                            if (iVar3 < 0) {
                              local_1cd4 = 1;
                              goto LAB_00027684;
                            }
                            sVar5 = FUN_00010dfc();
                            if ((int)sVar5 < 1) {
                              pvVar7 = (void *)0x0;
                              local_1cd4 = 1;
                              FUN_0001011c(iVar3);
                              goto LAB_0002768c;
                            }
                            pvVar7 = malloc(sVar5);
                            if (pvVar7 == (void *)0x0) {
                              FUN_0001011c(iVar3);
                            }
                            else {
                              sVar8 = FUN_00010edc(iVar3,pvVar7,sVar5);
                              FUN_0001011c(iVar3);
                              if (sVar5 == sVar8) {
                                local_1cd4 = 1;
                                goto LAB_0002768c;
                              }
                            }
                            __ptr = (void *)0x0;
                            goto LAB_00026c80;
                          }
                          local_1cd4 = 0;
LAB_00027684:
                          pvVar7 = (void *)0x0;
                          sVar5 = 0;
LAB_0002768c:
                          iVar3 = FUN_0000fe84(&local_1acc,4);
                          if (iVar3 < 0) {
                            sVar8 = 0;
                            __ptr = (void *)0x0;
LAB_000276a8:
                            if (0 < (int)sVar5) {
                              iVar3 = 0;
                              do {
                                pcVar13 = (char *)((int)pvVar7 + iVar3);
                                bVar25 = true;
                                if (0 < (int)sVar8) {
                                  iVar6 = 0;
                                  do {
                                    pcVar24 = (char *)((int)__ptr + iVar6);
                                    sVar10 = strlen(pcVar24);
                                    iVar6 = iVar6 + sVar10 + 1;
                                    iVar11 = strcmp(pcVar13,pcVar24);
                                    if (iVar11 == 0) goto LAB_0002771c;
                                  } while (iVar6 < (int)sVar8);
                                }
                                snprintf((char *)&DAT_0003ed8c,0x200,
                                         "%s - New member <<%s>> for group <<%s>>",
                                         "pas_conf_identifyAndAddNewMembersToGroup",pcVar13,pcVar18)
                                ;
                                if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                                   (iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,4),
                                   0 < iVar6)) {
                                  dlt_user_log_write_string(&local_16cc,"CONF >> ");
                                  dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                                  dlt_user_log_write_finish(&local_16cc);
                                }
                                snprintf(local_17cc,0x100,"%s%s","/Data/mnt-wt/shared/group/",
                                         pcVar18);
                                snprintf(acStack_18cc,0x100,"%s/%s/%s%s","/Data/mnt-wt",pcVar13,
                                         "shared_group_",pcVar18);
                                iVar6 = FUN_00014f94(acStack_18cc,local_17cc);
                                if (iVar6 < 0) {
                                  snprintf((char *)&DAT_0003ed8c,0x200,
                                           "%s - persadmin_create_symbolic_link(<%s>, <%s>) %s",
                                           "pas_conf_addMemberToGroup",acStack_18cc,local_17cc,
                                           "FAILED");
                                  if ((DAT_00040268 != (char *)0x0) &&
                                     (bVar25 = false, '\x01' < *DAT_00040268)) {
                                    uVar9 = 2;
                                    bVar23 = false;
                                    goto LAB_00027a18;
                                  }
                                  bVar25 = false;
                                  bVar23 = bVar25;
                                }
                                else {
                                  snprintf((char *)&DAT_0003ed8c,0x200,
                                           "%s - persadmin_create_symbolic_link(<%s>, <%s>) %s",
                                           "pas_conf_addMemberToGroup",acStack_18cc,local_17cc,"OK")
                                  ;
                                  if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) {
LAB_0002771c:
                                    bVar23 = true;
                                  }
                                  else {
                                    bVar23 = true;
                                    uVar9 = 6;
LAB_00027a18:
                                    iVar6 = dlt_user_log_write_start
                                                      (&DAT_00040260,&local_16cc,uVar9);
                                    if (0 < iVar6) {
                                      dlt_user_log_write_string(&local_16cc,"CONF >> ");
                                      dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                                      dlt_user_log_write_finish(&local_16cc);
                                    }
                                  }
                                }
                                sVar10 = strlen(pcVar13);
                                iVar3 = iVar3 + sVar10 + 1;
                                if ((int)sVar5 <= iVar3) {
                                  bVar25 = false;
                                }
                              } while (bVar25);
                              if (!bVar23) goto LAB_00026c80;
                            }
                            if ((int)sVar8 < 1) {
                              uVar21 = 1;
                              uVar17 = uVar21;
                            }
                            else {
                              uVar17 = 1;
                              iVar3 = 0;
                              do {
                                pcVar13 = (char *)((int)__ptr + iVar3);
                                if (0 < (int)sVar5) {
                                  iVar6 = 0;
                                  do {
                                    pcVar24 = (char *)((int)pvVar7 + iVar6);
                                    sVar10 = strlen(pcVar24);
                                    iVar6 = iVar6 + sVar10 + 1;
                                    iVar11 = strcmp(pcVar24,pcVar13);
                                    if (iVar11 == 0) goto LAB_000277c4;
                                  } while (iVar6 < (int)sVar5);
                                }
                                snprintf((char *)&DAT_0003ed8c,0x200,
                                         "%s - Obsolete member <<%s>> for group <<%s>>",
                                         "pas_conf_identifyAndRemoveObsoleteGroupMembers",pcVar13,
                                         pcVar18);
                                if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                                   (iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,6),
                                   0 < iVar6)) {
                                  dlt_user_log_write_string(&local_16cc,"CONF >> ");
                                  dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                                  dlt_user_log_write_finish(&local_16cc);
                                }
                                uVar17 = FUN_00020280(pcVar18,pcVar13);
LAB_000277c4:
                                sVar10 = strlen(pcVar13);
                                uVar21 = (uint)(uVar17 != 0);
                                iVar3 = iVar3 + sVar10 + 1;
                                iVar6 = 0;
                                if (uVar17 != 0) {
                                  iVar6 = iVar3 - sVar8;
                                }
                              } while (iVar6 < 0 != (uVar17 != 0 && SBORROW4(iVar3,sVar8)));
                            }
                            if ((uVar21 & local_1cd4) != 0) {
                              iVar3 = FUN_000151e0(acStack_19cc,&local_1acc);
                              if (iVar3 < 0) {
                                uVar17 = 0;
                              }
                              snprintf((char *)&DAT_0003ed8c,0x200,
                                       "%s - persadmin_copy_file(<%s>, <%s>) returned <%d>",
                                       "pas_conf_configureGroupMembers",acStack_19cc,&local_1acc,
                                       iVar3);
                              if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                                 (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,6),
                                 0 < iVar3)) {
                                dlt_user_log_write_string(&local_16cc,"CONF >> ");
                                dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                                dlt_user_log_write_finish(&local_16cc);
                              }
                            }
                          }
                          else {
                            sVar8 = FUN_00010dfc();
                            if ((int)sVar8 < 1) {
                              __ptr = (void *)0x0;
                              FUN_0001011c(iVar3);
                              goto LAB_000276a8;
                            }
                            __ptr = malloc(sVar8);
                            if (__ptr == (void *)0x0) {
                              FUN_0001011c(iVar3);
                            }
                            else {
                              sVar10 = FUN_00010edc(iVar3,__ptr,sVar8);
                              FUN_0001011c(iVar3);
                              if (sVar10 == sVar5) goto LAB_000276a8;
                            }
LAB_00026c80:
                            uVar17 = 0;
                          }
                          if (pvVar7 != (void *)0x0) {
                            free(pvVar7);
                          }
                          if (__ptr != (void *)0x0) {
                            free(__ptr);
                          }
                          if (uVar17 != 0) {
                            pcVar13 = "OK";
                          }
                          else {
                            pcVar13 = "FAILED";
                            local_1ce4 = 0;
                          }
                          uVar15 = (uint)(uVar17 != 0);
                          snprintf((char *)&DAT_0003ed8c,0x200,
                                   "%s - pas_conf_configureGroupMembers ... %s",
                                   "pas_conf_configureDataForGroup",pcVar13);
                          if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                             (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,4),
                             0 < iVar3)) {
                            dlt_user_log_write_string(&local_16cc,"CONF >> ");
                            dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                            dlt_user_log_write_finish(&local_16cc);
                          }
                          if (local_1ce4 == 0) goto LAB_00027044;
                          puVar2 = (undefined1 *)FUN_00022cc0(&local_eb4);
                          if (-1 < (int)puVar2) {
                            snprintf((char *)&DAT_0003ed8c,0x200,
                                     "%s - pas_conf_configureDataForInstallFolder returned %d",
                                     "pas_conf_configureDataForGroup",(int)puVar2);
                            if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                               (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,4),
                               0 < iVar3)) {
                              dlt_user_log_write_string(&local_16cc,"CONF >> ");
                              dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                              dlt_user_log_write_finish(&local_16cc);
                            }
                            iVar3 = FUN_00021cb4();
                            puVar19 = puVar2;
                            if (iVar3 == 0) {
                              uVar15 = 1;
                              puVar2 = &DAT_ffec0001;
                            }
                            else {
                              puVar2 = (undefined1 *)
                                       FUN_00021d24(local_1ccc,&DAT_00033b60,"persistency",0,0);
                              uVar15 = ~(uint)puVar2 >> 0x1f;
                            }
                            goto LAB_00026d70;
                          }
                          snprintf((char *)&DAT_0003ed8c,0x200,
                                   "%s - pas_conf_configureDataForInstallFolder FAILED err=%d",
                                   "pas_conf_configureDataForGroup",(int)puVar2);
                          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                             (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,2),
                             0 < iVar3)) {
                            dlt_user_log_write_string(&local_16cc,"CONF >> ");
                            dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                            dlt_user_log_write_finish(&local_16cc);
                          }
                          iVar3 = FUN_00021ac8(&local_eb4);
                          if (iVar3 != 0) goto LAB_00026d88;
                          bVar25 = false;
                        }
                        snprintf((char *)&DAT_0003ed8c,0x200,
                                 "%s - pas_conf_configureDataForGroup(%s) returned %d",
                                 "pas_conf_configureDataForGroups",pcVar18,(int)puVar2);
                        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                           (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4), 0 < iVar3)
                           ) {
                          dlt_user_log_write_string(&local_eb4,"CONF >> ");
                          dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                          dlt_user_log_write_finish(&local_eb4);
                        }
                      }
                      sVar5 = strlen(pcVar18);
                      local_1d10 = local_1d10 + sVar5 + 1;
                      if (local_1d10 < (int)sVar4) {
                        bVar23 = bVar25;
                      }
                      else {
                        bVar23 = false;
                      }
                    } while (bVar23);
                  }
                }
                else {
                  bVar25 = false;
                  local_1cf4 = 0;
                }
                if (local_1cfc != (void *)0x0) {
                  free(local_1cfc);
                }
                FUN_0001011c(iVar1);
                if (bVar25) {
                  snprintf((char *)&DAT_0003ed8c,0x200,"%s - %d resources installed for groups",
                           "persadmin_resource_config_add",local_1cf4);
                  param4 = param4 + local_1cf4;
                  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                     (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4), 0 < iVar1)) {
                    dlt_user_log_write_string(&local_eb4,"CONF >> ");
                    dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                    dlt_user_log_write_finish(&local_eb4);
                  }
                  snprintf((char *)&DAT_0003ed8c,0x200,"%s - started...",
                           "pas_conf_configureDataForApplications");
                  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                     (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4), 0 < iVar1)) {
                    dlt_user_log_write_string(&local_eb4,"CONF >> ");
                    dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                    dlt_user_log_write_finish(&local_eb4);
                  }
                  iVar1 = FUN_0000fe84("/tmp/PAS/cfg/resource/apps/installRules.json",0);
                  if (iVar1 < 0) {
                    snprintf((char *)&DAT_0003ed8c,0x200,"%s - persAdmCfgFileOpen(%s) Failed err=%d"
                             ,"pas_conf_configureDataForApplications",
                             "/tmp/PAS/cfg/resource/apps/installRules.json",iVar1);
                    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                       (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2), 0 < iVar3)) {
                      dlt_user_log_write_string(&local_eb4,"CONF >> ");
                      dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                      dlt_user_log_write_finish(&local_eb4);
                    }
                    local_1d0c = (void *)0x0;
LAB_0002720c:
                    bVar25 = false;
                    local_1d10 = 0;
                    local_1d04 = -1;
                  }
                  else {
                    sVar4 = FUN_00010724();
                    bVar25 = sVar4 == 0;
                    if ((int)sVar4 < 1) {
                      snprintf((char *)&DAT_0003ed8c,0x200,
                               "%s - persAdmCfgRulesGetSizeFoldersList returned %d",
                               "pas_conf_configureDataForApplications",sVar4);
                      if (DAT_00040268 == (char *)0x0) {
                        local_1d0c = (void *)0x0;
                      }
                      else {
                        if (bVar25) {
                          local_1d0c = (void *)0x0;
LAB_000281e8:
                          if (*DAT_00040268 < '\x06') goto LAB_000263d0;
                          bVar25 = true;
                        }
                        else {
                          local_1d0c = (void *)0x0;
                          if (*DAT_00040268 < '\x02') goto LAB_0002720c;
                        }
LAB_00026388:
                        iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_eb4);
                        if (0 < iVar3) {
                          dlt_user_log_write_string(&local_eb4,"CONF >> ");
                          dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                          dlt_user_log_write_finish(&local_eb4);
                        }
                      }
                      if (!bVar25) goto LAB_0002720c;
                    }
                    else {
                      local_1d0c = malloc(sVar4);
                      if (local_1d0c == (void *)0x0) {
LAB_00028690:
                        snprintf((char *)&DAT_0003ed8c,0x200,
                                 "%s - persAdmCfgRulesGetSizeFoldersList returned %d",
                                 "pas_conf_configureDataForApplications",sVar4);
                        if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
                          bVar25 = false;
                          goto LAB_00026388;
                        }
                        goto LAB_0002720c;
                      }
                      sVar5 = FUN_00010808(iVar1,local_1d0c,sVar4);
                      if (sVar4 != sVar5) {
                        snprintf((char *)&DAT_0003ed8c,0x200,
                                 "%s - persAdmCfgRulesGetFoldersList returned %d (expected %d)",
                                 "pas_conf_configureDataForApplications",sVar5,sVar4);
                        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                           (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2), 0 < iVar3)
                           ) {
                          dlt_user_log_write_string(&local_eb4,"CONF >> ");
                          dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                          dlt_user_log_write_finish(&local_eb4);
                        }
                        goto LAB_00028690;
                      }
                      snprintf((char *)&DAT_0003ed8c,0x200,
                               "%s - persAdmCfgRulesGetSizeFoldersList returned %d",
                               "pas_conf_configureDataForApplications",sVar4);
                      if (DAT_00040268 != (char *)0x0) goto LAB_000281e8;
                    }
LAB_000263d0:
                    local_1d04 = FUN_0000fe84("/tmp/PAS/cfg/resource/apps/ownershipConfiguration.json"
                                              ,5);
                    if ((((local_1d04 < 0) &&
                         (snprintf((char *)&DAT_0003ed8c,0x200,
                                   "%s - persAdmCfgFileOpen(%s) Failed err=%d",
                                   "pas_conf_configureDataForApplications",
                                   "/tmp/PAS/cfg/resource/apps/ownershipConfiguration.json",
                                   local_1d04), DAT_00040268 != (char *)0x0)) &&
                        ('\x02' < *DAT_00040268)) &&
                       (iVar3 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,3), 0 < iVar3)) {
                      dlt_user_log_write_string(&local_eb4,"CONF >> ");
                      dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                      dlt_user_log_write_finish(&local_eb4);
                    }
                    if ((int)sVar4 < 1) {
                      bVar25 = true;
                      local_1d10 = 0;
                    }
                    else {
                      local_1d10 = 0;
                      bVar23 = false;
                      iVar3 = 0;
                      do {
                        memset(acStack_1bcc,0,0x84);
                        pcVar18 = (char *)((int)local_1d0c + iVar3);
                        snprintf((char *)&DAT_0003ed8c,0x200,
                                 "%s - Start configuration for app <<%s>>",
                                 "pas_conf_configureDataForApplications",pcVar18);
                        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                           (iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4), 0 < iVar6)
                           ) {
                          dlt_user_log_write_string(&local_eb4,"CONF >> ");
                          dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                          dlt_user_log_write_finish(&local_eb4);
                        }
                        if (bVar23) {
                          bVar23 = false;
                          local_1ccc[0] = 0;
LAB_000264bc:
                          iVar6 = FUN_000112bc(local_1d04,pcVar18,acStack_1bcc);
                          if (((iVar6 < 0) &&
                              (snprintf((char *)&DAT_0003ed8c,0x200,
                                        "%s - No specific ownership configuration found for application:%s"
                                        ,"pas_conf_configureDataForApplications",pcVar18),
                              DAT_00040268 != (char *)0x0)) &&
                             (('\x02' < *DAT_00040268 &&
                              (iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,3),
                              0 < iVar6)))) {
                            dlt_user_log_write_string(&local_eb4,"CONF >> ");
                            dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                            dlt_user_log_write_finish(&local_eb4);
                          }
                          uVar17 = local_1ccc[0];
                          memcpy(&local_1acc,acStack_1bcc,0x84);
                          memset(&local_eb4,0,0xe8c);
                          if (uVar17 < 2) {
                            snprintf((char *)&local_16cc,0x100,"%s%s","/Data/mnt-wt/",pcVar18);
                            uVar21 = uVar17 ^ 1;
                            iVar6 = FUN_000144bc(&local_16cc);
                            local_1cfc = (void *)(uVar21 & 1);
                            if (iVar6 < 0) {
LAB_00027d08:
                              snprintf((char *)&DAT_0003ed8c,0x200,
                                       "%s - pas_conf_removeDataForApp(%s, %d)...%s",
                                       "pas_conf_configureDataForApp",pcVar18,uVar21,"OK");
                              uVar21 = (uint)local_1cfc;
                              if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
                                local_1d00 = 1;
                                uVar9 = 6;
                                goto LAB_00026864;
                              }
                              local_1d00 = 1;
LAB_000268b0:
                              if (uVar21 != 0) goto LAB_00026510;
                            }
                            else {
                              if (local_1cfc == (void *)0x0) {
                                iVar6 = FUN_00014bb0(&local_16cc);
                                if (-1 < iVar6) goto LAB_00027d08;
                              }
                              else {
                                iVar6 = FUN_000203f0(&local_16cc,4);
                                if (iVar6 != 0) goto LAB_00027d08;
                              }
                              snprintf((char *)&DAT_0003ed8c,0x200,
                                       "%s - pas_conf_removeDataForApp(%s, %d)...%s",
                                       "pas_conf_configureDataForApp",pcVar18,uVar21,"FAILED");
                              if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
                                local_1d00 = 0;
                                uVar9 = 2;
                                uVar21 = 0;
LAB_00026864:
                                iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,uVar9);
                                if (0 < iVar6) {
                                  dlt_user_log_write_string(&local_16cc,"CONF >> ");
                                  dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                                  dlt_user_log_write_finish(&local_16cc);
                                }
                                goto LAB_000268b0;
                              }
                              local_1d00 = 0;
                            }
LAB_000268b8:
                            puVar2 = (undefined1 *)0x0;
                            puVar19 = &DAT_ffec0001;
LAB_00026640:
                            iVar6 = FUN_00021ac8(&local_eb4);
                            if ((iVar6 != 0) && (local_1d00 != 0)) {
                              puVar19 = puVar2;
                            }
LAB_0002665c:
                            puVar2 = puVar19;
                            if ((int)puVar19 < 0) goto LAB_0002717c;
                            local_1d10 = local_1d10 + (int)puVar19;
                            bVar25 = true;
                          }
                          else {
                            local_1cfc = (void *)0x1;
LAB_00026510:
                            local_eb4 = uVar17;
                            snprintf(acStack_19cc,0x100,"%s/%s","/Data/mnt-wt",pcVar18);
                            snprintf(acStack_18cc,0x100,"%s/%s","/tmp/PAS/cfg/resource/apps",pcVar18
                                    );
                            iVar6 = FUN_000144bc(acStack_19cc,1);
                            if ((iVar6 < 0) && (iVar6 = FUN_0001486c(acStack_19cc), iVar6 < 0)) {
LAB_000284a0:
                              local_1d00 = 0;
                              goto LAB_000268b8;
                            }
                            iVar6 = FUN_00020660(acStack_19cc,acStack_18cc,&local_eb4);
                            if (iVar6 == 0) {
                              snprintf((char *)&DAT_0003ed8c,0x200,
                                       "%s - pas_conf_getContextInstallFolder FAILED",
                                       "pas_conf_configureDataForApp");
                              if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                                 (iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,2),
                                 0 < iVar6)) {
                                dlt_user_log_write_string(&local_16cc,"CONF >> ");
                                dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                                dlt_user_log_write_finish(&local_16cc);
                              }
                              local_1d00 = 0;
                              goto LAB_000268b8;
                            }
                            snprintf(local_17cc,0x100,"%s/%s",acStack_19cc,"shared_public");
                            iVar6 = FUN_000144bc(local_17cc,0);
                            if (iVar6 < 0) {
                              iVar6 = FUN_00014f94(local_17cc,"/Data/mnt-wt/shared/public");
                              if (iVar6 < 0) {
                                snprintf((char *)&DAT_0003ed8c,0x200,
                                         "%s - persadmin_create_symbolic_link(<%s>, <%s>) %s",
                                         "pas_conf_configureDataForApp",local_17cc,
                                         "/Data/mnt-wt/shared/public","FAILED");
                                if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02'))
                                goto LAB_000284a0;
                                uVar9 = 2;
                                local_1cfc = (void *)0x0;
                                local_1d00 = 0;
                              }
                              else {
                                snprintf((char *)&DAT_0003ed8c,0x200,
                                         "%s - persadmin_create_symbolic_link(<%s>, <%s>) %s",
                                         "pas_conf_configureDataForApp",local_17cc,
                                         "/Data/mnt-wt/shared/public","OK");
                                if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) {
                                  local_1d00 = 1;
                                  goto LAB_000265d4;
                                }
                                uVar9 = 6;
                                local_1d00 = 1;
                              }
                              iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,uVar9);
                              if (0 < iVar6) {
                                dlt_user_log_write_string(&local_16cc,"CONF >> ");
                                dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                                dlt_user_log_write_finish(&local_16cc);
                              }
                            }
                            else {
                              local_1d00 = 1;
                            }
LAB_000265d4:
                            if (local_1cfc == (void *)0x0) goto LAB_000268b8;
                            puVar2 = (undefined1 *)FUN_00022cc0(&local_eb4);
                            if (-1 < (int)puVar2) {
                              snprintf((char *)&DAT_0003ed8c,0x200,
                                       "%s - pas_conf_configureDataForInstallFolder returned %d",
                                       "pas_conf_configureDataForApp",(int)puVar2);
                              if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                                 (iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,6),
                                 0 < iVar6)) {
                                dlt_user_log_write_string(&local_16cc,"CONF >> ");
                                dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                                dlt_user_log_write_finish(&local_16cc);
                              }
                              iVar6 = FUN_00021cb4();
                              if (iVar6 == 0) {
                                local_1d00 = 1;
                                puVar19 = &DAT_ffec0001;
                              }
                              else {
                                if (local_1acc == '\x01') {
                                  puVar12 = auStack_1ac8;
                                  uVar14 = 1;
                                }
                                else if (local_1aca == '\x01') {
                                  puVar12 = auStack_1a88;
                                  uVar14 = 0;
                                }
                                else {
                                  puVar12 = &DAT_00033b60;
                                  uVar14 = 0;
                                }
                                if (local_1acb == '\x01') {
                                  pcVar13 = acStack_1aa8;
                                  uVar9 = 1;
                                }
                                else if (local_1ac9 == '\x01') {
                                  pcVar13 = acStack_1a68;
                                  uVar9 = 0;
                                }
                                else {
                                  pcVar13 = "persistency";
                                  uVar9 = 0;
                                }
                                puVar19 = (undefined1 *)
                                          FUN_00021d24(acStack_19cc,puVar12,pcVar13,uVar14,uVar9);
                                local_1d00 = ~(uint)puVar19 >> 0x1f;
                              }
                              goto LAB_00026640;
                            }
                            snprintf((char *)&DAT_0003ed8c,0x200,
                                     "%s - pas_conf_configureDataForInstallFolder FAILED err=%d",
                                     "pas_conf_configureDataForApp",(int)puVar2);
                            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                               (iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_16cc,2),
                               0 < iVar6)) {
                              dlt_user_log_write_string(&local_16cc,"CONF >> ");
                              dlt_user_log_write_string(&local_16cc,&DAT_0003ed8c);
                              dlt_user_log_write_finish(&local_16cc);
                            }
                            iVar6 = FUN_00021ac8(&local_eb4);
                            puVar19 = puVar2;
                            if (iVar6 != 0) goto LAB_0002665c;
LAB_0002717c:
                            bVar25 = false;
                          }
                          snprintf((char *)&DAT_0003ed8c,0x200,
                                   "%s - pas_conf_configureDataForApp(%s) returned %d",
                                   "pas_conf_configureDataForApplications",pcVar18,(int)puVar2);
                          if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                             (iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4),
                             0 < iVar6)) {
                            dlt_user_log_write_string(&local_eb4,"CONF >> ");
                            dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                            dlt_user_log_write_finish(&local_eb4);
                          }
                          if (bVar25) {
                            bVar25 = true;
                            goto LAB_00026434;
                          }
                          if (local_1ccc[0] != 3) {
                            bVar25 = false;
                            goto LAB_00026434;
                          }
                          snprintf((char *)&DAT_0003ed8c,0x200,
                                   "%s - pas_conf_configureDataForApp(%s) UpdateAll FAILED. Try to recover with NewInstall..."
                                   ,"pas_conf_configureDataForApplications",pcVar18);
                          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x03')) {
                            bVar23 = true;
                            bVar25 = true;
                          }
                          else {
                            iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,3);
                            if (0 < iVar6) {
                              dlt_user_log_write_string(&local_eb4,"CONF >> ");
                              dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                              dlt_user_log_write_finish(&local_eb4);
                            }
                            bVar25 = true;
                            bVar23 = true;
                          }
                        }
                        else {
                          iVar6 = FUN_00010908(iVar1,pcVar18,local_1ccc);
                          if (-1 < iVar6) {
                            if (local_1ccc[0] != 2) goto LAB_000264bc;
                            snprintf((char *)&DAT_0003ed8c,0x200,
                                     "%s - No configuration needed for app <<%s>>",
                                     "pas_conf_configureDataForApplications",pcVar18);
                            if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                               (iVar6 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4),
                               0 < iVar6)) {
                              dlt_user_log_write_string(&local_eb4,"CONF >> ");
                              dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                              dlt_user_log_write_finish(&local_eb4);
                            }
                          }
                          bVar25 = true;
LAB_00026434:
                          sVar5 = strlen(pcVar18);
                          iVar3 = iVar3 + sVar5 + 1;
                        }
                        bVar16 = bVar25;
                        if ((int)sVar4 <= iVar3) {
                          bVar16 = false;
                        }
                      } while (bVar16);
                    }
                  }
                  if (local_1d0c != (void *)0x0) {
                    free(local_1d0c);
                  }
                  if (-1 < iVar1) {
                    FUN_0001011c(iVar1);
                  }
                  if (-1 < local_1d04) {
                    FUN_0001011c();
                  }
                  if (bVar25) {
                    param4 = param4 + local_1d10;
                    snprintf((char *)&DAT_0003ed8c,0x200,
                             "%s - %d resources installed for applications",
                             "persadmin_resource_config_add",local_1d10);
                    local_1d18 = 1;
                    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                       (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4), 0 < iVar1)) {
                      dlt_user_log_write_string(&local_eb4,"CONF >> ");
                      dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
                      dlt_user_log_write_finish(&local_eb4);
                    }
                  }
                  else {
                    local_1d18 = 0;
                  }
                  goto LAB_00025b1c;
                }
              }
              local_1d18 = 0;
              goto LAB_00025b1c;
            }
          }
        }
      }
      snprintf((char *)&DAT_0003ed8c,0x200,"%s - pas_conf_unarchiveResourceFile(%s) FAILED",
               "persadmin_resource_config_add",param_1);
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2), 0 < iVar1)) {
        dlt_user_log_write_string(&local_eb4,"CONF >> ");
        dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
        dlt_user_log_write_finish(&local_eb4);
      }
    }
    else {
LAB_00025a68:
      DAT_0003ed90._2_1_ = 0;
      DAT_0003ed8c._0_1_ = 'F';
      DAT_0003ed8c._1_1_ = 'a';
      DAT_0003ed8c._2_1_ = 'i';
      DAT_0003ed8c._3_1_ = 'l';
      DAT_0003ed90._0_2_ = 0x6465;
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,2), 0 < iVar1)) {
        dlt_user_log_write_string(&local_eb4,"CONF >> ");
        dlt_user_log_write_string(&local_eb4,"pas_conf_makeSureTheMinimalStructureIsSet");
        dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
        dlt_user_log_write_finish(&local_eb4);
      }
    }
  }
  param4 = (undefined1 *)0x0;
  local_1d18 = 0;
LAB_00025b1c:
  iVar1 = FUN_000144bc("/tmp/PAS/cfg/",1);
  if (-1 < iVar1) {
    iVar1 = FUN_00014bb0("/tmp/PAS/cfg/");
    if (iVar1 < 0) {
      local_1d18 = 0;
    }
    snprintf((char *)&DAT_0003ed8c,0x200,"%s - persadmin_delete_folder(%s) returned <%d>",
             "persadmin_resource_config_add","/tmp/PAS/cfg/",iVar1);
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4), 0 < iVar1)) {
      dlt_user_log_write_string(&local_eb4,"CONF >> ");
      dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
      dlt_user_log_write_finish(&local_eb4);
    }
  }
  snprintf((char *)&DAT_0003ed8c,0x200,"%s - result=%d bEverythingOK=%d",
           "persadmin_resource_config_add",(int)param4,local_1d18);
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,&local_eb4,4), 0 < iVar1)) {
    dlt_user_log_write_string(&local_eb4,"CONF >> ");
    dlt_user_log_write_string(&local_eb4,&DAT_0003ed8c);
    dlt_user_log_write_finish(&local_eb4);
  }
  puVar2 = &DAT_ffec0001;
  if (local_1d18 != 0) {
    puVar2 = param4;
  }
  return puVar2;
}



//==== FUN_00028b84 @ 00028b84 size=760

undefined4 FUN_00028b84(void)

{
  int iVar1;
  undefined4 uVar2;
  int *piVar3;
  char *pcVar4;
  int local_8a0;
  char local_89c [12];
  char acStack_890 [16];
  stat sStack_880;
  undefined1 auStack_828 [2076];
  
  local_8a0 = 0;
  iVar1 = __xstat(3,"/tmp/pers_admin_svc.pid",&sStack_880);
  if (iVar1 == -1) {
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_828,"Failed to open PAS PID file. Process is not running already. Error :")
      ;
      piVar3 = __errno_location();
      pcVar4 = strerror(*piVar3);
      dlt_user_log_write_string(auStack_828,pcVar4);
      dlt_user_log_write_finish(auStack_828);
    }
LAB_00028cb4:
    uVar2 = 0;
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"Found PAS PID file");
      dlt_user_log_write_string(auStack_828,"/tmp/pers_admin_svc.pid");
      dlt_user_log_write_finish(auStack_828);
    }
    iVar1 = open("/tmp/pers_admin_svc.pid",0);
    if (iVar1 == -1) {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"Failed to open file");
        dlt_user_log_write_string(auStack_828,"/tmp/pers_admin_svc.pid");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      memset(local_89c,0,10);
      read(iVar1,local_89c,9);
      close(iVar1);
      if (local_89c[0] != '\0') {
        sscanf(local_89c,"%d",&local_8a0);
        snprintf(acStack_890,0x10,"%s/%d","/proc",local_8a0);
        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_828,"Checking status for process");
          dlt_user_log_write_string(auStack_828,acStack_890);
          dlt_user_log_write_finish(auStack_828);
        }
        iVar1 = __xstat(3,acStack_890,&sStack_880);
        if (iVar1 == -1) {
          if (DAT_00040268 == (char *)0x0) {
            return 0;
          }
          if (('\x03' < *DAT_00040268) &&
             (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
            dlt_user_log_write_string(auStack_828,"File \'");
            dlt_user_log_write_string(auStack_828,acStack_890);
            dlt_user_log_write_string(auStack_828,"\' exists, but process with PID:");
            dlt_user_log_write_string(auStack_828,local_89c);
            dlt_user_log_write_string(auStack_828," is not running.");
            dlt_user_log_write_finish(auStack_828);
          }
          goto LAB_00028cb4;
        }
      }
    }
    uVar2 = 1;
  }
  return uVar2;
}



//==== FUN_00028e7c @ 00028e7c size=1032

undefined4 FUN_00028e7c(undefined4 param_1,uint param_2)

{
  char cVar1;
  int iVar2;
  int *piVar3;
  char *pcVar4;
  undefined4 uVar5;
  undefined1 auStack_838 [2076];
  
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_838,"Received NSM LifecycleRequest :");
    dlt_user_log_write_uint(auStack_838,param_2);
    dlt_user_log_write_string(auStack_838,"requestID :");
    dlt_user_log_write_uint(auStack_838,param_1);
    dlt_user_log_write_finish(auStack_838);
  }
  iVar2 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003f518);
  cVar1 = DAT_0003f530;
  if (iVar2 == 0) {
    pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003f518);
    if (cVar1 == '\x01') {
      pthread_join(DAT_0003f534,(void **)0x0);
    }
    iVar2 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003f518);
    if (iVar2 == 0) {
      if ((param_2 & 3) != 0) {
        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_838,"Shutdown notification received.");
          dlt_user_log_write_finish(auStack_838);
        }
        if (DAT_0003f538 == '\0') {
          if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_838,"No active operations to complete.");
            dlt_user_log_write_finish(auStack_838);
          }
          uVar5 = 1;
        }
        else {
          DAT_0003f530 = '\x01';
          DAT_0003f53c = param_1;
          iVar2 = pthread_create(&DAT_0003f534,(pthread_attr_t *)0x0,FUN_00029b2c,(void *)0x0);
          if (iVar2 == 0) {
            uVar5 = 7;
          }
          else {
            if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
               (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
              dlt_user_log_write_string
                        (auStack_838,"Failed to create shutdown confirmation thread.");
              dlt_user_log_write_finish(auStack_838);
            }
            uVar5 = 2;
          }
        }
        DAT_0003f540 = 1;
        return uVar5;
      }
      if (-1 < (int)param_2) {
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_838,"Invalid NSM notification received.");
          dlt_user_log_write_finish(auStack_838);
        }
        return 2;
      }
      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_838,"Shutdown cancelled notification received.");
        dlt_user_log_write_finish(auStack_838);
      }
      DAT_0003f540 = 0;
    }
    else {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_838,"PAS >>");
        dlt_user_log_write_string(auStack_838,"Failed to lock the shutdown mutex. Error :");
        piVar3 = __errno_location();
        pcVar4 = strerror(*piVar3);
        dlt_user_log_write_string(auStack_838,pcVar4);
        dlt_user_log_write_finish(auStack_838);
      }
      pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003f518);
    }
  }
  else if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
          (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_838,"PAS >>");
    dlt_user_log_write_string(auStack_838,"Failed to lock the shutdown mutex. Error :");
    piVar3 = __errno_location();
    pcVar4 = strerror(*piVar3);
    dlt_user_log_write_string(auStack_838,pcVar4);
    dlt_user_log_write_finish(auStack_838);
  }
  return 0;
}



//==== FUN_0002930c @ 0002930c size=2076

undefined4 FUN_0002930c(void)

{
  bool bVar1;
  int iVar2;
  __pid_t param3;
  size_t __n;
  char *pcVar3;
  undefined4 uVar4;
  pthread_t local_8c0;
  _union_1051 local_8bc [35];
  char acStack_830 [2072];
  
  dlt_check_library_version(&DAT_000346d0,"11");
  dlt_register_app(&DAT_000346d4,"Persistence Administration Service");
  dlt_register_context(&DAT_00040260,&DAT_00034700,"Persistence Administration Service Context");
  if ((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) {
    iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(acStack_830,"PersistenceAdminService version 1.0.11");
      dlt_user_log_write_string(acStack_830," starting...");
      dlt_user_log_write_finish(acStack_830);
    }
  }
  memset(local_8bc,0,0x8c);
  local_8bc[0].sa_handler = (__sighandler_t)&DAT_00029284;
  sigaction(0xf,(sigaction *)local_8bc,(sigaction *)0x0);
  DAT_0003e638 = open("/tmp/pers_admin_svc.pid",0x42,0x1a0);
  if (DAT_0003e638 == -1) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,2), 0 < iVar2)) {
      pcVar3 = "Failed to create PID file:";
LAB_0002966c:
      dlt_user_log_write_string(acStack_830,pcVar3);
      dlt_user_log_write_string(acStack_830,"/tmp/pers_admin_svc.pid");
      dlt_user_log_write_finish(acStack_830);
    }
LAB_00029688:
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,2), 0 < iVar2)) {
      dlt_user_log_write_string(acStack_830,"Failed to lock the PID file.");
      dlt_user_log_write_finish(acStack_830);
    }
    bVar1 = false;
LAB_00029498:
    uVar4 = 1;
  }
  else {
    iVar2 = lockf(DAT_0003e638,2,0);
    if (iVar2 == -1) {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,2), 0 < iVar2)) {
        pcVar3 = "Failed to lock PID file:";
        goto LAB_0002966c;
      }
      goto LAB_00029688;
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,4), 0 < iVar2)) {
      dlt_user_log_write_string(acStack_830,"Locked PID file:");
      dlt_user_log_write_string(acStack_830,"/tmp/pers_admin_svc.pid");
      dlt_user_log_write_finish(acStack_830);
    }
    param3 = getpid();
    snprintf(acStack_830,10,"%d",param3);
    __n = strlen(acStack_830);
    write(DAT_0003e638,acStack_830,__n);
    iVar2 = pthread_cond_init((pthread_cond_t *)&DAT_0003f548,(pthread_condattr_t *)0x0);
    if (iVar2 != 0) {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,2), 0 < iVar2)) {
        dlt_user_log_write_string(acStack_830,"Failed to init shutdown sync. obj. (cond)");
        dlt_user_log_write_finish(acStack_830);
      }
      bVar1 = true;
      goto LAB_00029498;
    }
    iVar2 = FUN_00018d88();
    if (iVar2 == 0) {
      iVar2 = persIpcRegisterShutdownClient(3,1000,FUN_00028e7c);
      if (iVar2 == 1) {
        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,4), 0 < iVar2)) {
          dlt_user_log_write_string
                    (acStack_830,"Successfully registered to NSM as shutdown client.");
          dlt_user_log_write_finish(acStack_830);
        }
        iVar2 = pthread_create(&local_8c0,(pthread_attr_t *)0x0,FUN_00029f5c,(void *)0x0);
        if (iVar2 == 0) {
          FUN_00012c0c();
          DAT_0003e63c = 0;
          pthread_join(local_8c0,(void **)0x0);
        }
        else if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,2), 0 < iVar2)) {
          dlt_user_log_write_string(acStack_830,"Failed to create AccessLib thread.");
          dlt_user_log_write_finish(acStack_830);
        }
        iVar2 = persIpcUnRegisterShutdownClient(3);
        if (iVar2 == 1) {
          if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
             (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,4), 0 < iVar2)) {
            dlt_user_log_write_string(acStack_830,"Un-registered from NSM as shutdown client.");
            dlt_user_log_write_finish(acStack_830);
          }
        }
        else if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
                (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,3), 0 < iVar2)) {
          dlt_user_log_write_string(acStack_830,"Failed to unregister to NSM as shutdown client.");
          dlt_user_log_write_finish(acStack_830);
        }
        uVar4 = 0;
      }
      else {
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,2), 0 < iVar2)) {
          dlt_user_log_write_string(acStack_830,"Failed to register to NSM as shutdown client.");
          dlt_user_log_write_finish(acStack_830);
        }
        uVar4 = 1;
      }
      iVar2 = FUN_00018e78();
      if (((iVar2 != 0) && (DAT_00040268 != (char *)0x0)) &&
         (('\x02' < *DAT_00040268 &&
          (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,3), 0 < iVar2)))) {
        dlt_user_log_write_string(acStack_830,"Failed to de-init PAS IPC component.");
        dlt_user_log_write_finish(acStack_830);
      }
    }
    else {
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,2), 0 < iVar2)) {
        dlt_user_log_write_string(acStack_830,"Failed to init PAS IPC component.");
        dlt_user_log_write_finish(acStack_830);
      }
      uVar4 = 1;
    }
    bVar1 = true;
    pthread_cond_destroy((pthread_cond_t *)&DAT_0003f548);
  }
  if (bVar1) {
    if (DAT_0003e638 != -1) {
      iVar2 = lockf(DAT_0003e638,0,0);
      if (iVar2 == -1) {
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,2), 0 < iVar2)) {
          pcVar3 = "Failed to unlock PID file:";
          goto LAB_000298dc;
        }
      }
      else if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
              (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,4), 0 < iVar2)) {
        pcVar3 = "Unlocked PID file:";
LAB_000298dc:
        dlt_user_log_write_string(acStack_830,pcVar3);
        dlt_user_log_write_string(acStack_830,"/tmp/pers_admin_svc.pid");
        dlt_user_log_write_finish(acStack_830);
      }
    }
    iVar2 = close(DAT_0003e638);
    if (((iVar2 == -1) && (DAT_00040268 != (char *)0x0)) &&
       (('\x01' < *DAT_00040268 &&
        (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,2), 0 < iVar2)))) {
      dlt_user_log_write_string(acStack_830,"Failed to close PID file:");
      dlt_user_log_write_string(acStack_830,"/tmp/pers_admin_svc.pid");
      dlt_user_log_write_finish(acStack_830);
    }
    DAT_0003e638 = -1;
    iVar2 = remove("/tmp/pers_admin_svc.pid");
    if (iVar2 != -1) goto LAB_00029528;
    if (DAT_00040268 == (char *)0x0) goto LAB_00029540;
    if ('\x01' < *DAT_00040268) {
      iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(acStack_830,"Failed to remove PID file:");
        dlt_user_log_write_string(acStack_830,"/tmp/pers_admin_svc.pid");
        dlt_user_log_write_finish(acStack_830);
      }
      goto LAB_00029528;
    }
  }
  else {
LAB_00029528:
    if (DAT_00040268 == (char *)0x0) goto LAB_00029540;
  }
  if (('\x03' < *DAT_00040268) &&
     (iVar2 = dlt_user_log_write_start(&DAT_00040260,acStack_830,4), 0 < iVar2)) {
    dlt_user_log_write_string(acStack_830,"PersistenceAdminService");
    dlt_user_log_write_string(acStack_830," stopped.");
    dlt_user_log_write_finish(acStack_830);
  }
LAB_00029540:
  dlt_unregister_context(&DAT_00040260);
  dlt_unregister_app();
  return uVar4;
}



//==== FUN_00029b2c @ 00029b2c size=512

undefined4 FUN_00029b2c(void)

{
  int iVar1;
  int *piVar2;
  char *pcVar3;
  int iVar4;
  undefined1 auStack_828 [2076];
  
  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003f518);
  if (iVar1 != 0) {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"PAS >>");
      dlt_user_log_write_string(auStack_828,"Failed to lock the shutdown mutex. Error :");
      piVar2 = __errno_location();
      pcVar3 = strerror(*piVar2);
      dlt_user_log_write_string(auStack_828,pcVar3);
      dlt_user_log_write_finish(auStack_828);
    }
    return 0;
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"Waiting for active operations to complete...");
    dlt_user_log_write_finish(auStack_828);
  }
  while (DAT_0003f538 == '\x01') {
    pthread_cond_wait((pthread_cond_t *)&DAT_0003f548,(pthread_mutex_t *)&DAT_0003f518);
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"Completed all running operations before shutdown.");
    dlt_user_log_write_finish(auStack_828);
  }
  iVar1 = persIpcLifecycleRequestComplete(DAT_0003f53c,1);
  if (((iVar1 != 1) && (DAT_00040268 != (char *)0x0)) &&
     (('\x01' < *DAT_00040268 &&
      (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar4)))) {
    dlt_user_log_write_string(auStack_828,"Failed to confirm LifecycleRequest. Error :");
    dlt_user_log_write_int(auStack_828,iVar1);
    dlt_user_log_write_finish(auStack_828);
  }
  pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003f518);
  return 0;
}



//==== FUN_00029d30 @ 00029d30 size=256

undefined4 FUN_00029d30(int param_1)

{
  int iVar1;
  undefined1 auStack_828 [2076];
  
  if (param_1 != 0) {
    if (DAT_00040268 == (char *)0x0) {
      return 0xffecfff6;
    }
    if (*DAT_00040268 < '\x02') {
      return 0xffecfff6;
    }
    iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"PAS >>");
      dlt_user_log_write_string(auStack_828,"persadmin_resource_config_change_properties(");
      dlt_user_log_write_string(auStack_828,param_1);
      dlt_user_log_write_string(auStack_828,")");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"PAS >>");
    dlt_user_log_write_string
              (auStack_828,"persadmin_resource_config_change_properties - NOT IMPLEMENTED");
    dlt_user_log_write_finish(auStack_828);
  }
  return 0xffecfff6;
}



//==== FUN_00029e30 @ 00029e30 size=300

undefined4 FUN_00029e30(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined1 auStack_830 [2072];
  
  if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
    iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"PAS >>");
      dlt_user_log_write_string(auStack_830,"persadmin_user_data_copy(");
      dlt_user_log_write_uint(auStack_830,param_1);
      dlt_user_log_write_uint(auStack_830,param_2);
      dlt_user_log_write_uint(auStack_830,param_3);
      dlt_user_log_write_uint(auStack_830,param_4);
      dlt_user_log_write_string(auStack_830,")");
      dlt_user_log_write_finish(auStack_830);
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"PAS >>");
      dlt_user_log_write_string(auStack_830,"persadmin_user_data_copy - NOT IMPLEMENTED");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return 0xffecfff6;
}



//==== FUN_00029f5c @ 00029f5c size=4032

undefined4 FUN_00029f5c(void)

{
  sem_t *__sem;
  int iVar1;
  mqd_t __mqdes;
  int iVar2;
  ssize_t sVar3;
  int iVar4;
  int *piVar5;
  char *pcVar6;
  __suseconds_t *p_Var7;
  undefined1 *puVar8;
  uint uVar9;
  bool bVar10;
  undefined1 *local_ae8;
  timeval local_ae4;
  fd_set local_adc;
  uint local_a5c;
  int local_a58;
  undefined4 local_a54;
  undefined1 auStack_a50 [256];
  undefined1 auStack_950 [256];
  undefined4 local_850;
  undefined4 local_84c;
  undefined4 local_848;
  undefined4 local_844;
  undefined4 uStack_840;
  undefined4 uStack_83c;
  undefined1 auStack_838 [2072];
  
  local_adc.fds_bits[1] = 1;
  local_a58 = 1;
  local_adc.fds_bits[2] = 0x224;
  local_a54 = 4;
  __sem = sem_open("/PersadminAccessLibSync",0xc0,0x1ff,1);
  DAT_0003f578 = __sem;
  if (__sem == (sem_t *)0x0) {
    piVar5 = __errno_location();
    if (*piVar5 == 0x11) {
      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_838,"PAS >>");
        dlt_user_log_write_string(auStack_838,"Semaphore");
        dlt_user_log_write_string(auStack_838,"/PersadminAccessLibSync");
        dlt_user_log_write_string(auStack_838,"already created.");
        dlt_user_log_write_finish(auStack_838);
      }
      goto LAB_00029fd0;
    }
    if (DAT_00040268 == (char *)0x0) {
      __sem = (sem_t *)0x0;
    }
    else if (*DAT_00040268 < '\x02') {
    }
    else {
      iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"PAS >>");
        dlt_user_log_write_string(auStack_838,"Failed to create semaphore");
        dlt_user_log_write_string(auStack_838,"/PersadminAccessLibSync");
        dlt_user_log_write_string(auStack_838,". Error :");
        pcVar6 = strerror(*piVar5);
        dlt_user_log_write_string(auStack_838,pcVar6);
        dlt_user_log_write_finish(auStack_838);
      }
      __sem = DAT_0003f578;
    }
    iVar1 = DAT_0003e640;
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"PAS >>");
      dlt_user_log_write_string(auStack_838,"Semaphore");
      dlt_user_log_write_string(auStack_838,"/PersadminAccessLibSync");
      dlt_user_log_write_string(auStack_838,"created successfully.");
      dlt_user_log_write_finish(auStack_838);
    }
LAB_00029fd0:
    iVar1 = mq_open("/PersadminAccessLibRequest",0xc2,0x1ff,&local_adc);
    DAT_0003e640 = iVar1;
    if (iVar1 != -1) {
      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_838,"PAS >>");
        dlt_user_log_write_string(auStack_838,"Request queue");
        dlt_user_log_write_string(auStack_838,"/PersadminAccessLibRequest");
        dlt_user_log_write_string(auStack_838,"created successfully.");
        dlt_user_log_write_finish(auStack_838);
      }
LAB_0002a07c:
      __mqdes = mq_open("/PersadminAccessLibResponse",0xc2,0x1ff,&local_a5c);
      DAT_0003e644 = __mqdes;
      if (__mqdes == -1) {
        piVar5 = __errno_location();
        if (*piVar5 == 0x11) {
          DAT_0003e644 = mq_open("/PersadminAccessLibResponse",2,0x1ff,&local_a5c);
          if (DAT_0003e644 != -1) {
            if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
               (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar1)) {
              dlt_user_log_write_string(auStack_838,"PAS >>");
              dlt_user_log_write_string(auStack_838,"Response queue");
              dlt_user_log_write_string(auStack_838,"/PersadminAccessLibResponse");
              dlt_user_log_write_string(auStack_838,"opened successfully.");
              dlt_user_log_write_finish(auStack_838);
            }
            goto LAB_0002a0cc;
          }
          iVar1 = *piVar5;
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) {
            __sem = DAT_0003f578;
            iVar1 = DAT_0003e640;
            __mqdes = DAT_0003e644;
            goto LAB_0002a5a4;
          }
          iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2);
          if (0 < iVar4) {
            dlt_user_log_write_string(auStack_838,"PAS >>");
            dlt_user_log_write_string(auStack_838,"Failed to open response queue");
            dlt_user_log_write_string(auStack_838,"/PersadminAccessLibResponse");
            dlt_user_log_write_string(auStack_838,". Error :");
            goto LAB_0002a858;
          }
        }
        else {
          if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) {
            __sem = DAT_0003f578;
            iVar1 = DAT_0003e640;
            goto LAB_0002a5a4;
          }
          iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"PAS >>");
            dlt_user_log_write_string(auStack_838,"Failed to create response queue");
            dlt_user_log_write_string(auStack_838,"/PersadminAccessLibResponse");
            dlt_user_log_write_string(auStack_838,". Error :");
            iVar1 = *piVar5;
LAB_0002a858:
            pcVar6 = strerror(iVar1);
            dlt_user_log_write_string(auStack_838,pcVar6);
            dlt_user_log_write_finish(auStack_838);
          }
        }
        __sem = DAT_0003f578;
        iVar1 = DAT_0003e640;
        __mqdes = DAT_0003e644;
      }
      else {
        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_838,"PAS >>");
          dlt_user_log_write_string(auStack_838,"Response queue");
          dlt_user_log_write_string(auStack_838,"/PersadminAccessLibResponse");
          dlt_user_log_write_string(auStack_838,"created successfully.");
          dlt_user_log_write_finish(auStack_838);
        }
LAB_0002a0cc:
        while (iVar1 = DAT_0003e640, DAT_0003e63c == '\x01') {
          p_Var7 = &local_ae4.tv_usec;
          local_ae4.tv_sec = 0;
          local_ae4.tv_usec = 50000;
          do {
            p_Var7 = p_Var7 + 1;
            *p_Var7 = 0;
          } while (p_Var7 != local_adc.fds_bits + 0x1f);
          iVar4 = DAT_0003e640 + 0x1f;
          if (-1 < DAT_0003e640) {
            iVar4 = DAT_0003e640;
          }
          iVar4 = iVar4 >> 5;
          uVar9 = DAT_0003e640 % 0x20;
          local_adc.fds_bits[iVar4] = local_adc.fds_bits[iVar4] | 1 << (uVar9 & 0xff);
          iVar2 = select(DAT_0003e640 + 1,&local_adc,(fd_set *)0x0,(fd_set *)0x0,&local_ae4);
          if (iVar2 < 1) goto LAB_0002a204;
          if ((local_adc.fds_bits[iVar4] >> (uVar9 & 0xff) & 1U) == 0) {
            if (DAT_00040268 == (char *)0x0) goto LAB_0002a1f8;
            if ('\x01' < *DAT_00040268) {
              iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2);
              if (0 < iVar1) {
                dlt_user_log_write_string(auStack_838,"ERROR - FD_ISSET");
                dlt_user_log_write_finish(auStack_838);
              }
              goto joined_r0x0002a2fc;
            }
            goto LAB_0002a198;
          }
          sVar3 = mq_receive(iVar1,(char *)&local_a5c,0x224,(uint *)0x0);
          if (sVar3 < 0) {
            if (DAT_00040268 == (char *)0x0) goto LAB_0002a1f8;
            if (*DAT_00040268 < '\x02') goto LAB_0002a198;
            iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2);
            if (iVar1 < 1) goto joined_r0x0002a2fc;
            pcVar6 = "mq_receive() call failed with error :";
            goto LAB_0002a28c;
          }
          if (sVar3 != 0) {
            if (sVar3 == 0x224) {
              bVar10 = 7 < local_a5c;
              if (local_a5c != 8) {
                bVar10 = local_a5c != 0;
              }
              if ((bVar10 && (local_a5c != 8 && local_a5c != 1)) || (local_a58 != 2)) {
                iVar1 = FUN_00018fa8(0);
              }
              else {
                iVar1 = FUN_00018fa8(auStack_950);
              }
              if (iVar1 == 0) {
                if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                   (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar1)) {
                  dlt_user_log_write_string(auStack_838,"PAS >>");
                  dlt_user_log_write_string(auStack_838,"Synchronizing content...");
                  dlt_user_log_write_finish(auStack_838);
                }
                sync();
                if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
                   (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar1)) {
                  dlt_user_log_write_string(auStack_838,"PAS >>");
                  dlt_user_log_write_string(auStack_838,"Synchronizing finished.");
                  dlt_user_log_write_finish(auStack_838);
                }
                iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003f518);
                if (iVar1 == 0) {
                  if (DAT_0003f540 == '\x01') {
                    if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
                       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,3), 0 < iVar1)) {
                      dlt_user_log_write_string
                                (auStack_838,"Cannot process request. Shutdown is in progress...");
                      dlt_user_log_write_finish(auStack_838);
                    }
                    pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003f518);
                    goto LAB_0002a678;
                  }
                  DAT_0003f538 = 1;
                  pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003f518);
                  switch(local_a5c) {
                  case 0:
                    bVar10 = true;
                    puVar8 = (undefined1 *)
                             FUN_0000bd08(local_a58,auStack_a50,auStack_950,local_850,local_84c);
                    break;
                  case 1:
                    bVar10 = true;
                    puVar8 = (undefined1 *)
                             FUN_0001c2cc(local_a58,auStack_a50,auStack_950,local_850,local_84c);
                    break;
                  case 2:
                    puVar8 = (undefined1 *)FUN_0001251c(local_a58,auStack_a50);
                    bVar10 = true;
                    break;
                  case 3:
                    puVar8 = (undefined1 *)FUN_000126e0(local_a58,auStack_a50);
                    bVar10 = true;
                    break;
                  case 4:
                    bVar10 = true;
                    puVar8 = (undefined1 *)FUN_000258d0(auStack_a50);
                    break;
                  case 5:
                    bVar10 = true;
                    puVar8 = (undefined1 *)FUN_00029d30(auStack_a50);
                    break;
                  case 6:
                    bVar10 = true;
                    puVar8 = (undefined1 *)FUN_00029e30(local_848,local_844,uStack_840,uStack_83c);
                    break;
                  case 7:
                    bVar10 = true;
                    puVar8 = (undefined1 *)FUN_0002b5e0(local_850,local_84c);
                    break;
                  case 8:
                    bVar10 = true;
                    puVar8 = (undefined1 *)
                             FUN_0001fe30(local_a58,local_a54,auStack_950,local_850,local_84c);
                    break;
                  case 9:
                    puVar8 = (undefined1 *)FUN_0002c960();
                    bVar10 = true;
                    break;
                  default:
                    puVar8 = (undefined1 *)0xffffffff;
                    bVar10 = false;
                  }
                  iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003f518);
                  if (iVar1 != 0) goto LAB_0002a600;
                  DAT_0003f538 = 0;
                  pthread_cond_broadcast((pthread_cond_t *)&DAT_0003f548);
                  pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003f518);
                  if (!bVar10) goto LAB_0002a678;
                }
                else {
LAB_0002a600:
                  if (DAT_00040268 != (char *)0x0) {
                    if (('\x01' < *DAT_00040268) &&
                       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar1)) {
                      dlt_user_log_write_string(auStack_838,"PAS >>");
                      dlt_user_log_write_string
                                (auStack_838,"Failed to lock the shutdown mutex. Error :");
                      piVar5 = __errno_location();
                      pcVar6 = strerror(*piVar5);
                      dlt_user_log_write_string(auStack_838,pcVar6);
                      dlt_user_log_write_finish(auStack_838);
                    }
LAB_0002a678:
                    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar1)) {
                      dlt_user_log_write_string(auStack_838,"PAS >>");
                      dlt_user_log_write_string(auStack_838,"persadmin_ProcessRequest call failed.")
                      ;
                      dlt_user_log_write_finish(auStack_838);
                    }
                  }
                  puVar8 = &DAT_ffec0001;
                }
                bVar10 = 7 < local_a5c;
                if (local_a5c != 8) {
                  bVar10 = local_a5c != 0;
                }
                if ((bVar10 && (local_a5c != 8 && local_a5c != 1)) || (local_a58 != 2)) {
                  FUN_000192d0(0);
                }
                else {
                  FUN_000192d0(auStack_950);
                }
              }
              else {
                if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                   (iVar4 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar4)) {
                  dlt_user_log_write_string(auStack_838,"PAS >>");
                  dlt_user_log_write_string
                            (auStack_838,
                             "persadmin_SendLockAndSyncRequestToPCL call failed. Error :");
                  dlt_user_log_write_int(auStack_838,iVar1);
                  dlt_user_log_write_finish(auStack_838);
                }
                puVar8 = &DAT_ffec0001;
              }
              local_ae8 = puVar8;
              iVar1 = mq_send(DAT_0003e644,(char *)&local_ae8,4,0);
              if (iVar1 == -1) {
                if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
                   (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar1)) {
                  dlt_user_log_write_string(auStack_838,"PAS >>");
                  dlt_user_log_write_string(auStack_838,"Failed to send response. Error :");
                  piVar5 = __errno_location();
                  pcVar6 = strerror(*piVar5);
                  dlt_user_log_write_string(auStack_838,pcVar6);
                  dlt_user_log_write_finish(auStack_838);
                }
                goto LAB_0002a1f8;
              }
            }
            else if (((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) &&
                    (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,3), 0 < iVar1)) {
              dlt_user_log_write_string(auStack_838,"PAS >>");
              dlt_user_log_write_string(auStack_838,"Invalid request received. Returned");
              dlt_user_log_write_int(auStack_838,sVar3);
              dlt_user_log_write_string(auStack_838,"bytes. Expected");
              dlt_user_log_write_int(auStack_838,0x224);
              dlt_user_log_write_string(auStack_838,"bytes");
              dlt_user_log_write_finish(auStack_838);
            }
          }
        }
        __sem = DAT_0003f578;
        __mqdes = DAT_0003e644;
      }
      goto LAB_0002a5a4;
    }
    piVar5 = __errno_location();
    iVar4 = *piVar5;
    if (iVar4 == 0x11) {
      iVar1 = mq_open("/PersadminAccessLibRequest",2,0x1ff,&local_adc);
      DAT_0003e640 = iVar1;
      if (iVar1 != -1) {
        if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
           (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,4), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_838,"PAS >>");
          dlt_user_log_write_string(auStack_838,"Request queue");
          dlt_user_log_write_string(auStack_838,"/PersadminAccessLibRequest");
          dlt_user_log_write_string(auStack_838,"opened successfully.");
          dlt_user_log_write_finish(auStack_838);
        }
        goto LAB_0002a07c;
      }
      iVar4 = *piVar5;
      if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) goto LAB_0002aad4;
      iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"PAS >>");
        dlt_user_log_write_string(auStack_838,"Failed to open request queue");
        dlt_user_log_write_string(auStack_838,"/PersadminAccessLibRequest");
        dlt_user_log_write_string(auStack_838,". Error :");
        goto LAB_0002aa98;
      }
    }
    else {
      if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x02')) {
LAB_0002aad4:
        __sem = DAT_0003f578;
        goto LAB_0002a964;
      }
      iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"PAS >>");
        dlt_user_log_write_string(auStack_838,"Failed to open request queue");
        dlt_user_log_write_string(auStack_838,"/PersadminAccessLibRequest");
        dlt_user_log_write_string(auStack_838,". Error :");
LAB_0002aa98:
        pcVar6 = strerror(iVar4);
        dlt_user_log_write_string(auStack_838,pcVar6);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    __sem = DAT_0003f578;
    iVar1 = DAT_0003e640;
  }
LAB_0002a964:
  __mqdes = DAT_0003e644;
LAB_0002a5a4:
  if (__sem != (sem_t *)0x0) {
    sem_close(__sem);
    sem_unlink("/PersadminAccessLibSync");
  }
  if (iVar1 != -1) {
    mq_close(iVar1);
    mq_unlink("/PersadminAccessLibRequest");
  }
  if (__mqdes != -1) {
    mq_close(__mqdes);
    mq_unlink("/PersadminAccessLibResponse");
  }
  return 0;
LAB_0002a204:
  if (iVar2 == 0) goto LAB_0002a0cc;
  if (DAT_00040268 != (char *)0x0) {
    if ('\x01' < *DAT_00040268) {
      iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2);
      if (0 < iVar1) {
        pcVar6 = "select() call failed with error:";
LAB_0002a28c:
        dlt_user_log_write_string(auStack_838,pcVar6);
        piVar5 = __errno_location();
        pcVar6 = strerror(*piVar5);
        dlt_user_log_write_string(auStack_838,pcVar6);
        dlt_user_log_write_finish(auStack_838);
      }
joined_r0x0002a2fc:
      if (DAT_00040268 == (char *)0x0) goto LAB_0002a1f8;
    }
LAB_0002a198:
    if (('\x01' < *DAT_00040268) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_838,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_838,"PAS >>");
      dlt_user_log_write_string(auStack_838,"Failed waiting for access lib requests. Error :");
      dlt_user_log_write_int(auStack_838,0xffeb0001);
      dlt_user_log_write_finish(auStack_838);
    }
  }
LAB_0002a1f8:
  DAT_0003e63c = '\0';
  goto LAB_0002a0cc;
}



//==== FUN_0002af44 @ 0002af44 size=1676

int FUN_0002af44(char *param_1,int param_2,int param_3)

{
  int iVar1;
  int param4;
  int param4_00;
  int iVar2;
  undefined4 uVar3;
  char **ppcVar4;
  int param4_01;
  int iVar5;
  char *local_b58;
  int local_b54;
  char **local_b44;
  char acStack_b40 [252];
  char *pcStack_a44;
  char *local_a40;
  char *apcStack_a3c [63];
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  ppcVar4 = &pcStack_a44;
  local_a40 = "cached.itz";
  apcStack_a3c[0] = "wt.itz";
  iVar5 = 0;
  do {
    ppcVar4 = ppcVar4 + 1;
    snprintf(acStack_940,0x100,"%s%s",param_1,*ppcVar4);
    iVar1 = FUN_000144bc(acStack_940,0);
    if (-1 < iVar1) {
      iVar1 = FUN_00011bf0(1,acStack_940,param_2,param_3);
      iVar5 = iVar5 + iVar1;
      if (iVar1 < 0) {
        snprintf(&DAT_0003f580,0x200,": persadmin_delete_keys_by_filter(%s) failed err=%d",
                 acStack_940,iVar1);
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar5)) {
          dlt_user_log_write_string(auStack_840,"USRDEL >> ");
          dlt_user_log_write_string
                    (auStack_840,"persadmin_usrdel_priv_DeleteKeyTypeUserDataForFolder");
          dlt_user_log_write_string(auStack_840,&DAT_0003f580);
          dlt_user_log_write_finish(auStack_840);
        }
        snprintf(&DAT_0003f580,0x200,
                 ": persadmin_usrdel_priv_DeleteKeyTypeUserDataForFolder(<%s>, %d, %d) returned=%d",
                 param_1,param_2,param_3,iVar1);
        if (DAT_00040268 == (char *)0x0) {
          return iVar1;
        }
        if (*DAT_00040268 < '\x02') {
          return iVar1;
        }
        goto LAB_0002b4e0;
      }
    }
    iVar1 = iVar5;
    iVar5 = iVar1;
  } while (ppcVar4 != apcStack_a3c);
  snprintf(&DAT_0003f580,0x200,
           ": persadmin_usrdel_priv_DeleteKeyTypeUserDataForFolder(<%s>, %d, %d) returned=%d",
           param_1,param_2,param_3,iVar1);
  if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
LAB_0002b4e0:
    iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
    if (0 < iVar5) {
      dlt_user_log_write_string(auStack_840,"USRDEL >> ");
      dlt_user_log_write_string(auStack_840,"persadmin_usrdel_priv_DeleteUserDataForFolder");
      dlt_user_log_write_string(auStack_840,&DAT_0003f580);
      dlt_user_log_write_finish(auStack_840);
    }
    if (iVar1 < 0) {
      return iVar1;
    }
  }
  local_b58 = acStack_b40;
  iVar5 = 0;
  local_b44 = &local_a40;
  snprintf(local_b58,0x100,"%s%s",param_1,"user");
  snprintf((char *)&local_a40,0x100,"%s%s/%s",param_1,"uncontrolledData","user");
  local_b54 = 0;
  if (param_3 == -1) goto LAB_0002b1f8;
  do {
    if (param_2 == -1) {
      param4 = 0;
      param4_01 = 1;
      while( true ) {
        snprintf(acStack_940,0x100,"%s/%d/%s/%d/",local_b58,param4_01,"seat",param_3);
        param4_00 = FUN_00016328(acStack_940);
        param4_01 = param4_01 + 1;
        snprintf(&DAT_0003f580,0x200,": persadmin_delete_folder_content(%s) returned=%d",acStack_940
                 ,param4_00);
        param4 = param4 + param4_00;
        if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
          iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6);
          if (0 < iVar2) {
            dlt_user_log_write_string(auStack_840,"USRDEL >> ");
            dlt_user_log_write_string
                      (auStack_840,"persadmin_usrdel_priv_DeleteFileTypeUserDataForFolder_core");
            dlt_user_log_write_string(auStack_840,&DAT_0003f580);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar2 = iVar5;
        if (param4_00 < 0) break;
        if (param4_01 == 5) goto LAB_0002b118;
      }
      param4 = param4_00;
      goto LAB_0002b118;
    }
    snprintf(acStack_940,0x100,"%s/%d/%s/%d/",local_b58,param_2,"seat",param_3);
LAB_0002b0d4:
    param4 = FUN_00016328(acStack_940);
    snprintf(&DAT_0003f580,0x200,": persadmin_delete_folder_content(%s) returned=%d",acStack_940,
             param4);
    iVar2 = iVar5;
    if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
      iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"USRDEL >> ");
        dlt_user_log_write_string
                  (auStack_840,"persadmin_usrdel_priv_DeleteFileTypeUserDataForFolder_core");
        dlt_user_log_write_string(auStack_840,&DAT_0003f580);
        dlt_user_log_write_finish(auStack_840);
      }
    }
LAB_0002b118:
    snprintf(&DAT_0003f580,0x200,
             ": persadmin_usrdel_priv_DeleteFileTypeUserDataForFolder_core(<%s>, %d, %d) returned=%d"
             ,local_b58,param_2,param_3,param4);
    if (DAT_00040268 == (char *)0x0) {
LAB_0002b1c4:
      if (-1 < param4) goto LAB_0002b1cc;
LAB_0002b574:
      snprintf(&DAT_0003f580,0x200,
               ": persadmin_usrdel_priv_DeleteFileTypeUserDataForFolder(<%s>, %d, %d) returned=%d",
               param_1,param_2,param_3,param4);
      if (DAT_00040268 == (char *)0x0) {
        return param4;
      }
      if (*DAT_00040268 < '\x02') {
        return param4;
      }
LAB_0002b270:
      iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"USRDEL >> ");
        dlt_user_log_write_string(auStack_840,"persadmin_usrdel_priv_DeleteUserDataForFolder");
        dlt_user_log_write_string(auStack_840,&DAT_0003f580);
        dlt_user_log_write_finish(auStack_840);
      }
      if (param4 < 0) {
        return param4;
      }
LAB_0002b548:
      return iVar1 + param4;
    }
    if (param4 < 0) {
      if ('\x01' < *DAT_00040268) {
        uVar3 = 2;
        goto LAB_0002b178;
      }
      goto LAB_0002b574;
    }
    if ('\x05' < *DAT_00040268) {
      uVar3 = 6;
LAB_0002b178:
      iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar3);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"USRDEL >> ");
        dlt_user_log_write_string
                  (auStack_840,"persadmin_usrdel_priv_DeleteFileTypeUserDataForFolder");
        dlt_user_log_write_string(auStack_840,&DAT_0003f580);
        dlt_user_log_write_finish(auStack_840);
      }
      goto LAB_0002b1c4;
    }
LAB_0002b1cc:
    iVar5 = iVar2 + 4;
    param4 = local_b54 + param4;
    if (iVar5 == 8) {
      snprintf(&DAT_0003f580,0x200,
               ": persadmin_usrdel_priv_DeleteFileTypeUserDataForFolder(<%s>, %d, %d) returned=%d",
               param_1,param_2,param_3,param4);
      if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) goto LAB_0002b548;
      goto LAB_0002b270;
    }
    local_b58 = *(char **)(acStack_b40 + iVar2 + -4);
    local_b54 = param4;
  } while (param_3 != -1);
LAB_0002b1f8:
  if (param_2 == -1) {
    strcpy(acStack_940,local_b58);
  }
  else {
    snprintf(acStack_940,0x100,"%s/%d/",local_b58,param_2);
  }
  goto LAB_0002b0d4;
}



//==== FUN_0002b5e0 @ 0002b5e0 size=2440

undefined1 * FUN_0002b5e0(int param_1,int param_2)

{
  undefined1 *puVar1;
  int iVar2;
  size_t sVar3;
  void *pvVar4;
  size_t sVar5;
  int iVar6;
  undefined1 *puVar7;
  undefined4 uVar8;
  char *__s1;
  bool bVar9;
  undefined1 *puVar10;
  undefined1 *local_954;
  undefined1 *local_94c;
  char *local_948;
  char acStack_940 [256];
  undefined1 auStack_840 [2076];
  
  puVar1 = (undefined1 *)FUN_0002af44("/Data/mnt-wt/shared/public/",param_1,param_2);
  snprintf(&DAT_0003f580,0x200,
           ": persadmin_usrdel_priv_DeleteUserDataForFolder(%s, %d, %d) returned %d",
           "/Data/mnt-wt/shared/public/",param_1,param_2,(int)puVar1);
  if (((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) ||
     (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6), iVar2 < 1)) {
    if ((int)puVar1 < 0) goto LAB_0002b708;
LAB_0002b660:
    snprintf(&DAT_0003f580,0x200,
             ": persadmin_usrdel_priv_DeleteUserDataForPublic(%d, %d) returned %d",param_1,param_2,
             (int)puVar1);
    local_954 = puVar1;
    if ((DAT_00040268 == (char *)0x0) || (*DAT_00040268 < '\x06')) {
      puVar1 = &DAT_ffec0001;
    }
    else {
      bVar9 = true;
      uVar8 = 6;
      puVar1 = &DAT_ffec0001;
LAB_0002b754:
      iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar8);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"USRDEL >> ");
        dlt_user_log_write_string(auStack_840,"persadmin_usrdel_priv_DeleteUserDataForMountPath");
        dlt_user_log_write_string(auStack_840,&DAT_0003f580);
        dlt_user_log_write_finish(auStack_840);
      }
      if (!bVar9) goto LAB_0002bad0;
    }
    sVar3 = FUN_00015ef8("/Data/mnt-wt/shared/group",6,0);
    if ((int)sVar3 < 1) {
      if (sVar3 != 0) {
        puVar10 = &DAT_ffec0001;
        goto LAB_0002bb8c;
      }
      puVar1 = &DAT_ffec0001;
LAB_0002ba8c:
      snprintf(&DAT_0003f580,0x200,
               ": persadmin_usrdel_priv_DeleteUserDataForGroups(%d, %d) returned %d",param_1,param_2
               ,(int)puVar1);
      if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
        bVar9 = false;
LAB_0002b864:
        iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"USRDEL >> ");
          dlt_user_log_write_string(auStack_840,"persadmin_usrdel_priv_DeleteUserDataForMountPath");
          dlt_user_log_write_string(auStack_840,&DAT_0003f580);
          dlt_user_log_write_finish(auStack_840);
        }
        if (bVar9) goto LAB_0002b8b8;
      }
    }
    else {
      pvVar4 = malloc(sVar3);
      if (pvVar4 == (void *)0x0) {
        puVar10 = (undefined1 *)0xffecfffd;
LAB_0002bb8c:
        puVar1 = puVar10;
        goto LAB_0002ba8c;
      }
      sVar5 = FUN_00016100("/Data/mnt-wt/shared/group",pvVar4,sVar3,6,0);
      if (sVar3 == sVar5) {
        local_94c = &DAT_ffec0001;
        local_948 = (char *)0x1;
        iVar2 = 0;
        puVar10 = (undefined1 *)0x0;
        do {
          snprintf(acStack_940,0x100,"%s/%s/","/Data/mnt-wt/shared/group",
                   (char *)((int)pvVar4 + iVar2));
          puVar7 = (undefined1 *)FUN_0002af44(acStack_940,param_1,param_2);
          if ((int)puVar7 < 0) {
            snprintf(&DAT_0003f580,0x200,
                     ": persadmin_usrdel_priv_DeleteUserDataForFolder(%s, %d, %d) returned %d",
                     acStack_940,param_1,param_2,(int)puVar7);
            local_94c = puVar7;
            if (DAT_00040268 == (char *)0x0) {
              local_948 = DAT_00040268;
            }
            else if (*DAT_00040268 < '\x02') {
              local_948 = (char *)0x0;
            }
            else {
              iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
              if (0 < iVar6) {
                dlt_user_log_write_string(auStack_840,"USRDEL >> ");
                dlt_user_log_write_string
                          (auStack_840,"persadmin_usrdel_priv_DeleteUserDataForGroups");
                dlt_user_log_write_string(auStack_840,&DAT_0003f580);
                dlt_user_log_write_finish(auStack_840);
              }
              local_948 = (char *)0x0;
            }
          }
          else {
            snprintf(&DAT_0003f580,0x200,
                     ": persadmin_usrdel_priv_DeleteUserDataForFolder(%s, %d, %d) returned %d",
                     acStack_940,param_1,param_2,(int)puVar7);
            puVar10 = puVar10 + (int)puVar7;
            if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
               (iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6), 0 < iVar6)) {
              dlt_user_log_write_string(auStack_840,"USRDEL >> ");
              dlt_user_log_write_string(auStack_840,"persadmin_usrdel_priv_DeleteUserDataForGroups")
              ;
              dlt_user_log_write_string(auStack_840,&DAT_0003f580);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          sVar5 = strlen((char *)((int)pvVar4 + iVar2));
          iVar2 = iVar2 + 1 + sVar5;
        } while (iVar2 < (int)sVar3);
        if (local_948 == (char *)0x0) {
          puVar10 = local_94c;
        }
      }
      else {
        puVar10 = &DAT_ffec0001;
      }
      free(pvVar4);
      if ((int)puVar10 < 0) goto LAB_0002bb8c;
      snprintf(&DAT_0003f580,0x200,
               ": persadmin_usrdel_priv_DeleteUserDataForGroups(%d, %d) returned %d",param_1,param_2
               ,(int)puVar10);
      local_954 = local_954 + (int)puVar10;
      if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
        bVar9 = true;
        goto LAB_0002b864;
      }
LAB_0002b8b8:
      sVar3 = FUN_00015ef8("/Data/mnt-wt",6,0);
      if (0 < (int)sVar3) {
        pvVar4 = malloc(sVar3);
        if (pvVar4 == (void *)0x0) {
          puVar10 = (undefined1 *)0xffecfffd;
LAB_0002bb7c:
          puVar1 = puVar10;
          goto LAB_0002bb2c;
        }
        sVar5 = FUN_00016100("/Data/mnt-wt",pvVar4,sVar3,6,0);
        if (sVar3 == sVar5) {
          local_94c = &DAT_ffec0001;
          local_948 = (char *)0x1;
          iVar2 = 0;
          puVar10 = (undefined1 *)0x0;
          do {
            __s1 = (char *)((int)pvVar4 + iVar2);
            iVar6 = strcmp(__s1,"shared");
            if (iVar6 != 0) {
              snprintf(acStack_940,0x100,"%s/%s/","/Data/mnt-wt",__s1);
              puVar7 = (undefined1 *)FUN_0002af44(acStack_940,param_1,param_2);
              if ((int)puVar7 < 0) {
                snprintf(&DAT_0003f580,0x200,
                         ": persadmin_usrdel_priv_DeleteUserDataForFolder(%s, %d, %d) returned %d",
                         acStack_940,param_1,param_2,(int)puVar7);
                local_94c = puVar7;
                if (DAT_00040268 == (char *)0x0) {
                  local_948 = DAT_00040268;
                }
                else if (*DAT_00040268 < '\x02') {
                  local_948 = (char *)0x0;
                }
                else {
                  iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2);
                  if (0 < iVar6) {
                    dlt_user_log_write_string(auStack_840,"USRDEL >> ");
                    dlt_user_log_write_string
                              (auStack_840,"persadmin_usrdel_priv_DeleteUserDataForApplications");
                    dlt_user_log_write_string(auStack_840,&DAT_0003f580);
                    dlt_user_log_write_finish(auStack_840);
                  }
                  local_948 = (char *)0x0;
                }
              }
              else {
                puVar10 = puVar10 + (int)puVar7;
                snprintf(&DAT_0003f580,0x200,
                         ": persadmin_usrdel_priv_DeleteUserDataForFolder(%s, %d, %d) returned %d",
                         acStack_940,param_1,param_2,(int)puVar7);
                if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                   (iVar6 = dlt_user_log_write_start(&DAT_00040260,auStack_840,6), 0 < iVar6)) {
                  dlt_user_log_write_string(auStack_840,"USRDEL >> ");
                  dlt_user_log_write_string
                            (auStack_840,"persadmin_usrdel_priv_DeleteUserDataForApplications");
                  dlt_user_log_write_string(auStack_840,&DAT_0003f580);
                  dlt_user_log_write_finish(auStack_840);
                }
              }
            }
            sVar5 = strlen(__s1);
            iVar2 = iVar2 + 1 + sVar5;
          } while (iVar2 < (int)sVar3);
          if (local_948 == (char *)0x0) {
            puVar10 = local_94c;
          }
        }
        else {
          puVar10 = &DAT_ffec0001;
        }
        free(pvVar4);
        if ((int)puVar10 < 0) goto LAB_0002bb7c;
        snprintf(&DAT_0003f580,0x200,
                 ": persadmin_usrdel_priv_DeleteUserDataForApplications(%d, %d) returned %d",param_1
                 ,param_2,(int)puVar10);
        local_954 = local_954 + (int)puVar10;
        if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
          bVar9 = true;
          goto LAB_0002b974;
        }
LAB_0002b9c8:
        snprintf(&DAT_0003f580,0x200,
                 ": persadmin_usrdel_priv_DeleteUserDataForMountPath(%d, %d) returned %d",param_1,
                 param_2,(int)local_954);
        if (DAT_00040268 == (char *)0x0) {
          return local_954;
        }
        if (*DAT_00040268 < '\x06') {
          return local_954;
        }
        puVar1 = &DAT_ffec0001;
        bVar9 = true;
        uVar8 = 6;
        goto LAB_0002ba18;
      }
      if (sVar3 != 0) {
        puVar10 = &DAT_ffec0001;
        goto LAB_0002bb7c;
      }
      puVar1 = &DAT_ffec0001;
LAB_0002bb2c:
      snprintf(&DAT_0003f580,0x200,
               ": persadmin_usrdel_priv_DeleteUserDataForApplications(%d, %d) returned %d",param_1,
               param_2,(int)puVar1);
      if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
        bVar9 = false;
LAB_0002b974:
        iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_840,"USRDEL >> ");
          dlt_user_log_write_string(auStack_840,"persadmin_usrdel_priv_DeleteUserDataForMountPath");
          dlt_user_log_write_string(auStack_840,&DAT_0003f580);
          dlt_user_log_write_finish(auStack_840);
        }
        if (bVar9) goto LAB_0002b9c8;
      }
    }
  }
  else {
    dlt_user_log_write_string(auStack_840,"USRDEL >> ");
    dlt_user_log_write_string(auStack_840,"persadmin_usrdel_priv_DeleteUserDataForPublic");
    dlt_user_log_write_string(auStack_840,&DAT_0003f580);
    dlt_user_log_write_finish(auStack_840);
    if (-1 < (int)puVar1) goto LAB_0002b660;
LAB_0002b708:
    snprintf(&DAT_0003f580,0x200,
             ": persadmin_usrdel_priv_DeleteUserDataForPublic(%d, %d) returned %d",param_1,param_2,
             (int)puVar1);
    if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
      uVar8 = 2;
      local_954 = (undefined1 *)0x0;
      bVar9 = false;
      goto LAB_0002b754;
    }
  }
LAB_0002bad0:
  snprintf(&DAT_0003f580,0x200,
           ": persadmin_usrdel_priv_DeleteUserDataForMountPath(%d, %d) returned %d",param_1,param_2,
           (int)puVar1);
  if (DAT_00040268 == (char *)0x0) {
    return puVar1;
  }
  if (*DAT_00040268 < '\x02') {
    return puVar1;
  }
  uVar8 = 2;
  local_954 = (undefined1 *)0x0;
  bVar9 = false;
LAB_0002ba18:
  iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_840,uVar8);
  if (0 < iVar2) {
    dlt_user_log_write_string(auStack_840,"USRDEL >> ");
    dlt_user_log_write_string(auStack_840,"persadmin_user_data_delete");
    dlt_user_log_write_string(auStack_840,&DAT_0003f580);
    dlt_user_log_write_finish(auStack_840);
  }
  if (bVar9) {
    return local_954;
  }
  return puVar1;
}



//==== FUN_0002bf7c @ 0002bf7c size=2056

undefined1 * FUN_0002bf7c(char *param_1)

{
  int iVar1;
  undefined1 *puVar2;
  undefined1 *puVar3;
  size_t sVar4;
  void *pvVar5;
  size_t sVar6;
  uint uVar7;
  int iVar8;
  char *pcVar9;
  char *pcVar10;
  undefined1 *puVar11;
  char *pcVar12;
  uint uVar13;
  undefined1 *local_4a64;
  char *local_4a60;
  char *local_4a54;
  undefined4 local_4a4c;
  undefined1 local_4a48;
  char acStack_4a44 [256];
  char acStack_4944 [260];
  char acStack_4840 [2072];
  undefined1 auStack_4028 [16388];
  
  pcVar12 = " %d";
  uVar13 = 0;
  local_4a64 = (undefined1 *)0x0;
  do {
    pcVar12 = pcVar12 + 4;
    snprintf(acStack_4a44,0xff,"%s%s",param_1,*(char **)pcVar12);
    iVar1 = FUN_000144bc(acStack_4a44,0);
    if (-1 < iVar1) {
      local_4a4c = 0x706d745f;
      local_4a48 = 0;
      snprintf(acStack_4944,0x104,"%s%s",acStack_4a44,(char *)&local_4a4c);
      puVar2 = (undefined1 *)persComDbOpen(acStack_4a44,0);
      if (-1 < (int)puVar2) {
        puVar3 = (undefined1 *)persComDbOpen(acStack_4944,1);
        if ((int)puVar3 < 0) {
          persComDbClose(puVar2);
          puVar2 = puVar3;
          if (-1 < (int)puVar3) goto LAB_0002c0a8;
        }
        else {
          sVar4 = persComDbGetSizeKeysList(puVar2);
          if ((int)sVar4 < 1) {
            puVar11 = (undefined1 *)0x0;
          }
          else {
            pvVar5 = malloc(sVar4);
            if (pvVar5 == (void *)0x0) {
              puVar11 = (undefined1 *)0xffecfffd;
            }
            else {
              sVar6 = persComDbGetKeysList(puVar2,pvVar5,sVar4);
              if (sVar4 == sVar6) {
                iVar1 = 0;
                local_4a54 = "FAILED";
                do {
                  pcVar9 = (char *)((int)pvVar5 + iVar1);
                  puVar11 = (undefined1 *)persComDbReadKey(puVar2,pcVar9,auStack_4028,0x4000);
                  if (0 < (int)puVar11) {
                    uVar7 = persComDbWriteKey(puVar3,pcVar9,auStack_4028,puVar11);
                    puVar11 = (undefined1 *)(uVar7 & (int)uVar7 >> 0x1f);
                    if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
                      iVar8 = dlt_user_log_write_start(&DAT_00040260,acStack_4840,6);
                      if (0 < iVar8) {
                        dlt_user_log_write_string(acStack_4840,"CONV>>");
                        dlt_user_log_write_string(acStack_4840,"pas_conv_for_db_copy_keys");
                        dlt_user_log_write_string(acStack_4840,&DAT_00035398);
                        dlt_user_log_write_string(acStack_4840,pcVar9);
                        dlt_user_log_write_string(acStack_4840,&DAT_0003539c);
                        pcVar10 = "OK";
                        if (puVar11 != (undefined1 *)0x0) {
                          pcVar10 = local_4a54;
                        }
                        dlt_user_log_write_string(acStack_4840,pcVar10);
                        dlt_user_log_write_finish(acStack_4840);
                      }
                    }
                  }
                  sVar6 = strlen(pcVar9);
                  iVar1 = iVar1 + 1 + sVar6;
                } while (puVar11 == (undefined1 *)0x0 && iVar1 < (int)sVar4);
                free(pvVar5);
              }
              else {
                puVar11 = &DAT_ffec0001;
                free(pvVar5);
              }
            }
          }
          persComDbClose(puVar2);
          puVar2 = puVar11;
          if (-1 < (int)puVar3) {
LAB_0002c0a8:
            persComDbClose(puVar3);
          }
        }
        if (((puVar2 == (undefined1 *)0x0) &&
            (puVar2 = (undefined1 *)FUN_00014e9c(acStack_4a44), -1 < (int)puVar2)) &&
           (iVar1 = rename(acStack_4944,acStack_4a44), iVar1 < 0)) {
          puVar2 = &DAT_ffec0001;
        }
      }
      if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
         (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,6), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_4028,"CONV>>");
        dlt_user_log_write_string(auStack_4028,"pas_conv_for_db");
        dlt_user_log_write_string(auStack_4028,&DAT_00035398);
        dlt_user_log_write_string(auStack_4028,acStack_4a44);
        dlt_user_log_write_string(auStack_4028,&DAT_0003539c);
        pcVar9 = "FAILED";
        if (-1 < (int)puVar2) {
          pcVar9 = "OK";
        }
        dlt_user_log_write_string(auStack_4028,pcVar9);
        dlt_user_log_write_finish(auStack_4028);
      }
      if ((int)puVar2 < 0) goto LAB_0002c348;
      local_4a64 = local_4a64 + 1;
    }
    uVar13 = uVar13 + 1;
  } while (uVar13 < 4);
  snprintf(acStack_4a44,0xff,"%s%s",param_1,"/resource-table-cfg.itz");
  iVar1 = FUN_000144bc(acStack_4a44,0);
  if (iVar1 < 0) {
    puVar2 = (undefined1 *)0x0;
  }
  else {
    local_4a4c = 0x706d745f;
    local_4a48 = 0;
    snprintf(acStack_4840,0x104,"%s%s",acStack_4a44,(char *)&local_4a4c);
    puVar3 = (undefined1 *)persComRctOpen(acStack_4a44,0);
    puVar2 = puVar3;
    if (-1 < (int)puVar3) {
      puVar11 = (undefined1 *)persComRctOpen(acStack_4840,1);
      if ((int)puVar11 < 0) {
        puVar2 = puVar11;
      }
      else {
        sVar4 = persComRctGetSizeResourcesList(puVar3);
        if ((int)sVar4 < 1) {
          puVar2 = (undefined1 *)0x0;
        }
        else {
          pvVar5 = malloc(sVar4);
          if (pvVar5 == (void *)0x0) {
            puVar2 = (undefined1 *)0xffecfffd;
          }
          else {
            sVar6 = persComRctGetResourcesList(puVar3,pvVar5,sVar4);
            if (sVar4 == sVar6) {
              iVar1 = 0;
              local_4a60 = "FAILED";
              do {
                pcVar12 = (char *)((int)pvVar5 + iVar1);
                puVar2 = (undefined1 *)persComRctRead(puVar3,pcVar12,acStack_4944);
                if (puVar2 == (undefined1 *)0xd4) {
                  uVar13 = persComRctWrite(puVar11,pcVar12,acStack_4944);
                  puVar2 = (undefined1 *)(uVar13 & (int)uVar13 >> 0x1f);
                  if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
                     (iVar8 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,6), 0 < iVar8)) {
                    dlt_user_log_write_string(auStack_4028,"CONV>>");
                    dlt_user_log_write_string(auStack_4028,"pas_conv_for_rct_copy_keys");
                    dlt_user_log_write_string(auStack_4028,&DAT_00035398);
                    dlt_user_log_write_string(auStack_4028,pcVar12);
                    dlt_user_log_write_string(auStack_4028,&DAT_0003539c);
                    pcVar9 = "OK";
                    if (puVar2 != (undefined1 *)0x0) {
                      pcVar9 = local_4a60;
                    }
                    dlt_user_log_write_string(auStack_4028,pcVar9);
                    dlt_user_log_write_finish(auStack_4028);
                  }
                }
                else if (-1 < (int)puVar2) goto LAB_0002c208;
                sVar6 = strlen(pcVar12);
                iVar1 = iVar1 + 1 + sVar6;
              } while (puVar2 == (undefined1 *)0x0 && iVar1 < (int)sVar4);
            }
            else {
LAB_0002c208:
              puVar2 = &DAT_ffec0001;
            }
            free(pvVar5);
          }
        }
      }
      persComRctClose(puVar3);
      if (-1 < (int)puVar11) {
        persComRctClose(puVar11);
      }
      if (((puVar2 == (undefined1 *)0x0) &&
          (puVar2 = (undefined1 *)FUN_00014e9c(acStack_4a44), -1 < (int)puVar2)) &&
         (iVar1 = rename(acStack_4840,acStack_4a44), iVar1 < 0)) {
        puVar2 = &DAT_ffec0001;
      }
    }
    if (((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,6), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_4028,"CONV>>");
      dlt_user_log_write_string(auStack_4028,"pas_conv_for_rct");
      dlt_user_log_write_string(auStack_4028,&DAT_00035398);
      dlt_user_log_write_string(auStack_4028,acStack_4a44);
      dlt_user_log_write_string(auStack_4028,&DAT_0003539c);
      pcVar12 = "FAILED";
      if (-1 < (int)puVar2) {
        pcVar12 = "OK";
      }
      dlt_user_log_write_string(auStack_4028,pcVar12);
      dlt_user_log_write_finish(auStack_4028);
    }
    if (-1 < (int)puVar2) {
      puVar2 = (undefined1 *)0x0;
      local_4a64 = local_4a64 + 1;
    }
  }
LAB_0002c348:
  if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
    iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_4028,6);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_4028,"CONV>>");
      dlt_user_log_write_string(auStack_4028,"pas_conv_for_folder");
      dlt_user_log_write_string(auStack_4028,&DAT_00035398);
      dlt_user_log_write_string(auStack_4028,param_1);
      dlt_user_log_write_string(auStack_4028,"> returned <");
      puVar3 = local_4a64;
      if (puVar2 != (undefined1 *)0x0) {
        puVar3 = puVar2;
      }
      dlt_user_log_write_int(auStack_4028,puVar3);
      dlt_user_log_write_string(auStack_4028,">");
      dlt_user_log_write_finish(auStack_4028);
    }
  }
  if (puVar2 != (undefined1 *)0x0) {
    local_4a64 = puVar2;
  }
  return local_4a64;
}



//==== FUN_0002c79c @ 0002c79c size=448

undefined1 * FUN_0002c79c(char *param_1)

{
  int iVar1;
  undefined1 *__size;
  char *__ptr;
  undefined1 *puVar2;
  size_t sVar3;
  char *param4;
  undefined1 *puVar4;
  char acStack_840 [2076];
  
  iVar1 = FUN_000144bc(param_1,1);
  if (iVar1 < 0) {
LAB_0002c820:
    __size = (undefined1 *)0x0;
  }
  else {
    __size = (undefined1 *)FUN_00015ef8(param_1,6,0);
    if ((int)__size < 1) {
      if (__size == (undefined1 *)0x0) goto LAB_0002c820;
    }
    else {
      __ptr = malloc((size_t)__size);
      if (__ptr != (char *)0x0) {
        puVar4 = (undefined1 *)0x0;
        puVar2 = (undefined1 *)FUN_00016100(param_1,__ptr,__size,6,0);
        if (puVar2 == __size) {
          iVar1 = 0;
          param4 = __ptr;
          do {
            snprintf(acStack_840,0x100,"%s%s",param_1,param4);
            __size = (undefined1 *)FUN_0002bf7c(acStack_840);
            if ((int)__size < 0) goto LAB_0002c810;
            sVar3 = strlen(param4);
            puVar4 = puVar4 + (int)__size;
            iVar1 = iVar1 + 1 + sVar3;
            param4 = __ptr + iVar1;
          } while (iVar1 < (int)puVar2);
          __size = (undefined1 *)0x0;
        }
        else {
          __size = &DAT_ffec0001;
        }
LAB_0002c810:
        free(__ptr);
        goto LAB_0002c828;
      }
      __size = (undefined1 *)0xffecfffd;
    }
  }
  puVar4 = (undefined1 *)0x0;
LAB_0002c828:
  if ((DAT_00040268 != (char *)0x0) && ('\x05' < *DAT_00040268)) {
    iVar1 = dlt_user_log_write_start(&DAT_00040260,acStack_840,6);
    if (0 < iVar1) {
      dlt_user_log_write_string(acStack_840,"CONV>>");
      dlt_user_log_write_string(acStack_840,"pas_conv_for_all_subfolders");
      dlt_user_log_write_string(acStack_840,&DAT_00035398);
      dlt_user_log_write_string(acStack_840,param_1);
      dlt_user_log_write_string(acStack_840,"> returned <");
      if (__size == (undefined1 *)0x0) {
        puVar2 = puVar4;
      }
      else {
        puVar2 = __size;
      }
      dlt_user_log_write_int(acStack_840,puVar2);
      dlt_user_log_write_string(acStack_840,">");
      dlt_user_log_write_finish(acStack_840);
    }
  }
  if (__size != (undefined1 *)0x0) {
    puVar4 = __size;
  }
  return puVar4;
}



//==== FUN_0002c960 @ 0002c960 size=88

undefined1 * FUN_0002c960(void)

{
  int iVar1;
  int iVar2;
  int iVar3;
  
  iVar1 = FUN_0002bf7c("/Data/mnt-wt/shared/public");
  if ((-1 < iVar1) && (iVar2 = FUN_0002c79c("/Data/mnt-wt/shared/group/"), -1 < iVar2)) {
    iVar3 = FUN_0002c79c("/Data/mnt-wt/");
    if (-1 < iVar3) {
      return (undefined1 *)(iVar1 + iVar2 + iVar3);
    }
  }
  return &DAT_ffec0001;
}



//==== FUN_0002c9b8 @ 0002c9b8 size=108

void FUN_0002c9b8(void)

{
  int iVar1;
  undefined1 auStack_820 [2076];
  
  iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_820,2);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"PLUGINS >> ");
    dlt_user_log_write_string(auStack_820,"pas_custPlug_priv_translateErrorCode");
    dlt_user_log_write_string(auStack_820,&DAT_0003f780);
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== FUN_0002ca24 @ 0002ca24 size=252

int FUN_0002ca24(int param_1)

{
  char *param4;
  int iVar1;
  
  switch(param_1) {
  case -0x410008:
    iVar1 = -7;
    param4 = "access denied";
    break;
  case -0x410007:
    iVar1 = -6;
    param4 = "no data for key";
    break;
  case -0x410006:
    iVar1 = -5;
    param4 = "not found";
    break;
  case -0x410005:
    iVar1 = -8;
    param4 = "key id format not supported";
    break;
  case -0x410004:
    param4 = "out of memory";
    iVar1 = -4;
    break;
  case -0x410003:
    iVar1 = -3;
    param4 = "buffer too small";
    break;
  case -0x410002:
    iVar1 = -2;
    param4 = "invalid param";
    break;
  default:
    if (-1 < param_1) {
      return param_1;
    }
    iVar1 = -0xc;
    param4 = "generic error";
  }
  snprintf(&DAT_0003f780,0x100,":<%d> -> <%s>",param_1,param4);
  if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) {
    FUN_0002c9b8();
  }
  return iVar1;
}



//==== FUN_0002cb3c @ 0002cb3c size=784

undefined4 FUN_0002cb3c(int param_1,char *param_2)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  char *pcVar4;
  undefined1 auStack_830 [2076];
  
  snprintf(&DAT_0003f780,0x100,"(<%d>, <%s>)",param_1,param_2);
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"PLUGINS >> ");
    dlt_user_log_write_string(auStack_830,"pas_custPlug_priv_loadPlugin");
    dlt_user_log_write_string(auStack_830,&DAT_0003f780);
    dlt_user_log_write_finish(auStack_830);
  }
  iVar2 = dlopen(param_2,2);
  iVar1 = param_1 * 0x11c;
  (&DAT_0003f984)[param_1 * 0x47] = iVar2;
  if (iVar2 == 0) {
    pcVar4 = (char *)dlerror();
    snprintf(&DAT_0003f780,0x100,":dlopen(%s, RTLD_NOW) failed with <%s>",param_2,pcVar4);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"PLUGINS >> ");
      dlt_user_log_write_string(auStack_830,"pas_custPlug_priv_loadPlugin");
      dlt_user_log_write_string(auStack_830,&DAT_0003f780);
      dlt_user_log_write_finish(auStack_830);
    }
    return 0xfffffff4;
  }
  dlerror();
  iVar2 = dlsym((&DAT_0003f984)[param_1 * 0x47],"plugin_init");
  *(int *)(&DAT_0003f988 + iVar1) = iVar2;
  if (iVar2 == 0) {
    uVar3 = dlerror();
    pcVar4 = ":dlsym(plugin_init) failed with <%s>";
  }
  else {
    iVar2 = dlsym((&DAT_0003f984)[param_1 * 0x47],"plugin_deinit");
    (&DAT_0003f98c)[param_1 * 0x47] = iVar2;
    if (iVar2 == 0) {
      uVar3 = dlerror();
      pcVar4 = ":dlsym(plugin_deinit) failed with <%s>";
    }
    else {
      iVar2 = dlsym((&DAT_0003f984)[param_1 * 0x47],"plugin_get_size");
      *(int *)(&DAT_0003f990 + iVar1) = iVar2;
      if (iVar2 == 0) {
        uVar3 = dlerror();
        pcVar4 = ":dlsym(plugin_get_size) failed with <%s>";
      }
      else {
        iVar2 = dlsym((&DAT_0003f984)[param_1 * 0x47],"plugin_delete_data");
        *(int *)(&DAT_0003f994 + iVar1) = iVar2;
        if (iVar2 == 0) {
          uVar3 = dlerror();
          pcVar4 = ":dlsym(plugin_delete_data) failed with <%s>";
        }
        else {
          iVar2 = dlsym((&DAT_0003f984)[param_1 * 0x47],"plugin_sync");
          (&DAT_0003f998)[param_1 * 0x47] = iVar2;
          if (iVar2 != 0) {
            iVar1 = (**(code **)(&DAT_0003f988 + iVar1))();
            if (iVar1 < 0) {
              uVar3 = FUN_0002ca24(iVar1);
              return uVar3;
            }
            return 0;
          }
          uVar3 = dlerror();
          pcVar4 = ":dlsym(plugin_sync) failed with <%s>";
        }
      }
    }
  }
  snprintf(&DAT_0003f780,0x100,pcVar4,uVar3);
  if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
     (iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"PLUGINS >> ");
    dlt_user_log_write_string(auStack_830,"pas_custPlug_priv_loadPlugin");
    dlt_user_log_write_string(auStack_830,&DAT_0003f780);
    dlt_user_log_write_finish(auStack_830);
  }
  return 0xfffffff6;
}



//==== FUN_0002ce50 @ 0002ce50 size=80

undefined4 FUN_0002ce50(char *param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  
  iVar2 = 0;
  do {
    iVar1 = strcmp((char *)(&DAT_00035464)[iVar2 * 2],param_1);
    iVar3 = iVar2 + 1;
    if (iVar1 == 0) {
      return (&DAT_00035468)[iVar2 * 2];
    }
    iVar2 = iVar3;
  } while (iVar3 != 7);
  return 7;
}



//==== FUN_0002cea4 @ 0002cea4 size=1160

int FUN_0002cea4(void)

{
  char *pcVar1;
  FILE *__stream;
  char *pcVar2;
  int iVar3;
  int *piVar4;
  int iVar5;
  char acStack_a80 [288];
  char acStack_960 [287];
  undefined1 local_841;
  undefined1 auStack_840 [2076];
  
  pcVar1 = getenv("PERS_CLIENT_LIB_CUSTOM_LOAD");
  if (pcVar1 == (char *)0x0) {
    pcVar1 = "/etc/pclCustomLibConfigFile.cfg";
    snprintf(&DAT_0003f780,0x100,":getenv(%s) failed => use default congig file <%s>",
             "PERS_CLIENT_LIB_CUSTOM_LOAD","/etc/pclCustomLibConfigFile.cfg");
    if ((DAT_00040268 != (char *)0x0) && ('\x02' < *DAT_00040268)) {
      iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,3);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_840,"PLUGINS >> ");
        dlt_user_log_write_string(auStack_840,"pas_custPlug_priv_getLibs");
        dlt_user_log_write_string(auStack_840,&DAT_0003f780);
        dlt_user_log_write_finish(auStack_840);
      }
      pcVar1 = "/etc/pclCustomLibConfigFile.cfg";
    }
  }
  __stream = fopen(pcVar1,"r");
  if (__stream == (FILE *)0x0) {
    piVar4 = __errno_location();
    iVar5 = *piVar4;
    pcVar2 = strerror(iVar5);
    snprintf(&DAT_0003f780,0x100,":fopen(%s, \'r\') failed err=<%d><%s>",pcVar1,iVar5,pcVar2);
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar5)) {
      dlt_user_log_write_string(auStack_840,"PLUGINS >> ");
      dlt_user_log_write_string(auStack_840,"pas_custPlug_priv_getLibs");
      dlt_user_log_write_string(auStack_840,&DAT_0003f780);
      dlt_user_log_write_finish(auStack_840);
    }
    iVar5 = -5;
  }
  else {
    iVar5 = 0;
    while ((pcVar1 = fgets(acStack_a80,0x120,__stream), pcVar1 != (char *)0x0 && (iVar5 == 0))) {
      memset(acStack_960,0,0x120);
      snprintf(&DAT_0003f780,0x100,":<%s> ...",acStack_a80);
      if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
         (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar3)) {
        dlt_user_log_write_string(auStack_840,"PLUGINS >> ");
        dlt_user_log_write_string(auStack_840,"pas_custPlug_priv_getLibForLine");
        dlt_user_log_write_string(auStack_840,&DAT_0003f780);
        dlt_user_log_write_finish(auStack_840);
      }
      strncpy(acStack_960,acStack_a80,0x120);
      local_841 = 0;
      pcVar1 = strtok(acStack_960," ");
      pcVar2 = strtok((char *)0x0," \r\n");
      if (pcVar2 == (char *)0x0) {
        snprintf(&DAT_0003f780,0x100,":failed to extract from <%s>",acStack_960);
        if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
           (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar5)) {
          dlt_user_log_write_string(auStack_840,"PLUGINS >> ");
          dlt_user_log_write_string(auStack_840,"pas_custPlug_priv_getLibForLine");
          dlt_user_log_write_string(auStack_840,&DAT_0003f780);
          dlt_user_log_write_finish(auStack_840);
        }
        iVar5 = -8;
      }
      else {
        iVar3 = FUN_0002ce50(pcVar1);
        if (iVar3 == 7) {
          snprintf(&DAT_0003f780,0x100,":unknown plugin <%s>",pcVar1);
          if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
             (iVar5 = dlt_user_log_write_start(&DAT_00040260,auStack_840,2), 0 < iVar5)) {
            dlt_user_log_write_string(auStack_840,"PLUGINS >> ");
            dlt_user_log_write_string(auStack_840,"pas_custPlug_priv_getLibForLine");
            dlt_user_log_write_string(auStack_840,&DAT_0003f780);
            dlt_user_log_write_finish(auStack_840);
          }
          iVar5 = -9;
        }
        else {
          (&DAT_0003f881)[iVar3 * 0x11c] = 1;
          strncpy(&DAT_0003f882 + iVar3 * 0x11c,pcVar2,0x100);
          snprintf(&DAT_0003f780,0x100,":<%s> -->> <%d> <%s>",acStack_a80,iVar3,pcVar2);
          if (((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) &&
             (iVar3 = dlt_user_log_write_start(&DAT_00040260,auStack_840,4), 0 < iVar3)) {
            dlt_user_log_write_string(auStack_840,"PLUGINS >> ");
            dlt_user_log_write_string(auStack_840,"pas_custPlug_priv_getLibForLine");
            dlt_user_log_write_string(auStack_840,&DAT_0003f780);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
    }
    fclose(__stream);
  }
  return iVar5;
}



//==== FUN_0002d338 @ 0002d338 size=100

undefined4 FUN_0002d338(void)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined *puVar4;
  
  uVar1 = FUN_0002cea4();
  iVar2 = 0;
  puVar4 = &DAT_0003f882;
  do {
    while (iVar3 = iVar2 + 1, puVar4[-1] != '\x01') {
      puVar4 = puVar4 + 0x11c;
      iVar2 = iVar3;
      if (iVar3 == 8) {
        return uVar1;
      }
    }
    iVar2 = FUN_0002cb3c(iVar2,puVar4);
    if (-1 < iVar2) {
      puVar4[-2] = 1;
    }
    iVar2 = iVar3;
    puVar4 = puVar4 + 0x11c;
  } while (iVar3 != 8);
  return uVar1;
}



//==== FUN_0002d3a0 @ 0002d3a0 size=84

undefined4 FUN_0002d3a0(void)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  
  puVar1 = &DAT_0003f98c;
  do {
    while (*(char *)(puVar1 + -0x43) == '\x01') {
      puVar2 = puVar1 + 0x47;
      (*(code *)*puVar1)();
      dlclose(puVar1[-2]);
      *(undefined1 *)(puVar1 + -0x43) = 0;
      puVar1 = puVar2;
      if (puVar2 == (undefined4 *)0x4026c) {
        return 0;
      }
    }
    puVar1 = puVar1 + 0x47;
  } while (puVar1 != (undefined4 *)0x4026c);
  return 0;
}



//==== FUN_0002d3f8 @ 0002d3f8 size=404

int FUN_0002d3f8(uint param_1,undefined4 *param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  undefined1 auStack_828 [2072];
  
  uVar4 = 1 - (int)param_2;
  if ((undefined4 *)0x1 < param_2) {
    uVar4 = 0;
  }
  if (6 < param_1) {
    uVar4 = uVar4 | 1;
  }
  if (uVar4 == 0) {
    iVar1 = param_1 * 0x11c;
    if ((&DAT_0003f880)[iVar1] != '\x01') {
      snprintf(&DAT_0003f780,0x100,":plugin <%d> not loaded",param_1);
      if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
         (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_828,"PLUGINS >> ");
        dlt_user_log_write_string(auStack_828,"pas_custPlug_deleteData");
        dlt_user_log_write_string(auStack_828,&DAT_0003f780);
        dlt_user_log_write_finish(auStack_828);
      }
      return -0xb;
    }
    iVar2 = (**(code **)(&DAT_0003f990 + iVar1))(*param_2);
    iVar3 = iVar2;
    if ((iVar2 < 0) || (iVar3 = (**(code **)(&DAT_0003f994 + iVar1))(*param_2), iVar3 < 0)) {
      iVar2 = FUN_0002ca24(iVar3);
      return iVar2;
    }
  }
  else {
    if (((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) &&
       (iVar2 = dlt_user_log_write_start(&DAT_00040260,auStack_828,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_828,"PLUGINS >> ");
      dlt_user_log_write_string(auStack_828,"pas_custPlug_deleteData");
      dlt_user_log_write_string(auStack_828,": invalid param");
      dlt_user_log_write_finish(auStack_828);
    }
    iVar2 = -2;
  }
  return iVar2;
}



//==== FUN_0002d590 @ 0002d590 size=304

undefined4 FUN_0002d590(void)

{
  int iVar1;
  char *pcVar2;
  int param3;
  undefined1 auStack_830 [2072];
  
  pcVar2 = &DAT_0003f880;
  param3 = 0;
  do {
    if (*pcVar2 == '\x01') {
      iVar1 = (**(code **)(pcVar2 + 0x118))();
      if (iVar1 < 0) {
        snprintf(&DAT_0003f780,0x100,":plugin_sync(%d) ... %s",param3,"FAILED");
        if ((DAT_00040268 != (char *)0x0) && ('\x01' < *DAT_00040268)) goto LAB_0002d670;
      }
      else {
        snprintf(&DAT_0003f780,0x100,":plugin_sync(%d) ... %s",param3,"OK");
        if ((DAT_00040268 != (char *)0x0) && ('\x03' < *DAT_00040268)) {
LAB_0002d670:
          iVar1 = dlt_user_log_write_start(&DAT_00040260,auStack_830);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_830,"PLUGINS >> ");
            dlt_user_log_write_string(auStack_830,"pas_custPlug_syncPlugins");
            dlt_user_log_write_string(auStack_830,&DAT_0003f780);
            dlt_user_log_write_finish(auStack_830);
          }
        }
      }
    }
    param3 = param3 + 1;
    pcVar2 = pcVar2 + 0x11c;
    if (param3 == 8) {
      return 0;
    }
  } while( true );
}



//==== FUN_0002d6c8 @ 0002d6c8 size=76

void FUN_0002d6c8(undefined4 param_1,undefined4 param_2,int param_3,int param_4)

{
  if (param_4 == 0 && param_3 == 0) {
    raise(8);
    return;
  }
  FUN_0002d750();
  return;
}



//==== FUN_0002d714 @ 0002d714 size=60

void FUN_0002d714(uint param_1,int param_2,undefined4 param_3,undefined4 param_4,int *param_5)

{
  uint uVar1;
  longlong lVar2;
  
  lVar2 = FUN_0002d78c();
  lVar2 = lVar2 * CONCAT44(param_4,param_3);
  uVar1 = (uint)lVar2;
  *param_5 = param_1 - uVar1;
  param_5[1] = param_2 - ((int)((ulonglong)lVar2 >> 0x20) + (uint)(param_1 < uVar1));
  return;
}



//==== FUN_0002d750 @ 0002d750 size=60

void FUN_0002d750(uint param_1,int param_2,undefined4 param_3,undefined4 param_4,int *param_5)

{
  uint uVar1;
  longlong lVar2;
  
  lVar2 = FUN_0002dc18();
  lVar2 = lVar2 * CONCAT44(param_4,param_3);
  uVar1 = (uint)lVar2;
  *param_5 = param_1 - uVar1;
  param_5[1] = param_2 - ((int)((ulonglong)lVar2 >> 0x20) + (uint)(param_1 < uVar1));
  return;
}



//==== FUN_0002d78c @ 0002d78c size=1164

undefined8 FUN_0002d78c(uint param_1,uint param_2,uint param_3,uint param_4)

{
  longlong lVar1;
  int iVar2;
  uint uVar3;
  int iVar4;
  uint uVar5;
  int extraout_r1;
  uint uVar6;
  int extraout_r1_00;
  uint uVar7;
  int extraout_r1_01;
  uint uVar8;
  int extraout_r1_02;
  int extraout_r1_03;
  int extraout_r1_04;
  int extraout_r1_05;
  int extraout_r1_06;
  int iVar9;
  uint uVar10;
  uint uVar11;
  uint uVar12;
  uint uVar13;
  bool bVar14;
  bool bVar15;
  bool bVar16;
  
  uVar10 = 0xffffffff;
  uVar11 = -(param_2 + (param_1 != 0));
  uVar7 = -param_1;
  if (-1 < (int)param_2) {
    uVar10 = 0;
    uVar11 = param_2;
    uVar7 = param_1;
  }
  if ((int)param_4 < 0) {
    uVar10 = ~uVar10;
    bVar14 = param_3 != 0;
    param_3 = -param_3;
    param_4 = -(param_4 + bVar14);
  }
  if (param_4 == 0) {
    if (uVar11 < param_3) {
      iVar9 = LZCOUNT(param_3);
      if (iVar9 != 0) {
        param_3 = param_3 << iVar9;
        uVar13 = uVar7 >> (0x20U - iVar9 & 0xff);
        uVar7 = uVar7 << iVar9;
        uVar11 = uVar13 | uVar11 << iVar9;
      }
      uVar13 = param_3 >> 0x10;
      iVar2 = FUN_0002e048(uVar11,uVar13);
      FUN_0002e234(uVar11,uVar13);
      uVar11 = (param_3 & 0xffff) * iVar2;
      uVar6 = uVar7 >> 0x10 | extraout_r1 << 0x10;
      iVar9 = iVar2;
      if (uVar6 < uVar11) {
        bVar14 = CARRY4(uVar6,param_3);
        uVar6 = uVar6 + param_3;
        iVar9 = iVar2 + -1;
        if ((!bVar14) && (uVar6 < uVar11)) {
          iVar9 = iVar2 + -2;
          uVar6 = uVar6 + param_3;
        }
      }
      uVar3 = FUN_0002e048(uVar6 - uVar11,uVar13);
      FUN_0002e234(uVar6 - uVar11,uVar13);
      uVar13 = (param_3 & 0xffff) * uVar3;
      uVar7 = uVar7 & 0xffff | extraout_r1_00 << 0x10;
      uVar11 = uVar3;
      if (uVar7 < uVar13) {
        uVar11 = uVar3 - 1;
        if ((!CARRY4(uVar7,param_3)) && (uVar7 + param_3 < uVar13)) {
          uVar11 = uVar3 - 2;
        }
      }
      uVar7 = 0;
      param_4 = uVar11 | iVar9 << 0x10;
    }
    else {
      if (param_3 == 0) {
        param_3 = FUN_0002e048(1,0);
      }
      iVar9 = LZCOUNT(param_3);
      if (iVar9 == 0) {
        iVar2 = uVar11 - param_3;
        uVar13 = param_3 >> 0x10;
        uVar3 = param_3 & 0xffff;
        uVar6 = 1;
        uVar11 = uVar7;
      }
      else {
        param_3 = param_3 << iVar9;
        uVar6 = uVar11 >> (0x20U - iVar9 & 0xff);
        uVar13 = param_3 >> 0x10;
        uVar8 = uVar7 >> (0x20U - iVar9 & 0xff) | uVar11 << iVar9;
        uVar11 = uVar7 << iVar9;
        uVar3 = param_3 & 0xffff;
        iVar2 = FUN_0002e048(uVar6,uVar13);
        FUN_0002e234(uVar6,uVar13);
        uVar7 = uVar3 * iVar2;
        uVar6 = uVar8 >> 0x10 | extraout_r1_03 << 0x10;
        iVar9 = iVar2;
        if (uVar6 < uVar7) {
          bVar14 = CARRY4(uVar6,param_3);
          uVar6 = uVar6 + param_3;
          iVar9 = iVar2 + -1;
          if ((!bVar14) && (uVar6 < uVar7)) {
            iVar9 = iVar2 + -2;
            uVar6 = uVar6 + param_3;
          }
        }
        uVar5 = FUN_0002e048(uVar6 - uVar7,uVar13);
        FUN_0002e234(uVar6 - uVar7,uVar13);
        uVar12 = uVar3 * uVar5;
        uVar6 = uVar8 & 0xffff | extraout_r1_04 << 0x10;
        uVar7 = uVar5;
        if (uVar6 < uVar12) {
          bVar14 = CARRY4(uVar6,param_3);
          uVar6 = uVar6 + param_3;
          uVar7 = uVar5 - 1;
          if ((!bVar14) && (uVar6 < uVar12)) {
            uVar7 = uVar5 - 2;
            uVar6 = uVar6 + param_3;
          }
        }
        iVar2 = uVar6 - uVar12;
        uVar6 = uVar7 | iVar9 << 0x10;
      }
      uVar7 = uVar6;
      iVar4 = FUN_0002e048(iVar2,uVar13);
      FUN_0002e234(iVar2,uVar13);
      uVar6 = uVar3 * iVar4;
      uVar8 = uVar11 >> 0x10 | extraout_r1_01 << 0x10;
      iVar9 = iVar4;
      if (uVar8 < uVar6) {
        bVar14 = CARRY4(uVar8,param_3);
        uVar8 = uVar8 + param_3;
        iVar9 = iVar4 + -1;
        if ((!bVar14) && (uVar8 < uVar6)) {
          iVar9 = iVar4 + -2;
          uVar8 = uVar8 + param_3;
        }
      }
      uVar5 = FUN_0002e048(uVar8 - uVar6,uVar13);
      FUN_0002e234(uVar8 - uVar6,uVar13);
      uVar13 = uVar11 & 0xffff | extraout_r1_02 << 0x10;
      uVar11 = uVar5;
      if (uVar13 < uVar3 * uVar5) {
        uVar11 = uVar5 - 1;
        if ((!CARRY4(uVar13,param_3)) && (uVar13 + param_3 < uVar3 * uVar5)) {
          uVar11 = uVar5 - 2;
        }
      }
      param_4 = uVar11 | iVar9 << 0x10;
    }
  }
  else if (uVar11 < param_4) {
    uVar7 = 0;
    param_4 = uVar7;
  }
  else {
    iVar9 = LZCOUNT(param_4);
    if (iVar9 == 0) {
      bVar15 = param_4 < uVar11;
      bVar14 = param_4 == uVar11;
      if (!bVar15) {
        bVar14 = param_3 == uVar7;
      }
      bVar16 = param_3 < uVar7;
      if ((!bVar15 && !bVar16) && !bVar14) {
        uVar7 = 0;
      }
      if ((bVar15 || bVar16) || bVar14) {
        param_4 = 1;
        uVar7 = 0;
      }
      if ((!bVar15 && !bVar16) && !bVar14) {
        param_4 = uVar7;
      }
    }
    else {
      uVar6 = 0x20 - iVar9;
      uVar13 = uVar11 >> (uVar6 & 0xff);
      uVar3 = param_3 >> (uVar6 & 0xff) | param_4 << iVar9;
      uVar8 = uVar7 >> (uVar6 & 0xff) | uVar11 << iVar9;
      uVar11 = uVar3 >> 0x10;
      iVar4 = FUN_0002e048(uVar13,uVar11);
      FUN_0002e234(uVar13,uVar11);
      uVar13 = (uVar3 & 0xffff) * iVar4;
      uVar6 = uVar8 >> 0x10 | extraout_r1_05 << 0x10;
      iVar2 = iVar4;
      if (uVar6 < uVar13) {
        bVar14 = CARRY4(uVar6,uVar3);
        uVar6 = uVar6 + uVar3;
        iVar2 = iVar4 + -1;
        if ((!bVar14) && (uVar6 < uVar13)) {
          iVar2 = iVar4 + -2;
          uVar6 = uVar6 + uVar3;
        }
      }
      uVar5 = FUN_0002e048(uVar6 - uVar13,uVar11);
      FUN_0002e234(uVar6 - uVar13,uVar11);
      uVar11 = (uVar3 & 0xffff) * uVar5;
      uVar13 = uVar8 & 0xffff | extraout_r1_06 << 0x10;
      param_4 = uVar5;
      if (uVar13 < uVar11) {
        bVar14 = CARRY4(uVar13,uVar3);
        uVar13 = uVar13 + uVar3;
        param_4 = uVar5 - 1;
        if ((!bVar14) && (uVar13 < uVar11)) {
          param_4 = uVar5 - 2;
          uVar13 = uVar13 + uVar3;
        }
      }
      param_4 = param_4 | iVar2 << 0x10;
      lVar1 = (ulonglong)(param_3 << iVar9) * (ulonglong)param_4;
      uVar6 = (uint)((ulonglong)lVar1 >> 0x20);
      if ((uVar13 - uVar11 < uVar6) || (uVar7 << iVar9 < (uint)lVar1 && uVar13 - uVar11 == uVar6)) {
        uVar7 = 0;
        param_4 = param_4 - 1;
      }
      else {
        uVar7 = 0;
      }
    }
  }
  if (uVar10 != 0) {
    bVar14 = param_4 != 0;
    param_4 = -param_4;
    uVar7 = -(uVar7 + bVar14);
  }
  return CONCAT44(uVar7,param_4);
}



//==== FUN_0002dc18 @ 0002dc18 size=1072

ulonglong FUN_0002dc18(uint param_1,uint param_2,uint param_3,uint param_4)

{
  longlong lVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  int extraout_r1;
  uint uVar7;
  int extraout_r1_00;
  int extraout_r1_01;
  int extraout_r1_02;
  int extraout_r1_03;
  int extraout_r1_04;
  int extraout_r1_05;
  int extraout_r1_06;
  int iVar8;
  uint uVar9;
  uint uVar10;
  uint uVar11;
  bool bVar12;
  bool bVar13;
  bool bVar14;
  
  if (param_4 == 0) {
    if (param_3 <= param_2) {
      if (param_3 == 0) {
        param_3 = FUN_0002e048(1,0);
      }
      iVar8 = LZCOUNT(param_3);
      if (iVar8 == 0) {
        iVar2 = param_2 - param_3;
        uVar9 = param_3 >> 0x10;
        uVar11 = param_3 & 0xffff;
        uVar3 = 1;
      }
      else {
        param_3 = param_3 << iVar8;
        uVar3 = param_2 >> (0x20U - iVar8 & 0xff);
        uVar9 = param_3 >> 0x10;
        uVar4 = param_1 >> (0x20U - iVar8 & 0xff) | param_2 << iVar8;
        param_1 = param_1 << iVar8;
        iVar2 = FUN_0002e048(uVar3,uVar9);
        uVar11 = param_3 & 0xffff;
        FUN_0002e234(uVar3,uVar9);
        uVar3 = uVar11 * iVar2;
        uVar7 = uVar4 >> 0x10 | extraout_r1_05 << 0x10;
        iVar8 = iVar2;
        if (uVar7 < uVar3) {
          bVar12 = CARRY4(uVar7,param_3);
          uVar7 = uVar7 + param_3;
          iVar8 = iVar2 + -1;
          if ((!bVar12) && (uVar7 < uVar3)) {
            iVar8 = iVar2 + -2;
            uVar7 = uVar7 + param_3;
          }
        }
        uVar6 = FUN_0002e048(uVar7 - uVar3,uVar9);
        FUN_0002e234(uVar7 - uVar3,uVar9);
        uVar10 = uVar11 * uVar6;
        uVar7 = uVar4 & 0xffff | extraout_r1_06 << 0x10;
        uVar3 = uVar6;
        if (uVar7 < uVar10) {
          bVar12 = CARRY4(uVar7,param_3);
          uVar7 = uVar7 + param_3;
          uVar3 = uVar6 - 1;
          if ((!bVar12) && (uVar7 < uVar10)) {
            uVar3 = uVar6 - 2;
            uVar7 = uVar7 + param_3;
          }
        }
        iVar2 = uVar7 - uVar10;
        uVar3 = uVar3 | iVar8 << 0x10;
      }
      iVar5 = FUN_0002e048(iVar2,uVar9);
      FUN_0002e234(iVar2,uVar9);
      uVar7 = uVar11 * iVar5;
      uVar4 = param_1 >> 0x10 | extraout_r1_01 << 0x10;
      iVar8 = iVar5;
      if (uVar4 < uVar7) {
        bVar12 = CARRY4(uVar4,param_3);
        uVar4 = uVar4 + param_3;
        iVar8 = iVar5 + -1;
        if ((!bVar12) && (uVar4 < uVar7)) {
          iVar8 = iVar5 + -2;
          uVar4 = uVar4 + param_3;
        }
      }
      uVar6 = FUN_0002e048(uVar4 - uVar7,uVar9);
      FUN_0002e234(uVar4 - uVar7,uVar9);
      uVar7 = param_1 & 0xffff | extraout_r1_02 << 0x10;
      uVar9 = uVar6;
      if (uVar7 < uVar11 * uVar6) {
        uVar9 = uVar6 - 1;
        if ((!CARRY4(uVar7,param_3)) && (uVar7 + param_3 < uVar11 * uVar6)) {
          uVar9 = uVar6 - 2;
        }
      }
      return CONCAT44(uVar3,uVar9 | iVar8 << 0x10);
    }
    iVar8 = LZCOUNT(param_3);
    if (iVar8 != 0) {
      param_3 = param_3 << iVar8;
      uVar9 = param_1 >> (0x20U - iVar8 & 0xff);
      param_1 = param_1 << iVar8;
      param_2 = uVar9 | param_2 << iVar8;
    }
    uVar9 = param_3 >> 0x10;
    iVar2 = FUN_0002e048(param_2,uVar9);
    FUN_0002e234(param_2,uVar9);
    uVar3 = (param_3 & 0xffff) * iVar2;
    uVar7 = param_1 >> 0x10 | extraout_r1 << 0x10;
    iVar8 = iVar2;
    if (uVar7 < uVar3) {
      bVar12 = CARRY4(uVar7,param_3);
      uVar7 = uVar7 + param_3;
      iVar8 = iVar2 + -1;
      if ((!bVar12) && (uVar7 < uVar3)) {
        iVar8 = iVar2 + -2;
        uVar7 = uVar7 + param_3;
      }
    }
    uVar4 = FUN_0002e048(uVar7 - uVar3,uVar9);
    FUN_0002e234(uVar7 - uVar3,uVar9);
    uVar7 = (param_3 & 0xffff) * uVar4;
    uVar3 = param_1 & 0xffff | extraout_r1_00 << 0x10;
    uVar9 = uVar4;
    if (uVar3 < uVar7) {
      uVar9 = uVar4 - 1;
      if ((!CARRY4(uVar3,param_3)) && (uVar3 + param_3 < uVar7)) {
        uVar9 = uVar4 - 2;
      }
    }
    uVar3 = 0;
    uVar9 = uVar9 | iVar8 << 0x10;
  }
  else if (param_2 < param_4) {
    uVar3 = 0;
    uVar9 = uVar3;
  }
  else {
    iVar8 = LZCOUNT(param_4);
    if (iVar8 != 0) {
      uVar9 = 0x20 - iVar8;
      uVar3 = param_2 >> (uVar9 & 0xff);
      uVar11 = param_3 >> (uVar9 & 0xff) | param_4 << iVar8;
      uVar4 = param_1 >> (uVar9 & 0xff) | param_2 << iVar8;
      uVar9 = uVar11 >> 0x10;
      iVar5 = FUN_0002e048(uVar3,uVar9);
      FUN_0002e234(uVar3,uVar9);
      uVar3 = (uVar11 & 0xffff) * iVar5;
      uVar7 = uVar4 >> 0x10 | extraout_r1_03 << 0x10;
      iVar2 = iVar5;
      if (uVar7 < uVar3) {
        bVar12 = CARRY4(uVar7,uVar11);
        uVar7 = uVar7 + uVar11;
        iVar2 = iVar5 + -1;
        if ((!bVar12) && (uVar7 < uVar3)) {
          iVar2 = iVar5 + -2;
          uVar7 = uVar7 + uVar11;
        }
      }
      uVar6 = FUN_0002e048(uVar7 - uVar3,uVar9);
      FUN_0002e234(uVar7 - uVar3,uVar9);
      uVar10 = (uVar11 & 0xffff) * uVar6;
      uVar7 = uVar4 & 0xffff | extraout_r1_04 << 0x10;
      uVar9 = uVar6;
      if (uVar7 < uVar10) {
        bVar12 = CARRY4(uVar7,uVar11);
        uVar7 = uVar7 + uVar11;
        uVar9 = uVar6 - 1;
        if ((!bVar12) && (uVar7 < uVar10)) {
          uVar9 = uVar6 - 2;
          uVar7 = uVar7 + uVar11;
        }
      }
      uVar9 = uVar9 | iVar2 << 0x10;
      lVar1 = (ulonglong)(param_3 << iVar8) * (ulonglong)uVar9;
      uVar4 = (uint)((ulonglong)lVar1 >> 0x20);
      if (uVar4 <= uVar7 - uVar10) {
        uVar3 = 0;
        if (!(param_1 << iVar8 < (uint)lVar1 && uVar7 - uVar10 == uVar4)) goto LAB_0002dd0c;
      }
      return (ulonglong)(uVar9 - 1);
    }
    bVar13 = param_4 < param_2;
    bVar12 = param_4 == param_2;
    if (!bVar13) {
      bVar12 = param_3 == param_1;
    }
    bVar14 = param_3 < param_1;
    uVar3 = param_1;
    if ((!bVar13 && !bVar14) && !bVar12) {
      uVar3 = 0;
    }
    if ((bVar13 || bVar14) || bVar12) {
      param_1 = 1;
      uVar3 = 0;
    }
    uVar9 = param_1;
    if ((!bVar13 && !bVar14) && !bVar12) {
      uVar9 = uVar3;
    }
  }
LAB_0002dd0c:
  return CONCAT44(uVar3,uVar9);
}



//==== FUN_0002e048 @ 0002e048 size=492

ulonglong FUN_0002e048(uint param_1,uint param_2)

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
                    /* WARNING: Could not recover jumptable at 0x0002e07c. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    uVar34 = (*(code *)(iVar2 * 0xc + 0x2e084))();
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



//==== FUN_0002e234 @ 0002e234 size=32

void FUN_0002e234(undefined4 param_1,int param_2)

{
  if (param_2 == 0) {
    raise(8);
    return;
  }
  FUN_0002e048();
  return;
}



//==== FUN_0002e254 @ 0002e254 size=92

/* WARNING: Removing unreachable block (ram,0x0002e280) */

void FUN_0002e254(EVP_PKEY_CTX *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 *puVar2;
  
  _init(param_1);
  puVar2 = (undefined4 *)0x3e1c4;
  iVar1 = 0;
  do {
    iVar1 = iVar1 + 1;
    puVar2 = puVar2 + 1;
    (*(code *)*puVar2)(param_1,param_2,param_3,(code *)*puVar2,param_4);
  } while (iVar1 != 1);
  return;
}



//==== _fini @ 0002e2bc size=8

void _fini(void)

{
  return;
}



