// decompiled from: libsystemd-login.so.0.7.1 arch=ARM/little/32/v8
//==== _DT_INIT @ 360d1a14 size=12

void _DT_INIT(void)

{
  FUN_360d1d70();
  return;
}



//==== entry @ 360d1d40 size=36

void processEntry entry(void)

{
                    /* WARNING: Subroutine does not return */
  FUN_360d5c2c("p","src/shared/cgroup-util.c",0x61b,"cg_unescape");
}



//==== FUN_360d1d70 @ 360d1d70 size=40

/* WARNING: Removing unreachable block (ram,0x360d1d84) */

void FUN_360d1d70(void)

{
  __gmon_start__();
  return;
}



//==== FUN_360d1d94 @ 360d1d94 size=68

/* WARNING: Removing unreachable block (ram,0x360d1dc0) */
/* WARNING: Removing unreachable block (ram,0x360d1dcc) */
/* WARNING: Removing unreachable block (ram,0x360d1dd0) */

void FUN_360d1d94(void)

{
  return;
}



//==== _FINI_0 @ 360d1e44 size=84

void _FINI_0(void)

{
  if (DAT_360e4018 == '\0') {
    __cxa_finalize(DAT_360e4000);
    FUN_360d1d94();
    DAT_360e4018 = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 360d1eac size=136

/* WARNING: Removing unreachable block (ram,0x360d1e18) */
/* WARNING: Removing unreachable block (ram,0x360d1e24) */
/* WARNING: Removing unreachable block (ram,0x360d1e28) */
/* WARNING: Removing unreachable block (ram,0x360d1ecc) */
/* WARNING: Removing unreachable block (ram,0x360d1edc) */

void _INIT_0(void)

{
  return;
}



//==== sd_pid_get_session @ 360d2020 size=140

int sd_pid_get_session(int param_1,int param_2)

{
  int iVar1;
  void *local_14 [2];
  
  if ((param_1 < 0) || (param_2 == 0)) {
    return -0x16;
  }
  local_14[0] = (void *)0x0;
  if (param_2 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("session","src/shared/cgroup-util.c",0x5a2,"cg_pid_get_session");
  }
  iVar1 = FUN_360d70a4(param_1,0,local_14);
  if (-1 < iVar1) {
    iVar1 = FUN_360d6554(local_14[0],param_2);
  }
  free(local_14[0]);
  return iVar1;
}



//==== FUN_360d203c @ 360d203c size=148

void FUN_360d203c(int param_1,int *param_2)

{
  int iVar1;
  void *local_14 [2];
  
  if (param_2 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d8c18,"src/login/sd-login.c",0xd9,"file_of_session");
  }
  if (param_1 == 0) {
    iVar1 = sd_pid_get_session(0,local_14);
    if (iVar1 < 0) {
      return;
    }
    iVar1 = FUN_360d3a4c("/run/systemd/sessions/",local_14[0]);
    free(local_14[0]);
  }
  else {
    iVar1 = FUN_360d3a4c("/run/systemd/sessions/",param_1);
  }
  if (iVar1 != 0) {
    *param_2 = iVar1;
  }
  return;
}



//==== sd_pid_get_unit @ 360d21a0 size=140

int sd_pid_get_unit(int param_1,int param_2)

{
  int iVar1;
  void *local_14 [2];
  
  if ((param_1 < 0) || (param_2 == 0)) {
    return -0x16;
  }
  local_14[0] = (void *)0x0;
  if (param_2 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360da580,"src/shared/cgroup-util.c",0x519,"cg_pid_get_unit");
  }
  iVar1 = FUN_360d70a4(param_1,0,local_14);
  if (-1 < iVar1) {
    iVar1 = FUN_360d62a8(local_14[0],param_2);
  }
  free(local_14[0]);
  return iVar1;
}



//==== sd_pid_get_user_unit @ 360d21bc size=140

int sd_pid_get_user_unit(int param_1,int param_2)

{
  int iVar1;
  void *local_14 [2];
  
  if ((param_1 < 0) || (param_2 == 0)) {
    return -0x16;
  }
  local_14[0] = (void *)0x0;
  if (param_2 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360da580,"src/shared/cgroup-util.c",0x551,"cg_pid_get_user_unit");
  }
  iVar1 = FUN_360d70a4(param_1,0,local_14);
  if (-1 < iVar1) {
    iVar1 = FUN_360d6344(local_14[0],param_2);
  }
  free(local_14[0]);
  return iVar1;
}



//==== sd_pid_get_machine_name @ 360d21d8 size=140

int sd_pid_get_machine_name(int param_1,int param_2)

{
  int iVar1;
  void *local_14 [2];
  
  if ((param_1 < 0) || (param_2 == 0)) {
    return -0x16;
  }
  local_14[0] = (void *)0x0;
  if (param_2 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("machine","src/shared/cgroup-util.c",0x577,"cg_pid_get_machine_name");
  }
  iVar1 = FUN_360d70a4(param_1,0,local_14);
  if (-1 < iVar1) {
    iVar1 = FUN_360d6404(local_14[0],param_2);
  }
  free(local_14[0]);
  return iVar1;
}



//==== sd_pid_get_owner_uid @ 360d21f4 size=140

int sd_pid_get_owner_uid(int param_1,int param_2)

{
  int iVar1;
  void *local_14 [2];
  
  if ((param_1 < 0) || (param_2 == 0)) {
    return -0x16;
  }
  local_14[0] = (void *)0x0;
  if (param_2 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("uid","src/shared/cgroup-util.c",0x5c7,"cg_pid_get_owner_uid");
  }
  iVar1 = FUN_360d70a4(param_1,0,local_14);
  if (-1 < iVar1) {
    iVar1 = FUN_360d6650(local_14[0],param_2);
  }
  free(local_14[0]);
  return iVar1;
}



//==== sd_uid_get_state @ 360d2210 size=232

int sd_uid_get_state(undefined4 param_1,undefined4 *param_2)

{
  int iVar1;
  char *pcVar2;
  void *local_18;
  void *local_14;
  
  local_14 = (void *)0x0;
  if (param_2 == (undefined4 *)0x0) {
    return -0x16;
  }
  iVar1 = __asprintf_chk(&local_18,1,"/run/systemd/users/%lu",param_1);
  if (-1 < iVar1) {
    iVar1 = FUN_360d7d84(local_18,&DAT_360d8c14,"STATE",&local_14,0);
    free(local_18);
    if (iVar1 != -2) {
      if (iVar1 < 0) {
        free(local_14);
        return iVar1;
      }
      if (local_14 == (void *)0x0) {
        return -5;
      }
      *param_2 = local_14;
      return 0;
    }
    free(local_14);
    pcVar2 = malloc(8);
    if (pcVar2 != (char *)0x0) {
      builtin_strncpy(pcVar2,"offline",8);
      *param_2 = pcVar2;
      return 0;
    }
  }
  return -0xc;
}



//==== sd_uid_is_on_seat @ 360d2308 size=348

int sd_uid_is_on_seat(undefined4 param_1,int param_2,int param_3)

{
  void *__ptr;
  int iVar1;
  char *pcVar2;
  undefined4 local_28;
  char *local_24;
  void *local_20;
  size_t local_1c [2];
  
  local_24 = (char *)0x0;
  local_20 = (void *)0x0;
  if (param_3 == 0) {
    iVar1 = -0x16;
    __ptr = (void *)0x0;
    goto LAB_360d2410;
  }
  pcVar2 = "ACTIVE_UID";
  if (param_2 == 0) {
    pcVar2 = "UIDS";
  }
  __ptr = (void *)FUN_360d3a4c("/run/systemd/seats/",param_3);
  if (__ptr != (void *)0x0) {
    iVar1 = FUN_360d7d84(__ptr,&DAT_360d8c14,pcVar2,&local_20,0);
    if (iVar1 < 0) goto LAB_360d2410;
    if (local_20 == (void *)0x0) {
      iVar1 = -5;
      goto LAB_360d2410;
    }
    iVar1 = __asprintf_chk(&local_24,1,&DAT_360d91fc,param_1);
    if (-1 < iVar1) {
      local_28 = 0;
      pcVar2 = (char *)FUN_360d3888(local_20,local_1c,&DAT_360d8c84,&local_28);
      while (pcVar2 != (char *)0x0) {
        iVar1 = strncmp(local_24,pcVar2,local_1c[0]);
        if (iVar1 == 0) {
          iVar1 = 1;
          goto LAB_360d2410;
        }
        pcVar2 = (char *)FUN_360d3888(local_20,local_1c,&DAT_360d8c84,&local_28);
      }
      iVar1 = 0;
      goto LAB_360d2410;
    }
  }
  iVar1 = -0xc;
LAB_360d2410:
  free(__ptr);
  free(local_20);
  free(local_24);
  return iVar1;
}



//==== sd_uid_get_sessions @ 360d2480 size=336

int * sd_uid_get_sessions(undefined4 param_1,int param_2,int *param_3)

{
  int iVar1;
  int *piVar2;
  void *pvVar3;
  char *pcVar4;
  void *local_18;
  void *local_14;
  
  if (param_2 == 0) {
    pcVar4 = "ONLINE_SESSIONS";
  }
  else if (param_2 < 1) {
    pcVar4 = "SESSIONS";
  }
  else {
    pcVar4 = "ACTIVE_SESSIONS";
  }
  local_18 = (void *)0x0;
  local_14 = (void *)0x0;
  iVar1 = __asprintf_chk(&local_18,1,"/run/systemd/users/%lu",param_1);
  if (-1 < iVar1) {
    piVar2 = (int *)FUN_360d7d84(local_18,&DAT_360d8c14,pcVar4,&local_14,0);
    pvVar3 = local_14;
    if ((int)piVar2 < 0) {
      if (piVar2 == (int *)0xfffffffe) {
        if (param_3 != (int *)0x0) {
          *param_3 = 0;
          param_3 = (int *)0x0;
        }
      }
      else {
        param_3 = piVar2;
      }
      goto LAB_360d1f98;
    }
    if (local_14 == (void *)0x0) {
      if (param_3 == (int *)0x0) {
        pvVar3 = (void *)0x0;
      }
      else {
        *param_3 = 0;
        param_3 = (int *)0x0;
      }
      goto LAB_360d1f98;
    }
    iVar1 = FUN_360d49f0(local_14,&DAT_360da260);
    if (iVar1 != 0) {
      FUN_360d4c94();
      piVar2 = (int *)FUN_360d49bc(iVar1);
      if (param_3 == (int *)0x0) {
        FUN_360d4984(iVar1);
        pvVar3 = local_14;
        param_3 = piVar2;
      }
      else {
        *param_3 = iVar1;
        pvVar3 = local_14;
        param_3 = piVar2;
      }
      goto LAB_360d1f98;
    }
  }
  pvVar3 = local_14;
  param_3 = (int *)0xfffffff4;
LAB_360d1f98:
  free(pvVar3);
  free(local_18);
  return param_3;
}



//==== sd_uid_get_seats @ 360d24bc size=48

int * sd_uid_get_seats(undefined4 param_1,int param_2,int *param_3)

{
  int iVar1;
  int *piVar2;
  void *pvVar3;
  char *pcVar4;
  void *pvStack_18;
  void *pvStack_14;
  
  if (param_2 == 0) {
    pcVar4 = "ONLINE_SEATS";
  }
  else if (param_2 < 1) {
    pcVar4 = "SEATS";
  }
  else {
    pcVar4 = "ACTIVE_SEATS";
  }
  pvStack_18 = (void *)0x0;
  pvStack_14 = (void *)0x0;
  iVar1 = __asprintf_chk(&pvStack_18,1,"/run/systemd/users/%lu",param_1);
  if (-1 < iVar1) {
    piVar2 = (int *)FUN_360d7d84(pvStack_18,&DAT_360d8c14,pcVar4,&pvStack_14,0);
    pvVar3 = pvStack_14;
    if ((int)piVar2 < 0) {
      if (piVar2 == (int *)0xfffffffe) {
        if (param_3 != (int *)0x0) {
          *param_3 = 0;
          param_3 = (int *)0x0;
        }
      }
      else {
        param_3 = piVar2;
      }
      goto LAB_360d1f98;
    }
    if (pvStack_14 == (void *)0x0) {
      if (param_3 == (int *)0x0) {
        pvVar3 = (void *)0x0;
      }
      else {
        *param_3 = 0;
        param_3 = (int *)0x0;
      }
      goto LAB_360d1f98;
    }
    iVar1 = FUN_360d49f0(pvStack_14,&DAT_360da260);
    if (iVar1 != 0) {
      FUN_360d4c94();
      piVar2 = (int *)FUN_360d49bc(iVar1);
      if (param_3 == (int *)0x0) {
        FUN_360d4984(iVar1);
        pvVar3 = pvStack_14;
        param_3 = piVar2;
      }
      else {
        *param_3 = iVar1;
        pvVar3 = pvStack_14;
        param_3 = piVar2;
      }
      goto LAB_360d1f98;
    }
  }
  pvVar3 = pvStack_14;
  param_3 = (int *)0xfffffff4;
LAB_360d1f98:
  free(pvVar3);
  free(pvStack_18);
  return param_3;
}



//==== sd_session_is_active @ 360d24f8 size=148

int sd_session_is_active(undefined4 param_1)

{
  int iVar1;
  void *__ptr;
  void *local_18;
  void *local_14 [2];
  
  local_18 = (void *)0x0;
  local_14[0] = (void *)0x0;
  iVar1 = FUN_360d203c(param_1,&local_18);
  if (-1 < iVar1) {
    iVar1 = FUN_360d7d84(local_18,&DAT_360d8c14,"ACTIVE",local_14,0);
    __ptr = local_14[0];
    if (-1 < iVar1) {
      if (local_14[0] == (void *)0x0) {
        iVar1 = -5;
      }
      else {
        iVar1 = FUN_360d3624(local_14[0]);
      }
      goto LAB_360d255c;
    }
  }
  __ptr = local_14[0];
LAB_360d255c:
  free(__ptr);
  free(local_18);
  return iVar1;
}



//==== sd_session_get_state @ 360d2594 size=172

int sd_session_get_state(undefined4 param_1,int *param_2)

{
  int iVar1;
  void *local_18;
  void *local_14 [2];
  
  local_18 = (void *)0x0;
  local_14[0] = (void *)0x0;
  if (param_2 == (int *)0x0) {
    iVar1 = -0x16;
  }
  else {
    iVar1 = FUN_360d203c(param_1,&local_18);
    if ((-1 < iVar1) &&
       (iVar1 = FUN_360d7d84(local_18,&DAT_360d8c14,"STATE",local_14,0), -1 < iVar1)) {
      if (local_14[0] == (void *)0x0) {
        iVar1 = -5;
      }
      else {
        *param_2 = (int)local_14[0];
        iVar1 = 0;
        local_14[0] = (void *)0x0;
      }
    }
  }
  free(local_14[0]);
  free(local_18);
  return iVar1;
}



//==== sd_session_get_uid @ 360d2648 size=176

int sd_session_get_uid(undefined4 param_1,int param_2)

{
  int iVar1;
  void *local_18;
  void *local_14 [2];
  
  local_18 = (void *)0x0;
  local_14[0] = (void *)0x0;
  if (param_2 == 0) {
    iVar1 = -0x16;
  }
  else {
    iVar1 = FUN_360d203c(param_1,&local_18);
    if ((-1 < iVar1) &&
       (iVar1 = FUN_360d7d84(local_18,&DAT_360d8c14,&DAT_360d8ce8,local_14,0), -1 < iVar1)) {
      if (local_14[0] == (void *)0x0) {
        iVar1 = -5;
      }
      else {
        iVar1 = FUN_360d37ec(local_14[0],param_2);
      }
    }
  }
  free(local_14[0]);
  free(local_18);
  return iVar1;
}



//==== sd_session_get_seat @ 360d2700 size=16

int sd_session_get_seat(undefined4 param_1,undefined4 *param_2)

{
  int iVar1;
  void *pvStack_18;
  char *pcStack_14;
  
  pvStack_18 = (void *)0x0;
  pcStack_14 = (char *)0x0;
  if (param_2 == (undefined4 *)0x0) {
    iVar1 = -0x16;
  }
  else {
    iVar1 = FUN_360d203c(param_1,&pvStack_18);
    if ((-1 < iVar1) &&
       (iVar1 = FUN_360d7d84(pvStack_18,&DAT_360d8c14,&UNK_360d8cec,&pcStack_14,0), -1 < iVar1)) {
      if ((pcStack_14 == (char *)0x0) || (*pcStack_14 == '\0')) {
        iVar1 = -2;
      }
      else {
        *param_2 = pcStack_14;
        iVar1 = 0;
        pcStack_14 = (char *)0x0;
      }
    }
  }
  free(pcStack_14);
  free(pvStack_18);
  return iVar1;
}



//==== FUN_360d2714 @ 360d2714 size=172

void FUN_360d2714(void *param_1,int *param_2)

{
  int iVar1;
  void *local_14 [2];
  
  if (param_2 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d8c18,"src/login/sd-login.c",0x168,"file_of_seat");
  }
  if (param_1 == (void *)0x0) {
    local_14[0] = param_1;
    iVar1 = sd_session_get_seat(0,local_14);
    if (iVar1 < 0) {
      free(local_14[0]);
      return;
    }
    iVar1 = FUN_360d3a4c("/run/systemd/seats/",local_14[0]);
    free(local_14[0]);
  }
  else {
    iVar1 = FUN_360d3a4c("/run/systemd/seats/",param_1);
  }
  if (iVar1 != 0) {
    *param_2 = iVar1;
  }
  return;
}



//==== sd_session_get_tty @ 360d2874 size=16

int sd_session_get_tty(undefined4 param_1,undefined4 *param_2)

{
  int iVar1;
  void *pvStack_18;
  char *pcStack_14;
  
  pvStack_18 = (void *)0x0;
  pcStack_14 = (char *)0x0;
  if (param_2 == (undefined4 *)0x0) {
    iVar1 = -0x16;
  }
  else {
    iVar1 = FUN_360d203c(param_1,&pvStack_18);
    if ((-1 < iVar1) &&
       (iVar1 = FUN_360d7d84(pvStack_18,&DAT_360d8c14,&UNK_360d8d2c,&pcStack_14,0), -1 < iVar1)) {
      if ((pcStack_14 == (char *)0x0) || (*pcStack_14 == '\0')) {
        iVar1 = -2;
      }
      else {
        *param_2 = pcStack_14;
        iVar1 = 0;
        pcStack_14 = (char *)0x0;
      }
    }
  }
  free(pcStack_14);
  free(pvStack_18);
  return iVar1;
}



//==== sd_session_get_service @ 360d2888 size=16

int sd_session_get_service(undefined4 param_1,undefined4 *param_2)

{
  int iVar1;
  void *pvStack_18;
  char *pcStack_14;
  
  pvStack_18 = (void *)0x0;
  pcStack_14 = (char *)0x0;
  if (param_2 == (undefined4 *)0x0) {
    iVar1 = -0x16;
  }
  else {
    iVar1 = FUN_360d203c(param_1,&pvStack_18);
    if ((-1 < iVar1) &&
       (iVar1 = FUN_360d7d84(pvStack_18,&DAT_360d8c14,"SERVICE",&pcStack_14,0), -1 < iVar1)) {
      if ((pcStack_14 == (char *)0x0) || (*pcStack_14 == '\0')) {
        iVar1 = -2;
      }
      else {
        *param_2 = pcStack_14;
        iVar1 = 0;
        pcStack_14 = (char *)0x0;
      }
    }
  }
  free(pcStack_14);
  free(pvStack_18);
  return iVar1;
}



//==== sd_session_get_type @ 360d289c size=200

int sd_session_get_type(undefined4 param_1,undefined4 *param_2)

{
  int iVar1;
  void *local_18;
  char *local_14;
  
  local_18 = (void *)0x0;
  local_14 = (char *)0x0;
  if (param_2 == (undefined4 *)0x0) {
    iVar1 = -0x16;
  }
  else {
    iVar1 = FUN_360d203c(param_1,&local_18);
    if ((-1 < iVar1) &&
       (iVar1 = FUN_360d7d84(local_18,&DAT_360d8c14,&DAT_360d8cfc,&local_14,0), -1 < iVar1)) {
      if ((local_14 == (char *)0x0) || (*local_14 == '\0')) {
        iVar1 = -2;
      }
      else {
        *param_2 = local_14;
        iVar1 = 0;
        local_14 = (char *)0x0;
      }
    }
  }
  free(local_14);
  free(local_18);
  return iVar1;
}



//==== sd_session_get_class @ 360d28b0 size=16

int sd_session_get_class(undefined4 param_1,undefined4 *param_2)

{
  int iVar1;
  void *pvStack_18;
  char *pcStack_14;
  
  pvStack_18 = (void *)0x0;
  pcStack_14 = (char *)0x0;
  if (param_2 == (undefined4 *)0x0) {
    iVar1 = -0x16;
  }
  else {
    iVar1 = FUN_360d203c(param_1,&pvStack_18);
    if ((-1 < iVar1) &&
       (iVar1 = FUN_360d7d84(pvStack_18,&DAT_360d8c14,"CLASS",&pcStack_14,0), -1 < iVar1)) {
      if ((pcStack_14 == (char *)0x0) || (*pcStack_14 == '\0')) {
        iVar1 = -2;
      }
      else {
        *param_2 = pcStack_14;
        iVar1 = 0;
        pcStack_14 = (char *)0x0;
      }
    }
  }
  free(pcStack_14);
  free(pvStack_18);
  return iVar1;
}



//==== sd_session_get_display @ 360d28c4 size=16

int sd_session_get_display(undefined4 param_1,undefined4 *param_2)

{
  int iVar1;
  void *pvStack_18;
  char *pcStack_14;
  
  pvStack_18 = (void *)0x0;
  pcStack_14 = (char *)0x0;
  if (param_2 == (undefined4 *)0x0) {
    iVar1 = -0x16;
  }
  else {
    iVar1 = FUN_360d203c(param_1,&pvStack_18);
    if ((-1 < iVar1) &&
       (iVar1 = FUN_360d7d84(pvStack_18,&DAT_360d8c14,"DISPLAY",&pcStack_14,0), -1 < iVar1)) {
      if ((pcStack_14 == (char *)0x0) || (*pcStack_14 == '\0')) {
        iVar1 = -2;
      }
      else {
        *param_2 = pcStack_14;
        iVar1 = 0;
        pcStack_14 = (char *)0x0;
      }
    }
  }
  free(pcStack_14);
  free(pvStack_18);
  return iVar1;
}



//==== sd_seat_get_active @ 360d28d8 size=308

int sd_seat_get_active(undefined4 param_1,int *param_2,int param_3)

{
  int iVar1;
  void *local_1c;
  void *local_18;
  void *local_14;
  
  local_1c = (void *)0x0;
  local_18 = (void *)0x0;
  local_14 = (void *)0x0;
  if (param_2 == (int *)0x0 && param_3 == 0) {
    iVar1 = -0x16;
  }
  else {
    iVar1 = FUN_360d2714(param_1,&local_1c);
    if ((-1 < iVar1) &&
       (iVar1 = FUN_360d7d84(local_1c,&DAT_360d8c14,"ACTIVE",&local_18,"ACTIVE_UID",&local_14,
                             param_2 == (int *)0x0 && param_3 == 0), -1 < iVar1)) {
      if ((param_2 == (int *)0x0) || (local_18 != (void *)0x0)) {
        if (param_3 != 0) {
          if (local_14 == (void *)0x0) {
            iVar1 = -2;
            goto LAB_360d29cc;
          }
          iVar1 = FUN_360d37ec(local_14,param_3);
          if (iVar1 < 0) goto LAB_360d29cc;
        }
        if ((param_2 == (int *)0x0) || (local_18 == (void *)0x0)) {
          iVar1 = 0;
        }
        else {
          *param_2 = (int)local_18;
          local_18 = (void *)0x0;
          iVar1 = 0;
        }
      }
      else {
        iVar1 = -2;
      }
    }
  }
LAB_360d29cc:
  free(local_14);
  free(local_18);
  free(local_1c);
  return iVar1;
}



//==== sd_seat_get_sessions @ 360d2a18 size=652

int sd_seat_get_sessions(undefined4 param_1,int *param_2,undefined4 *param_3,int *param_4)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  void *__ptr;
  void *__ptr_00;
  int iVar4;
  void *local_50;
  void *local_3c;
  void *local_38;
  void *local_34;
  int local_30;
  undefined4 local_2c [2];
  
  __ptr_00 = (void *)0x0;
  local_3c = (void *)0x0;
  local_38 = (void *)0x0;
  local_34 = (void *)0x0;
  iVar1 = FUN_360d2714(param_1,&local_3c);
  if ((iVar1 < 0) ||
     (iVar1 = FUN_360d7d84(local_3c,&DAT_360d8c14,"SESSIONS",&local_38,"ACTIVE_SESSIONS",&local_34,0
                          ), iVar1 < 0)) {
    iVar2 = 0;
    goto LAB_360d2b58;
  }
  if (local_38 != (void *)0x0) {
    iVar2 = FUN_360d49f0(local_38,&DAT_360da260);
    if (iVar2 != 0) goto LAB_360d2aa8;
    __ptr_00 = (void *)0x0;
    goto LAB_360d2c58;
  }
  iVar2 = 0;
LAB_360d2aa8:
  if (param_3 == (undefined4 *)0x0) {
    __ptr_00 = (void *)0x0;
    local_50 = (void *)0x0;
  }
  else if (local_34 == (void *)0x0) {
    local_50 = local_34;
    __ptr_00 = (void *)0x0;
  }
  else {
    local_50 = (void *)0x0;
    local_30 = 0;
    iVar1 = FUN_360d3888(local_34,local_2c,&DAT_360d8c84,&local_30);
    if (iVar1 == 0) {
      __ptr_00 = (void *)0x0;
      local_50 = (void *)0x0;
    }
    else {
      do {
        iVar1 = FUN_360d3888(local_34,local_2c,&DAT_360d8c84,&local_30);
        local_50 = (void *)((int)local_50 + 1);
      } while (iVar1 != 0);
      if (local_50 != (void *)0x0) {
        uVar3 = FUN_360d7dd8(0xffffffff,local_50);
        if (uVar3 < 4) {
          __ptr_00 = (void *)0x0;
        }
        else {
          __ptr_00 = malloc((int)local_50 * 4);
          if (__ptr_00 != (void *)0x0) {
            local_30 = iVar1;
            iVar1 = FUN_360d3888(local_34,local_2c,&DAT_360d8c84,&local_30);
            if (iVar1 != 0) {
              iVar4 = 0;
              do {
                __ptr = (void *)__strndup(iVar1,local_2c[0]);
                if (__ptr == (void *)0x0) goto LAB_360d2c58;
                iVar1 = FUN_360d37ec(__ptr,(void *)((int)__ptr_00 + iVar4 * 4));
                if (-1 < iVar1) {
                  iVar4 = iVar4 + 1;
                }
                free(__ptr);
                iVar1 = FUN_360d3888(local_34,local_2c,&DAT_360d8c84,&local_30);
              } while (iVar1 != 0);
            }
            goto LAB_360d2b20;
          }
        }
LAB_360d2c58:
        iVar1 = -0xc;
        goto LAB_360d2b58;
      }
      __ptr_00 = (void *)0x0;
    }
  }
LAB_360d2b20:
  iVar1 = FUN_360d49bc(iVar2);
  if (param_2 != (int *)0x0) {
    *param_2 = iVar2;
    iVar2 = 0;
  }
  if (param_3 != (undefined4 *)0x0) {
    *param_3 = __ptr_00;
    __ptr_00 = (void *)0x0;
  }
  if (param_4 != (int *)0x0) {
    *param_4 = (int)local_50;
  }
LAB_360d2b58:
  free(__ptr_00);
  FUN_360d4984(iVar2);
  free(local_34);
  free(local_38);
  free(local_3c);
  return iVar1;
}



//==== sd_seat_can_multi_session @ 360d2cbc size=12

int sd_seat_can_multi_session(undefined4 param_1)

{
  int iVar1;
  void *__ptr;
  void *pvStack_18;
  void *apvStack_14 [2];
  
  pvStack_18 = (void *)0x0;
  apvStack_14[0] = (void *)0x0;
  iVar1 = FUN_360d2714(param_1,&pvStack_18);
  if (-1 < iVar1) {
    iVar1 = FUN_360d7d84(pvStack_18,&DAT_360d8c14,"CAN_MULTI_SESSION",apvStack_14,0);
    __ptr = apvStack_14[0];
    if (-1 < iVar1) {
      if (apvStack_14[0] == (void *)0x0) {
        iVar1 = 0;
      }
      else {
        iVar1 = FUN_360d3624(apvStack_14[0]);
      }
      goto LAB_360d283c;
    }
  }
  __ptr = apvStack_14[0];
LAB_360d283c:
  free(__ptr);
  free(pvStack_18);
  return iVar1;
}



//==== sd_seat_can_tty @ 360d2ccc size=12

int sd_seat_can_tty(undefined4 param_1)

{
  int iVar1;
  void *__ptr;
  void *pvStack_18;
  void *apvStack_14 [2];
  
  pvStack_18 = (void *)0x0;
  apvStack_14[0] = (void *)0x0;
  iVar1 = FUN_360d2714(param_1,&pvStack_18);
  if (-1 < iVar1) {
    iVar1 = FUN_360d7d84(pvStack_18,&DAT_360d8c14,&UNK_360d8d28,apvStack_14,0);
    __ptr = apvStack_14[0];
    if (-1 < iVar1) {
      if (apvStack_14[0] == (void *)0x0) {
        iVar1 = 0;
      }
      else {
        iVar1 = FUN_360d3624(apvStack_14[0]);
      }
      goto LAB_360d283c;
    }
  }
  __ptr = apvStack_14[0];
LAB_360d283c:
  free(__ptr);
  free(pvStack_18);
  return iVar1;
}



//==== sd_seat_can_graphical @ 360d2cdc size=168

int sd_seat_can_graphical(undefined4 param_1)

{
  int iVar1;
  void *__ptr;
  void *local_18;
  void *local_14 [2];
  
  local_18 = (void *)0x0;
  local_14[0] = (void *)0x0;
  iVar1 = FUN_360d2714(param_1,&local_18);
  if (-1 < iVar1) {
    iVar1 = FUN_360d7d84(local_18,&DAT_360d8c14,"CAN_GRAPHICAL",local_14,0);
    __ptr = local_14[0];
    if (-1 < iVar1) {
      if (local_14[0] == (void *)0x0) {
        iVar1 = 0;
      }
      else {
        iVar1 = FUN_360d3624(local_14[0]);
      }
      goto LAB_360d283c;
    }
  }
  __ptr = local_14[0];
LAB_360d283c:
  free(__ptr);
  free(local_18);
  return iVar1;
}



//==== sd_get_seats @ 360d2cec size=16

/* WARNING: Removing unreachable block (ram,0x360d3fac) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void sd_get_seats(undefined4 *param_1)

{
  DIR *__dirp;
  int iVar1;
  dirent64 *pdVar2;
  int iVar3;
  void *pvVar4;
  int *piVar5;
  uint uVar6;
  void *__ptr;
  uint uVar7;
  dirent64 *pdStack_14c;
  dirent64 dStack_148;
  int iStack_2c;
  
  iStack_2c = _DAT_6b04cf44;
  __dirp = opendir("/run/systemd/seats/");
  if (__dirp != (DIR *)0x0) {
    uVar7 = 0;
    uVar6 = 0;
    __ptr = (void *)0x0;
LAB_360d3e58:
    do {
      iVar1 = readdir64_r(__dirp,&dStack_148,&pdStack_14c);
      if (iVar1 != 0) goto LAB_360d3f10;
      if (pdStack_14c == (dirent64 *)0x0) {
        closedir(__dirp);
        goto LAB_360d3f24;
      }
      FUN_360d3cd8();
      pdVar2 = pdStack_14c;
      iVar1 = FUN_360d3c64(pdStack_14c);
      if (iVar1 != 0) {
        if (param_1 == (undefined4 *)0x0) {
          uVar6 = uVar6 + 1;
          goto LAB_360d3e58;
        }
        if (uVar6 < uVar7) {
          pvVar4 = __ptr;
LAB_360d3eac:
          iVar1 = uVar6 * 4;
          iVar3 = __strdup(pdVar2->d_name);
          *(int *)((int)pvVar4 + uVar6 * 4) = iVar3;
          __ptr = pvVar4;
          if (iVar3 != 0) {
            uVar6 = uVar6 + 1;
            *(undefined4 *)((int)pvVar4 + iVar1 + 4) = 0;
            goto LAB_360d3e58;
          }
        }
        else {
          uVar7 = uVar6 * 2;
          if ((int)uVar7 < 0x10) {
            uVar7 = 0x10;
          }
          pvVar4 = realloc(__ptr,uVar7 << 2);
          if (pvVar4 != (void *)0x0) {
            if (uVar7 <= uVar6) {
                    /* WARNING: Subroutine does not return */
              FUN_360d5c2c("(unsigned) r < n","src/shared/util.c",0x116d,"get_files_in_directory");
            }
            pdVar2 = pdStack_14c;
            goto LAB_360d3eac;
          }
        }
        uVar6 = 0xfffffff4;
        closedir(__dirp);
        goto LAB_360d3f6c;
      }
    } while( true );
  }
  piVar5 = __errno_location();
  uVar6 = -*piVar5;
LAB_360d3f34:
  if (iStack_2c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar6);
  }
  return;
LAB_360d3f10:
  uVar6 = -iVar1;
  closedir(__dirp);
  if ((int)uVar6 < 0) {
LAB_360d3f6c:
    FUN_360d4984(__ptr);
  }
  else {
LAB_360d3f24:
    if (param_1 != (undefined4 *)0x0) {
      *param_1 = __ptr;
    }
  }
  goto LAB_360d3f34;
}



//==== sd_get_sessions @ 360d2d00 size=472

/* WARNING: Removing unreachable block (ram,0x360d3fac) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void sd_get_sessions(undefined4 *param_1)

{
  DIR *__dirp;
  int iVar1;
  dirent64 *pdVar2;
  int iVar3;
  void *pvVar4;
  int *piVar5;
  uint uVar6;
  void *__ptr;
  uint uVar7;
  dirent64 *local_14c;
  dirent64 dStack_148;
  int local_2c;
  
  local_2c = _DAT_6b04cf44;
  __dirp = opendir("/run/systemd/sessions/");
  if (__dirp != (DIR *)0x0) {
    uVar7 = 0;
    uVar6 = 0;
    __ptr = (void *)0x0;
LAB_360d3e58:
    do {
      iVar1 = readdir64_r(__dirp,&dStack_148,&local_14c);
      if (iVar1 != 0) goto LAB_360d3f10;
      if (local_14c == (dirent64 *)0x0) {
        closedir(__dirp);
        goto LAB_360d3f24;
      }
      FUN_360d3cd8();
      pdVar2 = local_14c;
      iVar1 = FUN_360d3c64(local_14c);
      if (iVar1 != 0) {
        if (param_1 == (undefined4 *)0x0) {
          uVar6 = uVar6 + 1;
          goto LAB_360d3e58;
        }
        if (uVar6 < uVar7) {
          pvVar4 = __ptr;
LAB_360d3eac:
          iVar1 = uVar6 * 4;
          iVar3 = __strdup(pdVar2->d_name);
          *(int *)((int)pvVar4 + uVar6 * 4) = iVar3;
          __ptr = pvVar4;
          if (iVar3 != 0) {
            uVar6 = uVar6 + 1;
            *(undefined4 *)((int)pvVar4 + iVar1 + 4) = 0;
            goto LAB_360d3e58;
          }
        }
        else {
          uVar7 = uVar6 * 2;
          if ((int)uVar7 < 0x10) {
            uVar7 = 0x10;
          }
          pvVar4 = realloc(__ptr,uVar7 << 2);
          if (pvVar4 != (void *)0x0) {
            if (uVar7 <= uVar6) {
                    /* WARNING: Subroutine does not return */
              FUN_360d5c2c("(unsigned) r < n","src/shared/util.c",0x116d,"get_files_in_directory");
            }
            pdVar2 = local_14c;
            goto LAB_360d3eac;
          }
        }
        uVar6 = 0xfffffff4;
        closedir(__dirp);
        goto LAB_360d3f6c;
      }
    } while( true );
  }
  piVar5 = __errno_location();
  uVar6 = -*piVar5;
LAB_360d3f34:
  if (local_2c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar6);
  }
  return;
LAB_360d3f10:
  uVar6 = -iVar1;
  closedir(__dirp);
  if ((int)uVar6 < 0) {
LAB_360d3f6c:
    FUN_360d4984(__ptr);
  }
  else {
LAB_360d3f24:
    if (param_1 != (undefined4 *)0x0) {
      *param_1 = __ptr;
    }
  }
  goto LAB_360d3f34;
}



//==== sd_get_uids @ 360d2d14 size=404

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void sd_get_uids(undefined4 *param_1)

{
  dirent64 *pdVar1;
  DIR *__dirp;
  int iVar2;
  void *pvVar3;
  int *piVar4;
  uint uVar5;
  void *__ptr;
  uint uVar6;
  dirent64 *local_150;
  undefined4 local_14c;
  dirent64 dStack_148;
  int local_2c;
  
  local_2c = _DAT_6b04cf44;
  __dirp = opendir("/run/systemd/users/");
  if (__dirp == (DIR *)0x0) {
    piVar4 = __errno_location();
    uVar5 = -*piVar4;
  }
  else {
    uVar6 = 0;
    uVar5 = 0;
    __ptr = (void *)0x0;
    while (iVar2 = readdir64_r(__dirp,&dStack_148,&local_150), iVar2 == 0) {
      if (local_150 == (dirent64 *)0x0) {
        if (param_1 != (undefined4 *)0x0) {
          *param_1 = __ptr;
          __ptr = (void *)0x0;
        }
        goto LAB_360d2e28;
      }
      FUN_360d3cd8(__dirp);
      pdVar1 = local_150;
      iVar2 = FUN_360d3c64(local_150);
      if (iVar2 != 0) {
        iVar2 = FUN_360d37ec(pdVar1->d_name,&local_14c);
        if (-1 < iVar2) {
          if (param_1 == (undefined4 *)0x0) {
            uVar5 = uVar5 + 1;
          }
          else {
            pvVar3 = __ptr;
            if (uVar6 <= uVar5) {
              uVar6 = uVar5 * 2;
              if ((int)uVar6 < 0x10) {
                uVar6 = 0x10;
              }
              pvVar3 = realloc(__ptr,uVar6 << 2);
              if (pvVar3 == (void *)0x0) {
                uVar5 = 0xfffffff4;
                goto LAB_360d2e28;
              }
              if (uVar6 <= uVar5) {
                    /* WARNING: Subroutine does not return */
                FUN_360d5c2c("(unsigned) r < n","src/login/sd-login.c",0x244,"sd_get_uids");
              }
            }
            *(undefined4 *)((int)pvVar3 + uVar5 * 4) = local_14c;
            uVar5 = uVar5 + 1;
            __ptr = pvVar3;
          }
        }
      }
    }
    uVar5 = -iVar2;
LAB_360d2e28:
    free(__ptr);
    closedir(__dirp);
  }
  if (local_2c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar5);
  }
  return;
}



//==== sd_get_machine_names @ 360d2ec0 size=224

int sd_get_machine_names(undefined4 *param_1)

{
  int iVar1;
  int iVar2;
  DIR *local_28;
  undefined4 local_24;
  void *local_20;
  void *local_1c [2];
  
  local_20 = (void *)0x0;
  local_28 = (DIR *)0x0;
  local_24 = 0;
  iVar1 = FUN_360d6f0c(0);
  if ((-1 < iVar1) && (iVar1 = FUN_360d6a80("name=systemd",local_20,&local_28), -1 < iVar1)) {
    iVar1 = 0;
    do {
      iVar2 = FUN_360d5f80(local_28,local_1c);
      if (iVar2 < 1) {
        if (iVar2 == 0) {
          if (param_1 != (undefined4 *)0x0) {
            *param_1 = local_24;
            local_24 = 0;
          }
        }
        else {
          iVar1 = iVar2;
        }
        goto LAB_360d2f64;
      }
      iVar1 = iVar1 + 1;
      iVar2 = FUN_360d4b50(&local_24,local_1c[0]);
    } while (-1 < iVar2);
    iVar1 = -0xc;
    free(local_1c[0]);
  }
LAB_360d2f64:
  free(local_20);
  FUN_360d4984(local_24);
  if (local_28 != (DIR *)0x0) {
    closedir(local_28);
  }
  return iVar1;
}



//==== sd_login_monitor_new @ 360d2fa4 size=612

int sd_login_monitor_new(char *param_1,int *param_2)

{
  bool bVar1;
  int __fd;
  int iVar2;
  int *piVar3;
  void *local_20;
  char *local_1c [2];
  
  if (param_2 == (int *)0x0) {
    return -0x16;
  }
  __fd = inotify_init1(0x80800);
  if (__fd < 0) goto LAB_360d3180;
  if (param_1 == (char *)0x0) {
    iVar2 = inotify_add_watch(__fd,"/run/systemd/seats/",0x280);
    if (-1 < iVar2) goto LAB_360d3028;
LAB_360d3178:
    FUN_360d35d0(__fd);
LAB_360d3180:
    piVar3 = __errno_location();
    return -*piVar3;
  }
  iVar2 = strcmp(param_1,"seat");
  if (iVar2 == 0) {
    iVar2 = inotify_add_watch(__fd,"/run/systemd/seats/",0x280);
    if (iVar2 < 0) goto LAB_360d3178;
    bVar1 = true;
  }
  else {
    bVar1 = false;
  }
  iVar2 = strcmp(param_1,"session");
  if (iVar2 == 0) {
LAB_360d3028:
    iVar2 = inotify_add_watch(__fd,"/run/systemd/sessions/",0x280);
    if (iVar2 < 0) goto LAB_360d3178;
    if (param_1 != (char *)0x0) {
      bVar1 = true;
      goto LAB_360d3050;
    }
    iVar2 = inotify_add_watch(__fd,"/run/systemd/users/",0x280);
    if (iVar2 < 0) goto LAB_360d3178;
  }
  else {
LAB_360d3050:
    if ((((*param_1 == 'u') && (param_1[1] == 'i')) && (param_1[2] == 'd')) && (param_1[3] == '\0'))
    {
      iVar2 = inotify_add_watch(__fd,"/run/systemd/users/",0x280);
      if (iVar2 < 0) goto LAB_360d3178;
      if ((param_1 != (char *)0x0) && (iVar2 = strcmp(param_1,"machine"), iVar2 != 0))
      goto LAB_360d3148;
    }
    else {
      iVar2 = strcmp(param_1,"machine");
      if (iVar2 != 0) {
        if (!bVar1) {
          FUN_360d3574(__fd);
          return -0x16;
        }
        goto LAB_360d3148;
      }
    }
  }
  local_20 = (void *)0x0;
  local_1c[0] = (char *)0x0;
  iVar2 = FUN_360d6f0c(0,&local_20);
  if ((-1 < iVar2) && (iVar2 = FUN_360d69a8("name=systemd",local_20,0,local_1c), -1 < iVar2)) {
    iVar2 = inotify_add_watch(__fd,local_1c[0],0x380);
    if (-1 < iVar2) {
      free(local_1c[0]);
      free(local_20);
LAB_360d3148:
      *param_2 = __fd + 1;
      return 0;
    }
    FUN_360d35d0(__fd);
    piVar3 = __errno_location();
    iVar2 = -*piVar3;
  }
  free(local_1c[0]);
  free(local_20);
  return iVar2;
}



//==== sd_login_monitor_unref @ 360d3230 size=28

undefined4 sd_login_monitor_unref(int param_1)

{
  if (param_1 != 0) {
    FUN_360d3574(param_1 + -1);
  }
  return 0;
}



//==== sd_login_monitor_flush @ 360d324c size=236

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int sd_login_monitor_flush(int param_1)

{
  int iVar1;
  ssize_t sVar2;
  int *piVar3;
  pollfd pStack_824;
  undefined1 auStack_81c [2048];
  int local_1c;
  
  if (param_1 == 0) {
    return -0x16;
  }
  local_1c = _DAT_6b04cf44;
  pStack_824.events = 1;
  pStack_824.revents = 0;
  pStack_824.fd = param_1 + -1;
LAB_360d3bc8:
  while( true ) {
    iVar1 = poll(&pStack_824,1,0);
    if (-1 < iVar1) break;
    piVar3 = __errno_location();
    iVar1 = *piVar3;
    if (iVar1 != 4) {
LAB_360d3c18:
      iVar1 = -iVar1;
LAB_360d3c1c:
      if (local_1c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail(iVar1);
      }
      return iVar1;
    }
  }
  if (iVar1 != 0) {
    sVar2 = read(param_1 + -1,auStack_81c,0x800);
    if (sVar2 < 0) {
      piVar3 = __errno_location();
      iVar1 = *piVar3;
      if (iVar1 != 4) {
        if (iVar1 == 0xb) {
          iVar1 = 0;
          goto LAB_360d3c1c;
        }
        goto LAB_360d3c18;
      }
      goto LAB_360d3bc8;
    }
    if (sVar2 != 0) goto LAB_360d3bc8;
  }
  iVar1 = 0;
  goto LAB_360d3c1c;
}



//==== sd_login_monitor_get_fd @ 360d3264 size=16

int sd_login_monitor_get_fd(int param_1)

{
  if (param_1 == 0) {
    param_1 = -0x16;
  }
  else {
    param_1 = param_1 + -1;
  }
  return param_1;
}



//==== sd_login_monitor_get_events @ 360d3274 size=16

undefined4 sd_login_monitor_get_events(int param_1)

{
  undefined4 uVar1;
  
  if (param_1 == 0) {
    uVar1 = 0xffffffea;
  }
  else {
    uVar1 = 1;
  }
  return uVar1;
}



//==== sd_login_monitor_get_timeout @ 360d3284 size=40

undefined4 sd_login_monitor_get_timeout(int param_1,undefined8 *param_2)

{
  if ((param_1 == 0) || (param_2 == (undefined8 *)0x0)) {
    return 0xffffffea;
  }
  *param_2 = 0xffffffffffffffff;
  return 0;
}



//==== FUN_360d32ac @ 360d32ac size=172

char * FUN_360d32ac(char *param_1,char *param_2)

{
  size_t sVar1;
  size_t __n;
  int iVar2;
  
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("s","src/shared/util.c",0x71,"endswith");
  }
  if (param_2 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("postfix","src/shared/util.c",0x72,"endswith");
  }
  sVar1 = strlen(param_1);
  __n = strlen(param_2);
  if (__n == 0) {
    return param_1 + sVar1;
  }
  if (sVar1 < __n) {
    return (char *)0x0;
  }
  param_1 = param_1 + (sVar1 - __n);
  iVar2 = memcmp(param_1,param_2,__n);
  if (iVar2 != 0) {
    param_1 = (char *)0x0;
  }
  return param_1;
}



//==== FUN_360d34b8 @ 360d34b8 size=164

char * FUN_360d34b8(char *param_1,char *param_2,undefined4 param_3,undefined4 param_4)

{
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("s","src/shared/util.c",0x86,"startswith",param_4);
  }
  if (param_2 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("prefix","src/shared/util.c",0x87,"startswith",param_4);
  }
  if (*param_2 == '\0') {
    return param_1;
  }
  if (*param_1 == *param_2) {
    do {
      param_1 = param_1 + 1;
      param_2 = param_2 + 1;
      if (*param_2 == '\0') {
        return param_1;
      }
    } while (*param_1 == *param_2);
  }
  return (char *)0x0;
}



//==== FUN_360d3574 @ 360d3574 size=80

int FUN_360d3574(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int *piVar2;
  
  if (param_1 < 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("fd >= 0","src/shared/util.c",0xbe,"close_nointr",param_4);
  }
  iVar1 = close(param_1);
  if (-1 < iVar1) {
    return iVar1;
  }
  piVar2 = __errno_location();
  if (*piVar2 == 4) {
    iVar1 = 0;
  }
  else {
    iVar1 = -*piVar2;
  }
  return iVar1;
}



//==== FUN_360d35d0 @ 360d35d0 size=72

void FUN_360d35d0(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int *piVar1;
  int iVar2;
  int iVar3;
  
  piVar1 = __errno_location();
  iVar3 = *piVar1;
  iVar2 = FUN_360d3574(param_1);
  if (iVar2 != 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("close_nointr(fd) == 0","src/shared/util.c",0xd7,"close_nointr_nofail",param_4);
  }
  *piVar1 = iVar3;
  return;
}



//==== FUN_360d3624 @ 360d3624 size=192

undefined4 FUN_360d3624(byte *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  byte bVar1;
  int iVar2;
  undefined4 uVar3;
  
  if (param_1 == (byte *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d8f1c,"src/shared/util.c",0xef,"parse_boolean",param_4);
  }
  bVar1 = *param_1;
  if ((((bVar1 == 0x31) && (param_1[1] == 0)) || ((bVar1 & 0xdf) == 0x59)) ||
     (((bVar1 & 0xdf) == 0x54 || (iVar2 = strcasecmp((char *)param_1,"on"), iVar2 == 0)))) {
    return 1;
  }
  if ((bVar1 == 0x30) && (param_1[1] == 0)) {
    return 0;
  }
  if ((bVar1 & 0xd7) == 0x46) {
    return 0;
  }
  iVar2 = strcasecmp((char *)param_1,"off");
  uVar3 = 0;
  if (iVar2 != 0) {
    uVar3 = 0xffffffea;
  }
  return uVar3;
}



//==== FUN_360d36f8 @ 360d36f8 size=220

int FUN_360d36f8(char *param_1,ulong *param_2)

{
  int *piVar1;
  ulong uVar2;
  int iVar3;
  char *local_1c [2];
  
  local_1c[0] = (char *)0x0;
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("s","src/shared/util.c",0x12a,"safe_atou");
  }
  if (param_2 == (ulong *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("ret_u","src/shared/util.c",299,"safe_atou");
  }
  piVar1 = __errno_location();
  *piVar1 = 0;
  uVar2 = strtoul(param_1,local_1c,0);
  if ((local_1c[0] == (char *)0x0) || (param_1 == local_1c[0])) {
    iVar3 = *piVar1;
  }
  else {
    iVar3 = *piVar1;
    if ((*local_1c[0] == '\0') && (iVar3 == 0)) {
      *param_2 = uVar2;
      return 0;
    }
  }
  if (iVar3 < 1) {
    iVar3 = -0x16;
  }
  else {
    iVar3 = -iVar3;
  }
  return iVar3;
}



//==== FUN_360d37ec @ 360d37ec size=132

int FUN_360d37ec(int param_1,undefined4 *param_2)

{
  int iVar1;
  undefined4 local_14 [2];
  
  local_14[0] = 0;
  if (param_1 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("s","src/shared/util.c",0x116,"parse_uid");
  }
  if (param_2 == (undefined4 *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("ret_uid","src/shared/util.c",0x117,"parse_uid");
  }
  iVar1 = FUN_360d36f8(param_1,local_14);
  if (-1 < iVar1) {
    iVar1 = 0;
    *param_2 = local_14[0];
  }
  return iVar1;
}



//==== FUN_360d3888 @ 360d3888 size=112

char * FUN_360d3888(char *param_1,size_t *param_2,char *param_3,int *param_4)

{
  size_t sVar1;
  char *pcVar2;
  
  pcVar2 = (char *)*param_4;
  if ((char *)*param_4 == (char *)0x0) {
    pcVar2 = param_1;
  }
  if (*pcVar2 == '\0') {
    return (char *)0x0;
  }
  if (*param_1 == '\0') {
    return (char *)0x0;
  }
  sVar1 = strspn(pcVar2,param_3);
  pcVar2 = pcVar2 + sVar1;
  sVar1 = strcspn(pcVar2,param_3);
  *param_2 = sVar1;
  *param_4 = (int)(pcVar2 + sVar1);
  return pcVar2;
}



//==== FUN_360d38f8 @ 360d38f8 size=132

void FUN_360d38f8(char *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  char cVar1;
  
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("s","src/shared/util.c",0x246,"truncate_nl",param_4);
  }
  cVar1 = *param_1;
  if (((cVar1 != '\0') && (cVar1 != '\n')) && (cVar1 != '\r')) {
    do {
      param_1 = param_1 + 1;
      cVar1 = *param_1;
      if ((cVar1 == '\0') || (cVar1 == '\n')) break;
    } while (cVar1 != '\r');
  }
  *param_1 = '\0';
  return;
}



//==== FUN_360d3a4c @ 360d3a4c size=272

void * FUN_360d3a4c(char *param_1,char *param_2)

{
  size_t __n;
  size_t __size;
  void *pvVar1;
  size_t __n_00;
  uint uVar2;
  uint uVar3;
  
  if (param_2 == (char *)0x0) {
    __n_00 = 0;
  }
  else {
    __n_00 = strlen(param_2);
  }
  uVar2 = 1 - (int)param_1;
  if ((char *)0x1 < param_1) {
    uVar2 = 0;
  }
  uVar3 = 1 - (int)param_2;
  if ((char *)0x1 < param_2) {
    uVar3 = 0;
  }
  if ((uVar2 & uVar3) != 0) {
    pvVar1 = calloc(1,1);
    return pvVar1;
  }
  if (uVar2 != 0) {
    pvVar1 = (void *)__strndup(param_2,__n_00);
    return pvVar1;
  }
  if (uVar3 != 0) {
    pvVar1 = (void *)__strdup();
    return pvVar1;
  }
  __n = strlen(param_1);
  if (~__n < __n_00) {
    return (void *)0x0;
  }
  __size = __n + __n_00 + 1;
  if (__size == 0) {
    return (void *)0x0;
  }
  pvVar1 = malloc(__size);
  if (pvVar1 == (void *)0x0) {
    return (void *)0x0;
  }
  memcpy(pvVar1,param_1,__n);
  memcpy((void *)((int)pvVar1 + __n),param_2,__n_00);
  *(undefined1 *)((int)pvVar1 + __n + __n_00) = 0;
  return pvVar1;
}



//==== FUN_360d3a8c @ 360d3a8c size=364

bool FUN_360d3a8c(char *param_1)

{
  int iVar1;
  undefined4 unaff_r4;
  undefined4 unaff_lr;
  
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("filename","src/shared/util.c",0x5bd,"ignore_file");
  }
  iVar1 = FUN_360d32ac(param_1,&DAT_360d909c);
  if (iVar1 != 0) {
    return false;
  }
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("filename","src/shared/util.c",0x5ad,"ignore_file_allow_backup",unaff_r4,unaff_lr);
  }
  if ((((((*param_1 == '.') || (iVar1 = strcmp(param_1,"lost+found"), iVar1 == 0)) ||
        (iVar1 = strcmp(param_1,"aquota.user"), iVar1 == 0)) ||
       ((iVar1 = strcmp(param_1,"aquota.group"), iVar1 == 0 ||
        (iVar1 = FUN_360d32ac(param_1,".rpmnew"), iVar1 != 0)))) ||
      ((iVar1 = FUN_360d32ac(param_1,".rpmsave"), iVar1 != 0 ||
       ((iVar1 = FUN_360d32ac(param_1,".rpmorig"), iVar1 != 0 ||
        (iVar1 = FUN_360d32ac(param_1,".dpkg-old"), iVar1 != 0)))))) ||
     (iVar1 = FUN_360d32ac(param_1,".dpkg-new"), iVar1 != 0)) {
    return true;
  }
  iVar1 = FUN_360d32ac(param_1,&DAT_360d8ed0);
  return iVar1 != 0;
}



//==== FUN_360d3af0 @ 360d3af0 size=152

int FUN_360d3af0(undefined4 param_1,undefined4 param_2)

{
  int __fd;
  int *piVar1;
  int iVar2;
  int iVar3;
  
  iVar2 = 0x15;
  while( true ) {
    __fd = __open64_2(param_1,param_2);
    if (-1 < __fd) {
      iVar2 = isatty(__fd);
      if (iVar2 < 0) {
        FUN_360d35d0(__fd);
        piVar1 = __errno_location();
        iVar3 = -*piVar1;
      }
      else {
        iVar3 = __fd;
        if (iVar2 == 0) {
          iVar3 = -0x19;
          FUN_360d35d0(__fd);
        }
      }
      return iVar3;
    }
    piVar1 = __errno_location();
    if (*piVar1 != 5) break;
    iVar2 = iVar2 + -1;
    if (iVar2 == 0) {
      return -5;
    }
    usleep(50000);
  }
  return -*piVar1;
}



//==== FUN_360d3c64 @ 360d3c64 size=104

bool FUN_360d3c64(int param_1)

{
  int iVar1;
  
  if (param_1 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d93cc,"src/shared/util.c",0xe2e,"dirent_is_file");
  }
  iVar1 = FUN_360d3a8c(param_1 + 0x13);
  if (iVar1 != 0) {
    return false;
  }
  if (*(byte *)(param_1 + 0x12) == 10) {
    return true;
  }
  return (*(byte *)(param_1 + 0x12) & 0xf7) == 0;
}



//==== FUN_360d3cd8 @ 360d3cd8 size=280

int FUN_360d3cd8(DIR *param_1,int param_2)

{
  int iVar1;
  int *piVar2;
  undefined1 uVar3;
  uint uVar4;
  stat64 sStack_70;
  
  if (param_1 == (DIR *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360da9b4,"src/shared/util.c",0x1110,"dirent_ensure_type");
  }
  if (param_2 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d93cc,"src/shared/util.c",0x1111,"dirent_ensure_type");
  }
  if (*(char *)(param_2 + 0x12) == '\0') {
    iVar1 = dirfd(param_1);
    iVar1 = __fxstatat64(3,iVar1,(char *)(param_2 + 0x13),&sStack_70,0x100);
    if (-1 < iVar1) {
      uVar4 = sStack_70.st_mode & 0xf000;
      if (uVar4 == 0x8000) {
        uVar3 = 8;
      }
      else if (uVar4 == 0x4000) {
        uVar3 = 4;
      }
      else if (uVar4 == 0xa000) {
        uVar3 = 10;
      }
      else if (uVar4 == 0x1000) {
        uVar3 = 1;
      }
      else if (uVar4 == 0xc000) {
        uVar3 = 0xc;
      }
      else if (uVar4 == 0x2000) {
        uVar3 = 2;
      }
      else if (uVar4 == 0x6000) {
        uVar3 = 6;
      }
      else {
        uVar3 = 0;
      }
      *(undefined1 *)(param_2 + 0x12) = uVar3;
      return 0;
    }
    piVar2 = __errno_location();
    iVar1 = -*piVar2;
  }
  else {
    iVar1 = 0;
  }
  return iVar1;
}



//==== FUN_360d3ff0 @ 360d3ff0 size=244

char * FUN_360d3ff0(char *param_1,char *param_2,int param_3,undefined4 param_4)

{
  int *piVar1;
  uint uVar2;
  size_t sVar3;
  char *pcVar4;
  char *__dest;
  uint uVar5;
  undefined4 *puVar6;
  int local_8;
  undefined4 uStack_4;
  
  local_8 = param_3;
  uStack_4 = param_4;
  if (param_1 == (char *)0x0) {
    pcVar4 = malloc(1);
    if (pcVar4 != (char *)0x0) {
      *pcVar4 = '\0';
    }
  }
  else {
    uVar2 = strlen(param_1);
    piVar1 = &local_8;
    pcVar4 = param_2;
    while (pcVar4 != (char *)0x0) {
      sVar3 = strlen(pcVar4);
      uVar5 = ~uVar2;
      uVar2 = uVar2 + sVar3;
      if (uVar5 < sVar3) goto LAB_360d4060;
      pcVar4 = (char *)*piVar1;
      piVar1 = piVar1 + 1;
    }
    if ((uVar2 + 1 != 0) && (pcVar4 = malloc(uVar2 + 1), pcVar4 != (char *)0x0)) {
      __dest = stpcpy(pcVar4,param_1);
      if (param_2 != (char *)0x0) {
        puVar6 = &uStack_4;
        do {
          __dest = stpcpy(__dest,param_2);
          param_2 = (char *)puVar6[-1];
          puVar6 = puVar6 + 1;
        } while (param_2 != (char *)0x0);
      }
      return pcVar4;
    }
LAB_360d4060:
    pcVar4 = (char *)0x0;
  }
  return pcVar4;
}



//==== FUN_360d40e4 @ 360d40e4 size=72

void * FUN_360d40e4(undefined4 *param_1,uint *param_2,uint param_3)

{
  void *pvVar1;
  
  if (param_3 <= *param_2) {
    return (void *)*param_1;
  }
  param_3 = param_3 << 1;
  if (param_3 < 0x40) {
    param_3 = 0x40;
  }
  pvVar1 = realloc((void *)*param_1,param_3);
  if (pvVar1 != (void *)0x0) {
    *param_1 = pvVar1;
    *param_2 = param_3;
  }
  return pvVar1;
}



//==== FUN_360d412c @ 360d412c size=288

undefined4 FUN_360d412c(char *param_1,undefined4 *param_2,undefined4 param_3,undefined4 param_4)

{
  char *pcVar1;
  undefined2 *puVar2;
  char *pcVar3;
  char cVar4;
  char *pcVar5;
  char *pcVar6;
  bool bVar7;
  bool bVar8;
  
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d908c,"src/shared/path-util.c",0x41,"path_get_parent",param_4);
  }
  if (param_2 == (undefined4 *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d9e14,"src/shared/path-util.c",0x42,"path_get_parent",param_4);
  }
  cVar4 = *param_1;
  if (cVar4 == '\0') {
    return 0xffffffea;
  }
  bVar8 = false;
  pcVar6 = (char *)0x0;
  pcVar3 = (char *)0x0;
  pcVar1 = param_1;
  do {
    while (pcVar5 = pcVar1, !bVar8) {
      bVar7 = cVar4 == '/';
      cVar4 = pcVar5[1];
      if (bVar7) {
        bVar8 = true;
        pcVar3 = pcVar5;
        pcVar6 = pcVar3;
      }
      pcVar1 = pcVar5 + 1;
      if (cVar4 == '\0') goto LAB_360d41a8;
    }
    bVar8 = cVar4 == '/';
    cVar4 = pcVar5[1];
    pcVar1 = pcVar5 + 1;
  } while (cVar4 != '\0');
LAB_360d41a8:
  if (*pcVar5 == '/') {
    pcVar3 = pcVar6;
  }
  if (pcVar3 == (char *)0x0) {
    return 0xffffffea;
  }
  if (pcVar3 == param_1) {
    puVar2 = malloc(2);
    if (puVar2 == (undefined2 *)0x0) {
      return 0xfffffff4;
    }
    *puVar2 = 0x2f;
  }
  else {
    puVar2 = (undefined2 *)__strndup(param_1,(int)pcVar3 - (int)param_1);
  }
  if (puVar2 == (undefined2 *)0x0) {
    return 0xfffffff4;
  }
  *param_2 = puVar2;
  return 0;
}



//==== FUN_360d4264 @ 360d4264 size=140

void FUN_360d4264(char *param_1)

{
  bool bVar1;
  char *pcVar2;
  char cVar3;
  char *pcVar4;
  char *pcVar5;
  
  cVar3 = *param_1;
  if (cVar3 != '\0') {
    bVar1 = false;
    pcVar5 = param_1;
    pcVar2 = param_1;
    do {
      if (cVar3 == '/') {
        bVar1 = true;
      }
      else {
        if (bVar1) {
          *pcVar5 = '/';
        }
        pcVar4 = pcVar5;
        if (bVar1) {
          pcVar4 = pcVar5 + 1;
        }
        pcVar5 = pcVar4 + 1;
        bVar1 = false;
        *pcVar4 = *pcVar2;
      }
      cVar3 = pcVar2[1];
      pcVar2 = pcVar2 + 1;
    } while (cVar3 != '\0');
    if (pcVar5 != param_1) {
      bVar1 = false;
    }
    param_1 = pcVar5;
    if (bVar1) {
      param_1 = pcVar5 + 1;
      *pcVar5 = '/';
    }
  }
  *param_1 = '\0';
  return;
}



//==== FUN_360d42f0 @ 360d42f0 size=448

char * FUN_360d42f0(char *param_1,char *param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  char *__s1;
  size_t sVar2;
  char cVar3;
  char *__s2;
  size_t sVar4;
  char cVar5;
  bool bVar6;
  
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d908c,"src/shared/path-util.c",0x109,"path_startswith",param_4);
  }
  if (param_2 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("prefix","src/shared/path-util.c",0x10a,"path_startswith",param_4);
  }
  cVar3 = *param_2;
  cVar5 = *param_1;
  bVar6 = cVar3 == '/';
  if (cVar5 == '/') {
    bVar6 = !bVar6;
  }
  if (bVar6) {
    return (char *)0x0;
  }
  __s1 = param_1;
  if (cVar5 != '/') goto LAB_360d4410;
LAB_360d4338:
  do {
    __s1 = param_1 + 1;
    cVar5 = *__s1;
    param_1 = __s1;
  } while (cVar5 == '/');
  __s2 = param_2;
  if (cVar3 != '/') goto LAB_360d441c;
LAB_360d4354:
  do {
    __s2 = param_2 + 1;
    param_2 = __s2;
  } while (*__s2 == '/');
  if (*__s2 == '\0') {
    return __s1;
  }
  do {
    if (cVar5 == '\0') {
      return (char *)0x0;
    }
    param_2 = __s2;
    param_1 = __s1;
    if (*__s1 == '\0') {
      cVar3 = *__s2;
      sVar2 = 0;
      sVar4 = 0;
      if (cVar3 == '\0') goto LAB_360d4448;
LAB_360d43bc:
      sVar2 = sVar4;
      if (cVar3 == '/') {
        sVar4 = 0;
      }
      else {
        sVar4 = 0;
        do {
          param_2 = param_2 + 1;
          sVar4 = sVar4 + 1;
          if (*param_2 == '\0') break;
        } while (*param_2 != '/');
      }
    }
    else {
      if (*__s1 == '/') {
        sVar2 = 0;
      }
      else {
        sVar2 = 0;
        do {
          param_1 = param_1 + 1;
          sVar2 = sVar2 + 1;
          if (*param_1 == '\0') break;
        } while (*param_1 != '/');
      }
      cVar3 = *__s2;
      sVar4 = sVar2;
      if (cVar3 != '\0') goto LAB_360d43bc;
LAB_360d4448:
      sVar4 = 0;
    }
    if (sVar2 != sVar4) {
      return (char *)0x0;
    }
    iVar1 = memcmp(__s1,__s2,sVar2);
    if (iVar1 != 0) {
      return (char *)0x0;
    }
    cVar5 = *param_1;
    cVar3 = *param_2;
    __s1 = param_1;
    if (cVar5 == '/') goto LAB_360d4338;
LAB_360d4410:
    __s2 = param_2;
    if (cVar3 == '/') goto LAB_360d4354;
LAB_360d441c:
    if (cVar3 == '\0') {
      return __s1;
    }
  } while( true );
}



//==== FUN_360d44c8 @ 360d44c8 size=444

int FUN_360d44c8(char *param_1,byte *param_2)

{
  int iVar1;
  char *__s1;
  size_t sVar2;
  uint uVar3;
  byte *__s2;
  byte bVar4;
  size_t sVar5;
  char cVar6;
  bool bVar7;
  
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d9e18,"src/shared/path-util.c",0x12a,"path_equal");
  }
  if (param_2 == (byte *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d97c8,"src/shared/path-util.c",299,"path_equal");
  }
  uVar3 = (uint)*param_2;
  cVar6 = *param_1;
  bVar7 = uVar3 == 0x2f;
  if (cVar6 == '/') {
    bVar7 = !bVar7;
  }
  if (bVar7) {
    return 0;
  }
  __s1 = param_1;
  if (cVar6 != '/') goto LAB_360d45fc;
LAB_360d4514:
  do {
    __s1 = param_1 + 1;
    cVar6 = *__s1;
    param_1 = __s1;
  } while (cVar6 == '/');
  __s2 = param_2;
  if (uVar3 != 0x2f) goto LAB_360d4540;
  do {
    do {
      __s2 = param_2 + 1;
      uVar3 = (uint)*__s2;
      param_2 = __s2;
    } while (uVar3 == 0x2f);
LAB_360d4540:
    do {
      if (cVar6 == '\0') {
        if (uVar3 < 2) {
          return 1 - uVar3;
        }
        return 0;
      }
      if (uVar3 == 0) {
        return 0;
      }
      param_2 = __s2;
      param_1 = __s1;
      if (*__s1 == '\0') {
        bVar4 = *__s2;
        sVar2 = 0;
        sVar5 = 0;
        if (bVar4 == 0) goto LAB_360d4624;
LAB_360d45a8:
        sVar2 = sVar5;
        if (bVar4 == 0x2f) {
          sVar5 = 0;
        }
        else {
          sVar5 = 0;
          do {
            param_2 = param_2 + 1;
            sVar5 = sVar5 + 1;
            if (*param_2 == 0) break;
          } while (*param_2 != 0x2f);
        }
      }
      else {
        if (*__s1 == '/') {
          sVar2 = 0;
        }
        else {
          sVar2 = 0;
          do {
            param_1 = param_1 + 1;
            sVar2 = sVar2 + 1;
            if (*param_1 == '\0') break;
          } while (*param_1 != '/');
        }
        bVar4 = *__s2;
        sVar5 = sVar2;
        if (bVar4 != 0) goto LAB_360d45a8;
LAB_360d4624:
        sVar5 = 0;
      }
      if (sVar2 != sVar5) {
        return 0;
      }
      iVar1 = memcmp(__s1,__s2,sVar2);
      if (iVar1 != 0) {
        return 0;
      }
      cVar6 = *param_1;
      uVar3 = (uint)*param_2;
      __s1 = param_1;
      if (cVar6 == '/') goto LAB_360d4514;
LAB_360d45fc:
      __s2 = param_2;
    } while (uVar3 != 0x2f);
  } while( true );
}



//==== FUN_360d469c @ 360d469c size=460

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_360d469c(char *param_1,int param_2)

{
  int iVar1;
  uint uVar2;
  int *piVar3;
  undefined4 local_188 [34];
  char *local_100;
  int local_fc;
  stat64 local_f8;
  stat64 local_90;
  int local_24;
  
  local_24 = _DAT_6b04cf44;
  iVar1 = FUN_360d44c8(param_1,"/");
  if (iVar1 == 0) {
    local_188[0] = 0x80;
    iVar1 = name_to_handle_at(0xffffff9c,param_1,local_188,&local_fc);
    if (iVar1 < 0) {
      piVar3 = __errno_location();
      iVar1 = *piVar3;
      if (iVar1 == 0x26 || iVar1 == 0x5f) {
        if (param_2 == 0) {
          iVar1 = __lxstat64(3,param_1,&local_f8);
        }
        else {
          iVar1 = __xstat64(3,param_1,&local_f8);
        }
        if (iVar1 < 0) {
          iVar1 = *piVar3;
          if (iVar1 == 2) goto LAB_360d47b0;
        }
        else {
          uVar2 = FUN_360d412c(param_1,&local_100);
          if ((int)uVar2 < 0) goto LAB_360d46e0;
          iVar1 = __lxstat64(3,local_100,&local_90);
          free(local_100);
          if (-1 < iVar1) {
            uVar2 = (uint)(local_f8.st_dev._4_4_ != local_90.st_dev._4_4_ ||
                          (int)local_f8.st_dev != (int)local_90.st_dev);
            goto LAB_360d46e0;
          }
          iVar1 = *piVar3;
        }
LAB_360d4844:
        uVar2 = -iVar1;
      }
      else {
        if (iVar1 != 2) {
          uVar2 = -iVar1;
          goto LAB_360d46e0;
        }
LAB_360d47b0:
        uVar2 = 0;
      }
      goto LAB_360d46e0;
    }
    uVar2 = FUN_360d412c(param_1,&local_100);
    if ((int)uVar2 < 0) goto LAB_360d46e0;
    local_188[0] = 0x80;
    iVar1 = name_to_handle_at(0xffffff9c,local_100,local_188,&local_90);
    free(local_100);
    if (-1 < iVar1) {
      uVar2 = (uint)(local_fc != (int)local_90.st_dev);
      goto LAB_360d46e0;
    }
    piVar3 = __errno_location();
    iVar1 = *piVar3;
    if (iVar1 != 0x5f) goto LAB_360d4844;
  }
  uVar2 = 1;
LAB_360d46e0:
  if (local_24 != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar2);
  }
  return;
}



//==== FUN_360d4874 @ 360d4874 size=176

longlong FUN_360d4874(uint *param_1)

{
  uint uVar1;
  uint uVar2;
  bool bVar3;
  longlong lVar4;
  longlong lVar5;
  
  if (param_1 == (uint *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d9e2c,"src/shared/time-util.c",0x5e,"timespec_load");
  }
  uVar2 = *param_1;
  uVar1 = param_1[1];
  if ((uVar2 != 0xffffffff) || (uVar1 != 0xffffffff)) {
    lVar4 = FUN_360d8268(uVar1,(int)uVar1 >> 0x1f,1000,0);
    lVar5 = FUN_360d8268(~(uint)lVar4,~(uint)((ulonglong)lVar4 >> 0x20),1000000,0);
    uVar1 = (uint)((ulonglong)lVar5 >> 0x20);
    bVar3 = uVar1 <= (uint)((int)uVar2 >> 0x1f);
    if ((int)uVar2 >> 0x1f == uVar1) {
      bVar3 = (uint)lVar5 <= uVar2;
    }
    if (!bVar3 || lVar5 == (int)uVar2) {
      return (longlong)(int)uVar2 * 1000000 + lVar4;
    }
  }
  return -1;
}



//==== FUN_360d4930 @ 360d4930 size=72

void FUN_360d4930(clockid_t param_1)

{
  int iVar1;
  timespec tStack_10;
  
  iVar1 = clock_gettime(param_1,&tStack_10);
  if (iVar1 != 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("clock_gettime(clock_id, &ts) == 0","src/shared/time-util.c",0x1f,&DAT_360d9e28);
  }
  FUN_360d4874(&tStack_10);
  return;
}



//==== FUN_360d4984 @ 360d4984 size=56

void FUN_360d4984(undefined4 *param_1)

{
  void *__ptr;
  undefined4 *puVar1;
  
  if (param_1 == (undefined4 *)0x0) {
    return;
  }
  __ptr = (void *)*param_1;
  puVar1 = param_1;
  while (__ptr != (void *)0x0) {
    free(__ptr);
    puVar1 = puVar1 + 1;
    __ptr = (void *)*puVar1;
  }
  free(param_1);
  return;
}



//==== FUN_360d49bc @ 360d49bc size=52

int FUN_360d49bc(int *param_1)

{
  int iVar1;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  if (*param_1 == 0) {
    return 0;
  }
  iVar1 = 0;
  do {
    param_1 = param_1 + 1;
    iVar1 = iVar1 + 1;
  } while (*param_1 != 0);
  return iVar1;
}



//==== FUN_360d49f0 @ 360d49f0 size=340

void * FUN_360d49f0(int param_1,undefined4 param_2)

{
  int iVar1;
  uint uVar2;
  void *pvVar3;
  int iVar4;
  int *piVar5;
  undefined4 local_30;
  undefined4 local_2c [2];
  
  if (param_1 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("s","src/shared/strv.c",0xf4,"strv_split");
  }
  local_30 = 0;
  iVar1 = FUN_360d3888(param_1,local_2c,param_2,&local_30);
  iVar4 = 0;
  if (iVar1 == 0) {
    iVar4 = 1;
  }
  else {
    while( true ) {
      iVar1 = FUN_360d3888(param_1,local_2c,param_2,&local_30);
      if (iVar1 == 0) break;
      iVar4 = iVar4 + 1;
    }
    iVar4 = iVar4 + 2;
    if (iVar4 == 0) {
      return (void *)0x0;
    }
    uVar2 = FUN_360d7dd8(0xffffffff,iVar4);
    if (uVar2 < 4) {
      return (void *)0x0;
    }
  }
  pvVar3 = malloc(iVar4 << 2);
  if (pvVar3 == (void *)0x0) {
    return (void *)0x0;
  }
  iVar4 = 0;
  local_30 = 0;
  iVar1 = FUN_360d3888(param_1,local_2c,param_2,&local_30);
  if (iVar1 == 0) {
    iVar4 = 0;
  }
  else {
    piVar5 = (int *)((int)pvVar3 + -4);
    do {
      iVar1 = __strndup(iVar1,local_2c[0]);
      piVar5 = piVar5 + 1;
      *piVar5 = iVar1;
      if (iVar1 == 0) {
        FUN_360d4984(pvVar3);
        return (void *)0x0;
      }
      iVar1 = FUN_360d3888(param_1,local_2c,param_2,&local_30);
      iVar4 = iVar4 + 1;
    } while (iVar1 != 0);
    iVar4 = iVar4 * 4;
  }
  *(undefined4 *)((int)pvVar3 + iVar4) = 0;
  return pvVar3;
}



//==== FUN_360d4b50 @ 360d4b50 size=152

undefined4 FUN_360d4b50(undefined4 *param_1,int param_2)

{
  int *__ptr;
  void *pvVar1;
  size_t __size;
  int *piVar2;
  int iVar3;
  int iVar4;
  
  if (param_2 == 0) {
    return 0;
  }
  __ptr = (int *)*param_1;
  if (__ptr == (int *)0x0) {
    __size = 8;
    iVar4 = 0;
  }
  else if (*__ptr == 0) {
    __size = 8;
    iVar4 = 0;
  }
  else {
    piVar2 = __ptr;
    iVar4 = 0;
    do {
      iVar3 = iVar4;
      piVar2 = piVar2 + 1;
      iVar4 = iVar3 + 1;
    } while (*piVar2 != 0);
    __size = (iVar3 + 3) * 4;
  }
  pvVar1 = realloc(__ptr,__size);
  if (pvVar1 == (void *)0x0) {
    return 0xfffffff4;
  }
  *(int *)((int)pvVar1 + iVar4 * 4) = param_2;
  *(undefined4 *)((int)pvVar1 + iVar4 * 4 + 4) = 0;
  *param_1 = pvVar1;
  return 0;
}



//==== FUN_360d4be8 @ 360d4be8 size=160

int * FUN_360d4be8(int *param_1,char *param_2)

{
  int iVar1;
  char *__s1;
  int *piVar2;
  int *piVar3;
  
  if (param_1 != (int *)0x0) {
    if (param_2 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
      FUN_360d5c2c("s","src/shared/strv.c",0x1bd,"strv_remove");
    }
    __s1 = (char *)*param_1;
    piVar2 = param_1;
    if (__s1 != (char *)0x0) {
      piVar3 = param_1;
      do {
        while (iVar1 = strcmp(__s1,param_2), iVar1 != 0) {
          *piVar2 = (int)__s1;
          piVar2 = piVar2 + 1;
          piVar3 = piVar3 + 1;
          __s1 = (char *)*piVar3;
          if (__s1 == (char *)0x0) goto LAB_360d4c58;
        }
        free(__s1);
        piVar3 = piVar3 + 1;
        __s1 = (char *)*piVar3;
      } while (__s1 != (char *)0x0);
    }
LAB_360d4c58:
    *piVar2 = 0;
  }
  return param_1;
}



//==== FUN_360d4c94 @ 360d4c94 size=68

int * FUN_360d4c94(int *param_1)

{
  int iVar1;
  int *piVar2;
  
  if (param_1 != (int *)0x0) {
    iVar1 = *param_1;
    piVar2 = param_1;
    while (iVar1 != 0) {
      piVar2 = piVar2 + 1;
      FUN_360d4be8(piVar2);
      if (piVar2 == (int *)0x0) {
        return param_1;
      }
      iVar1 = *piVar2;
    }
  }
  return param_1;
}



//==== FUN_360d4cd8 @ 360d4cd8 size=80

int FUN_360d4cd8(void)

{
  int *piVar1;
  
  if (DAT_360e4008 < 0) {
    DAT_360e4008 = open64("/dev/kmsg",0x80101);
    if (DAT_360e4008 < 0) {
      piVar1 = __errno_location();
      return -*piVar1;
    }
  }
  return 0;
}



//==== FUN_360d4d30 @ 360d4d30 size=92

uint FUN_360d4d30(void)

{
  __pid_t _Var1;
  
  if (-1 < (int)DAT_360e4014) {
    return 0;
  }
  _Var1 = getpid();
  if (_Var1 == 1) {
    DAT_360e4014 = FUN_360d3af0("/dev/console",0x80101);
    return DAT_360e4014 & (int)DAT_360e4014 >> 0x1f;
  }
  DAT_360e4014 = 2;
  return 0;
}



//==== FUN_360d4d94 @ 360d4d94 size=432

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4
FUN_360d4d94(int param_1,uint param_2,int param_3,int param_4,int param_5,char *param_6,int param_7)

{
  undefined4 uVar1;
  char *pcVar2;
  char *pcVar3;
  char *pcVar4;
  char *pcVar5;
  undefined4 uVar6;
  char *local_3c;
  char *local_38;
  char *local_34;
  undefined4 local_2c;
  
  if (param_3 == 0) {
    pcVar2 = "";
    local_3c = "";
    uVar1 = 0;
  }
  else {
    pcVar2 = "CODE_FILE=";
    uVar1 = 0x800;
    local_3c = "\n";
  }
  if (param_4 != 0) {
    pcVar3 = "CODE_LINE=";
    local_38 = "\n";
  }
  else {
    pcVar3 = "";
    local_38 = "";
  }
  if (param_5 == 0) {
    pcVar4 = "";
    local_34 = "";
    local_2c = 0;
  }
  else {
    local_2c = 0x800;
    pcVar4 = "CODE_FUNCTION=";
    local_34 = "\n";
  }
  if (param_7 == 0) {
    param_6 = "";
    uVar6 = 0;
    pcVar5 = param_6;
  }
  else {
    uVar6 = 0x800;
    pcVar5 = "\n";
  }
  __snprintf_chk(param_1,0x800,1,0xffffffff,
                 "PRIORITY=%i\nSYSLOG_FACILITY=%i\n%s%.*s%s%s%.*i%s%s%.*s%s%s%.*s%sSYSLOG_IDENTIFIER=%s\n"
                 ,param_2 & 7,(param_2 & 0x3ff) >> 3,pcVar2,uVar1,param_3,local_3c,pcVar3,
                 param_4 != 0,param_4,local_38,pcVar4,local_2c,param_5,local_34,param_6,uVar6,
                 param_7,pcVar5,_DAT_6b189e2c);
  *(undefined1 *)(param_1 + 0x7ff) = 0;
  return 0;
}



//==== FUN_360d4f7c @ 360d4f7c size=408

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_360d4f7c(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6,char *param_7,char *param_8)

{
  ssize_t sVar1;
  int *piVar2;
  msghdr local_870;
  iovec local_854;
  char *local_84c;
  undefined4 local_848;
  char *local_844;
  size_t local_840;
  char *local_83c;
  size_t local_838;
  undefined *local_834;
  undefined4 local_830;
  char acStack_82c [2048];
  int local_2c;
  
  local_840 = 0;
  local_83c = (char *)0x0;
  local_2c = _DAT_6b04cf44;
  local_838 = 0;
  local_870.msg_control = (void *)0x0;
  if (DAT_360e4010 < 0) {
    param_1 = 0;
  }
  local_834 = (undefined *)0x0;
  local_870.msg_controllen = 0;
  local_830 = 0;
  local_870.msg_flags = 0;
  local_854.iov_base = (char *)0x0;
  local_854.iov_len = 0;
  local_84c = (char *)0x0;
  local_848 = 0;
  local_844 = (char *)0x0;
  local_870.msg_name = (void *)0x0;
  local_870.msg_namelen = 0;
  local_870.msg_iov = (iovec *)0x0;
  local_870.msg_iovlen = 0;
  if (DAT_360e4010 >= 0) {
    FUN_360d4d94(acStack_82c,param_1,param_2,param_3,param_4,param_5,param_6);
    local_854.iov_base = acStack_82c;
    local_854.iov_len = strlen(acStack_82c);
    local_84c = "MESSAGE=";
    local_848 = 8;
    local_844 = param_7;
    local_840 = strlen(param_7);
    local_83c = param_8;
    local_838 = strlen(param_8);
    local_830 = 1;
    local_834 = &DAT_360d9318;
    local_870.msg_iovlen = 5;
    local_870.msg_iov = &local_854;
    sVar1 = sendmsg(DAT_360e4010,&local_870,0x4000);
    if (sVar1 < 0) {
      piVar2 = __errno_location();
      param_1 = -*piVar2;
    }
    else {
      param_1 = 1;
    }
  }
  if (local_2c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== FUN_360d5128 @ 360d5128 size=2552

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_360d5128(uint param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6,char *param_7)

{
  int iVar1;
  iovec *piVar2;
  undefined1 *puVar3;
  size_t sVar4;
  ssize_t sVar5;
  int *piVar6;
  __pid_t _Var7;
  tm *__tp;
  uint uVar8;
  uint uVar9;
  char *pcVar10;
  iovec *piVar11;
  uint uVar12;
  int iVar13;
  int iVar14;
  char *pcVar15;
  char cVar16;
  bool bVar17;
  undefined8 uVar18;
  uint local_150;
  undefined1 *local_14c;
  time_t local_ec;
  msghdr local_e8;
  iovec local_cc;
  char *local_c4;
  size_t local_c0;
  char *local_bc;
  size_t local_b8;
  char *local_b4;
  size_t local_b0;
  char *local_ac;
  size_t local_a8;
  iovec local_a4;
  undefined4 local_9c;
  undefined4 local_98;
  undefined4 local_94;
  undefined4 local_90;
  char acStack_8c [15];
  undefined1 local_7d;
  char acStack_7c [15];
  undefined1 local_6d;
  char acStack_6c [15];
  undefined1 local_5d;
  undefined1 local_2d;
  int local_2c;
  
  puVar3 = &DAT_6b04cf44;
  local_2c = _DAT_6b04cf44;
  if (DAT_360e401c == 8) {
    puVar3 = (undefined1 *)0x0;
  }
  local_9c = 0;
  local_98 = 0;
  local_94 = 0;
  local_90 = 0;
  if (DAT_360e401c != 8) {
    local_150 = param_1;
    if ((param_1 & 0x3f8) == 0) {
      local_150 = param_1 & 7 | DAT_360e400c;
    }
    if ((DAT_360e4019 != '\0') && ((local_150 & 7) == 7)) {
      local_150 = local_150 & 0xfffffff8 | 6;
      local_9c = 0x4742445b;
      local_98 = 0x205d;
    }
    local_14c = (undefined1 *)0x0;
    do {
      do {
        do {
          pcVar15 = param_7;
          param_7 = pcVar15 + 1;
          cVar16 = *pcVar15;
        } while (cVar16 == '\n');
      } while (cVar16 == '\r');
      if (cVar16 == '\0') break;
      pcVar10 = pcVar15;
      if ((cVar16 != '\n') && (cVar16 != '\r')) {
        do {
          pcVar10 = param_7;
          cVar16 = *pcVar10;
          if (cVar16 == '\0') {
            param_7 = (char *)0x0;
            goto joined_r0x360d5290;
          }
        } while ((cVar16 != '\n') && (param_7 = pcVar10 + 1, cVar16 != '\r'));
      }
      *pcVar10 = '\0';
      param_7 = pcVar10 + 1;
joined_r0x360d5290:
      if ((DAT_360e401c == 6) || (DAT_360e401c - 2 < 2)) {
        iVar13 = FUN_360d4f7c(local_150,param_2,param_3,param_4,param_5,param_6,&local_9c,pcVar15);
        if (iVar13 < 0) {
          if ((iVar13 != -0xb) && (-1 < DAT_360e4010)) {
            FUN_360d35d0();
            DAT_360e4010 = -1;
          }
          FUN_360d4cd8();
          goto LAB_360d52a4;
        }
        if (iVar13 == 0) goto LAB_360d52a4;
        local_14c = local_14c + 1;
        if (DAT_360e401c - 4 < 2) goto LAB_360d5694;
        if (iVar13 < 1) goto LAB_360d5308;
      }
      else {
LAB_360d52a4:
        if (DAT_360e401c - 4 < 2) {
LAB_360d5694:
          local_cc.iov_base = (char *)0x0;
          local_cc.iov_len = 0;
          local_c4 = (char *)0x0;
          local_c0 = 0;
          local_bc = (char *)0x0;
          local_b8 = 0;
          local_b4 = (char *)0x0;
          local_b0 = 0;
          local_ac = (char *)0x0;
          local_a8 = 0;
          local_a4.iov_base = (char *)0x0;
          local_a4.iov_len = 0;
          local_e8.msg_name = (void *)0x0;
          local_e8.msg_namelen = 0;
          local_e8.msg_control = (void *)0x0;
          local_e8.msg_controllen = 0;
          local_e8.msg_flags = 0;
          local_e8.msg_iovlen = 6;
          local_e8.msg_iov = &local_cc;
          if (DAT_360e4004 < 0) goto LAB_360d5308;
          __snprintf_chk(acStack_8c,0x10,1,0x10,&DAT_360da250,local_150);
          local_7d = 0;
          uVar18 = FUN_360d4930(0);
          local_ec = FUN_360d8268((int)uVar18,(int)((ulonglong)uVar18 >> 0x20),1000000,0);
          __tp = localtime(&local_ec);
          if (__tp == (tm *)0x0) {
LAB_360d59e4:
            if (-1 < DAT_360e4004) {
              FUN_360d35d0();
              DAT_360e4004 = -1;
            }
LAB_360d5a04:
            FUN_360d4cd8();
            goto LAB_360d5308;
          }
          sVar4 = strftime(acStack_6c,0x40,"%h %e %T ",__tp);
          if (sVar4 == 0) goto LAB_360d59e4;
          _Var7 = getpid();
          __snprintf_chk(acStack_7c,0x10,1,0x10,"[%lu]: ",_Var7);
          local_cc.iov_base = acStack_8c;
          local_6d = 0;
          local_cc.iov_len = strlen(local_cc.iov_base);
          local_c4 = acStack_6c;
          local_c0 = strlen(acStack_6c);
          local_bc = _DAT_6b189e2c;
          local_b8 = strlen(_DAT_6b189e2c);
          local_b4 = acStack_7c;
          local_b0 = strlen(acStack_7c);
          local_ac = (char *)&local_9c;
          sVar4 = strlen(local_ac);
          local_a8 = sVar4;
          local_a4.iov_base = pcVar15;
          local_a4.iov_len = strlen(pcVar15);
          if (DAT_360e401a != '\0') {
            local_a8 = sVar4 + 1;
          }
LAB_360d58b8:
          uVar8 = sendmsg(DAT_360e4004,&local_e8,0x4000);
          if (-1 < (int)uVar8) {
            if ((DAT_360e401a == '\0') ||
               (local_a4.iov_len + local_c0 + local_a8 + local_b0 + local_b8 + local_cc.iov_len <=
                uVar8)) goto LAB_360d5684;
            if (uVar8 != 0) {
              if (uVar8 < local_cc.iov_len) {
                uVar12 = uVar8;
              }
              else {
                uVar12 = local_cc.iov_len;
              }
              local_cc.iov_len = local_cc.iov_len - uVar12;
              uVar8 = uVar8 - uVar12;
              local_cc.iov_base = (void *)((int)local_cc.iov_base + uVar12);
              piVar11 = &local_cc;
              do {
                if (uVar8 == 0) break;
                uVar12 = piVar11[1].iov_len;
                piVar2 = piVar11 + 1;
                if (uVar12 < uVar8) {
                  uVar9 = uVar12;
                }
                else {
                  uVar9 = uVar8;
                }
                piVar11[1].iov_len = uVar12 - uVar9;
                uVar8 = uVar8 - uVar9;
                piVar11 = piVar11 + 1;
                piVar11->iov_base = (void *)((int)piVar2->iov_base + uVar9);
              } while (piVar11 != &local_a4);
            }
            goto LAB_360d58b8;
          }
          piVar6 = __errno_location();
          iVar13 = -*piVar6;
          if (iVar13 < 0) {
            if (iVar13 != -0xb) goto LAB_360d59e4;
            goto LAB_360d5a04;
          }
          if (*piVar6 == 0) goto LAB_360d5308;
          goto LAB_360d5684;
        }
LAB_360d5308:
        if ((DAT_360e401c - 5 < 3) || ((DAT_360e401c & 0xfffffffd) == 1)) {
          local_cc.iov_len = 0;
          local_c4 = (char *)0x0;
          local_c0 = 0;
          local_bc = (char *)0x0;
          local_cc.iov_base = (void *)0x0;
          local_b8 = 0;
          local_b4 = (char *)0x0;
          local_b0 = 0;
          local_ac = (char *)0x0;
          local_a8 = 0;
          local_a4.iov_base = (void *)0x0;
          local_a4.iov_len = 0;
          if (-1 < DAT_360e4008) {
            __snprintf_chk(acStack_7c,0x10,1,0x10,&DAT_360da250,local_150);
            local_6d = 0;
            _Var7 = getpid();
            __snprintf_chk(acStack_6c,0x10,1,0x10,"[%lu]: ",_Var7);
            local_5d = 0;
            local_cc.iov_base = acStack_7c;
            local_cc.iov_len = strlen(acStack_7c);
            local_c4 = _DAT_6b189e2c;
            local_c0 = strlen(_DAT_6b189e2c);
            local_bc = acStack_6c;
            local_b8 = strlen(acStack_6c);
            local_b4 = (char *)&local_9c;
            local_b0 = strlen(local_b4);
            local_ac = pcVar15;
            local_a8 = strlen(pcVar15);
            local_a4.iov_len = 1;
            local_a4.iov_base = &DAT_360d9318;
            sVar5 = writev(DAT_360e4008,&local_cc,6);
            if (-1 < sVar5) {
LAB_360d5684:
              local_14c = local_14c + 1;
              goto LAB_360d54fc;
            }
            piVar6 = __errno_location();
            if (-*piVar6 < 0) {
              if (-1 < DAT_360e4008) {
                FUN_360d35d0();
                DAT_360e4008 = -1;
              }
              FUN_360d4d30();
            }
            else if (*piVar6 != 0) goto LAB_360d5684;
          }
        }
        local_cc.iov_len = 0;
        local_c4 = (char *)0x0;
        local_c0 = 0;
        local_cc.iov_base = (char *)0x0;
        local_bc = (char *)0x0;
        local_b8 = 0;
        local_b4 = (char *)0x0;
        local_b0 = 0;
        local_ac = (char *)0x0;
        local_a8 = 0;
        local_a4.iov_base = (char *)0x0;
        local_a4.iov_len = 0;
        if (-1 < DAT_360e4014) {
          cVar16 = '\0';
          if ((local_150 & 7) < 4) {
            cVar16 = DAT_360e4824;
          }
          bVar17 = DAT_360e401b == '\0';
          if (bVar17) {
            iVar14 = 1;
            iVar13 = 2;
          }
          else {
            iVar14 = 2;
            __snprintf_chk(acStack_6c,0x40,1,0x40,"(%s:%u) ",param_2,param_3);
            local_2d = 0;
            local_cc.iov_base = acStack_6c;
            local_cc.iov_len = strlen(acStack_6c);
            iVar13 = 3;
          }
          uVar8 = (uint)!bVar17;
          if (cVar16 == '\0') {
            (&local_cc)[uVar8].iov_base = &local_9c;
            sVar4 = strlen((char *)&local_9c);
            *(size_t *)(acStack_8c + uVar8 * 8 + -0x3c) = sVar4;
            (&local_cc)[iVar14].iov_base = pcVar15;
            sVar4 = strlen(pcVar15);
            *(size_t *)(acStack_8c + iVar14 * 8 + -0x3c) = sVar4;
          }
          else {
            (&local_cc)[uVar8].iov_base = &DAT_360da278;
            pcVar10 = acStack_8c + uVar8 * 8 + -0x3c;
            pcVar10[0] = '\a';
            pcVar10[1] = '\0';
            pcVar10[2] = '\0';
            pcVar10[3] = '\0';
            (&local_cc)[iVar14].iov_base = &local_9c;
            sVar4 = strlen((char *)&local_9c);
            iVar1 = iVar13 * 8;
            *(size_t *)(acStack_8c + iVar14 * 8 + -0x3c) = sVar4;
            (&local_cc)[iVar13].iov_base = pcVar15;
            sVar4 = strlen(pcVar15);
            iVar13 = uVar8 + 4;
            *(size_t *)(acStack_8c + iVar1 + -0x3c) = sVar4;
            (&local_cc)[uVar8 + 3].iov_base = &DAT_360d9400;
            pcVar15 = acStack_8c + (uVar8 + 3) * 8 + -0x3c;
            pcVar15[0] = '\x04';
            pcVar15[1] = '\0';
            pcVar15[2] = '\0';
            pcVar15[3] = '\0';
          }
          (&local_cc)[iVar13].iov_base = &DAT_360d9318;
          iVar14 = DAT_360e4014;
          pcVar15 = acStack_8c + iVar13 * 8 + -0x3c;
          pcVar15[0] = '\x01';
          pcVar15[1] = '\0';
          pcVar15[2] = '\0';
          pcVar15[3] = '\0';
          sVar5 = writev(iVar14,&local_cc,iVar13 + 1);
          if (sVar5 < 0) {
            piVar6 = __errno_location();
            puVar3 = (undefined1 *)-*piVar6;
            if ((int)puVar3 < 0) goto LAB_360d5508;
          }
        }
      }
LAB_360d54fc:
    } while (param_7 != (char *)0x0);
    puVar3 = local_14c;
  }
LAB_360d5508:
  if (local_2c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(puVar3);
  }
  return;
}



//==== FUN_360d5ba4 @ 360d5ba4 size=128

void FUN_360d5ba4(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5)

{
  __snprintf_chk(&DAT_360e4020,0x800,1,0x800,param_5,param_1,param_2,param_3,param_4);
  DAT_360e4820 = &DAT_360e4020;
  DAT_360e481f = 0;
  FUN_360d5128(2,param_2,param_3,param_4,0,0,&DAT_360e4020);
                    /* WARNING: Subroutine does not return */
  abort();
}



//==== FUN_360d5c2c @ 360d5c2c size=360

void FUN_360d5c2c(void)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  int extraout_r2;
  int *extraout_r3;
  undefined8 uVar4;
  
  uVar4 = FUN_360d5ba4();
  iVar3 = (int)((ulonglong)uVar4 >> 0x20);
  iVar1 = (int)uVar4;
  if (iVar1 == 0) {
    if (extraout_r2 == 0 || iVar3 == 0) {
      if (iVar3 == 0) {
        uVar2 = 0xffffffea;
        goto LAB_360d5cc0;
      }
      iVar1 = __strdup();
    }
    else {
      iVar1 = FUN_360d3ff0(iVar3,"/");
    }
  }
  else if (iVar3 != 0 && extraout_r2 != 0) {
    iVar1 = FUN_360d3ff0("/sys/fs/cgroup/",iVar1,"/",iVar3,"/",extraout_r2,0);
  }
  else if (iVar3 != 0) {
    iVar1 = FUN_360d3ff0("/sys/fs/cgroup/",iVar1,"/",iVar3,0);
  }
  else if (extraout_r2 != 0) {
    iVar1 = FUN_360d3ff0("/sys/fs/cgroup/",iVar1,"/",extraout_r2,0);
  }
  else {
    iVar1 = FUN_360d3a4c("/sys/fs/cgroup/",iVar1);
  }
  if (iVar1 == 0) {
    uVar2 = 0xfffffff4;
  }
  else {
    FUN_360d4264(iVar1);
    uVar2 = 0;
    *extraout_r3 = iVar1;
  }
LAB_360d5cc0:
                    /* WARNING: Could not recover jumptable at 0x360d5cc4. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)0x360d5c44)(uVar2);
  return;
}



//==== FUN_360d5db4 @ 360d5db4 size=184

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_360d5db4(char *param_1)

{
  size_t sVar1;
  int iVar2;
  int *piVar3;
  char acStack_20 [4];
  int local_1c;
  char acStack_18 [4];
  
  local_1c = _DAT_6b04cf44;
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("p","src/shared/cgroup-util.c",0x217,"check_hierarchy");
  }
  sVar1 = strlen(param_1);
  iVar2 = -(sVar1 + 0x1e & 0xfffffff8);
  builtin_strncpy(acStack_20 + iVar2,"/sys/fs/",8);
  builtin_strncpy(acStack_18 + iVar2,"cgroup/",8);
  strcpy(acStack_18 + iVar2 + 7,param_1);
  iVar2 = access(acStack_20 + iVar2,0);
  if (iVar2 < 0) {
    piVar3 = __errno_location();
    iVar2 = -*piVar3;
  }
  else {
    iVar2 = 0;
  }
  if (local_1c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== FUN_360d5e84 @ 360d5e84 size=116

char * FUN_360d5e84(char *param_1)

{
  int iVar1;
  
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("controller","src/shared/cgroup-util.c",0x1d3,"normalize_controller");
  }
  iVar1 = strcmp(param_1,"name=systemd");
  if (iVar1 == 0) {
    return "systemd";
  }
  iVar1 = FUN_360d34b8(param_1,"name=");
  if (iVar1 == 0) {
    return param_1;
  }
  return param_1 + 5;
}



//==== FUN_360d5f10 @ 360d5f10 size=100

void FUN_360d5f10(char *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  char *pcVar1;
  
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("e","src/shared/cgroup-util.c",0x523,"skip_label",param_4);
  }
  pcVar1 = strchr(param_1,0x2f);
  if (pcVar1 == (char *)0x0) {
    return;
  }
  if (*pcVar1 != '/') {
    return;
  }
  do {
    pcVar1 = pcVar1 + 1;
  } while (*pcVar1 == '/');
  return;
}



//==== FUN_360d5f80 @ 360d5f80 size=288

int FUN_360d5f80(DIR *param_1,int *param_2,undefined4 param_3,undefined4 param_4)

{
  int *piVar1;
  dirent64 *pdVar2;
  int iVar3;
  
  if (param_1 == (DIR *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360da9b4,"src/shared/cgroup-util.c",0x81,"cg_read_subgroup",param_4);
  }
  if (param_2 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d934c,"src/shared/cgroup-util.c",0x82,"cg_read_subgroup",param_4);
  }
  piVar1 = __errno_location();
  *piVar1 = 0;
  pdVar2 = readdir64(param_1);
  while( true ) {
    if (pdVar2 == (dirent64 *)0x0) {
      if (*piVar1 < 1) {
        return 0;
      }
      return -*piVar1;
    }
    iVar3 = FUN_360d3a8c(pdVar2->d_name);
    if (((iVar3 == 0) && (pdVar2->d_type == '\x04')) &&
       ((pdVar2->d_name[0] != '.' ||
        ((pdVar2->d_name[1] != '\0' && ((pdVar2->d_name[1] != '.' || (pdVar2->d_name[2] != '\0')))))
        ))) break;
    *piVar1 = 0;
    pdVar2 = readdir64(param_1);
  }
  iVar3 = __strdup(pdVar2->d_name);
  if (iVar3 == 0) {
    return -0xc;
  }
  *param_2 = iVar3;
  return 1;
}



//==== FUN_360d62a8 @ 360d62a8 size=592

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_360d62a8(int param_1,int *param_2)

{
  char *__s;
  size_t sVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  char *pcVar5;
  undefined1 auStack_20 [4];
  int local_1c;
  
  if (param_1 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d908c,"src/shared/cgroup-util.c",0x50b,"cg_path_get_unit");
  }
  if (param_2 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360da580,"src/shared/cgroup-util.c",0x50c,"cg_path_get_unit");
  }
  pcVar5 = (char *)FUN_360d42f0(param_1,"/system/");
  if (pcVar5 == (char *)0x0) {
    return 0xfffffffe;
  }
  local_1c = _DAT_6b04cf44;
  if (pcVar5 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("cgroup","src/shared/cgroup-util.c",0x4e4,"cg_path_decode_unit");
  }
  if (param_2 == (int *)0x0) goto LAB_360d6248;
  __s = strchrnul(pcVar5,0x2f);
  sVar1 = strnlen(pcVar5,(int)__s - (int)pcVar5);
  iVar3 = -(sVar1 + 0xf & 0xfffffff8);
  *(undefined1 *)(sVar1 + ((uint)(auStack_20 + iVar3) >> 3) * 8) = 0;
  pcVar5 = memcpy((void *)(((uint)(auStack_20 + iVar3) >> 3) << 3),pcVar5,sVar1);
  if (pcVar5 == (char *)0x0) {
LAB_360d6244:
    entry();
LAB_360d6248:
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360da580,"src/shared/cgroup-util.c",0x4e5,"cg_path_decode_unit");
  }
  if (*pcVar5 == '_') {
    pcVar5 = pcVar5 + 1;
  }
  iVar2 = FUN_360d747c(pcVar5,1);
  if (iVar2 != 0) {
    iVar2 = FUN_360d7588(pcVar5);
    if (iVar2 == 0) {
LAB_360d6208:
      iVar3 = __strdup(pcVar5);
      if (iVar3 == 0) {
        uVar4 = 0xfffffff4;
      }
      else {
        *param_2 = iVar3;
        uVar4 = 0;
      }
      goto LAB_360d6220;
    }
    if (*__s == '/') {
      do {
        __s = __s + 1;
      } while (*__s == '/');
      pcVar5 = strchrnul(__s,0x2f);
      sVar1 = strnlen(__s,(int)pcVar5 - (int)__s);
      *(undefined1 *)(sVar1 + ((uint)(auStack_20 + (iVar3 - (sVar1 + 0xf & 0xfffffff8))) >> 3) * 8)
           = 0;
      pcVar5 = memcpy((void *)(((uint)(auStack_20 + (iVar3 - (sVar1 + 0xf & 0xfffffff8))) >> 3) << 3
                              ),__s,sVar1);
      if (pcVar5 == (char *)0x0) goto LAB_360d6244;
      if (*pcVar5 == '_') {
        pcVar5 = pcVar5 + 1;
      }
      iVar3 = FUN_360d747c(pcVar5,0);
      if (iVar3 != 0) goto LAB_360d6208;
    }
  }
  uVar4 = 0xffffffea;
LAB_360d6220:
  if (local_1c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar4);
  }
  return uVar4;
}



//==== FUN_360d6344 @ 360d6344 size=164

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_360d6344(int param_1,int *param_2)

{
  char *__s;
  size_t sVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  char *pcVar5;
  undefined1 auStack_20 [4];
  int iStack_1c;
  
  if (param_1 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d908c,"src/shared/cgroup-util.c",0x530,"cg_path_get_user_unit");
  }
  if (param_2 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360da580,"src/shared/cgroup-util.c",0x531,"cg_path_get_user_unit");
  }
  iVar4 = FUN_360d42f0(param_1,"/user/");
  if ((((iVar4 == 0) || (iVar4 = FUN_360d5f10(), iVar4 == 0)) ||
      (iVar4 = FUN_360d5f10(), iVar4 == 0)) ||
     (pcVar5 = (char *)FUN_360d5f10(), pcVar5 == (char *)0x0)) {
    return 0xfffffffe;
  }
  iStack_1c = _DAT_6b04cf44;
  if (pcVar5 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("cgroup","src/shared/cgroup-util.c",0x4e4,"cg_path_decode_unit");
  }
  if (param_2 == (int *)0x0) goto LAB_360d6248;
  __s = strchrnul(pcVar5,0x2f);
  sVar1 = strnlen(pcVar5,(int)__s - (int)pcVar5);
  iVar4 = -(sVar1 + 0xf & 0xfffffff8);
  *(undefined1 *)(sVar1 + ((uint)(auStack_20 + iVar4) >> 3) * 8) = 0;
  pcVar5 = memcpy((void *)(((uint)(auStack_20 + iVar4) >> 3) << 3),pcVar5,sVar1);
  if (pcVar5 == (char *)0x0) {
LAB_360d6244:
    entry();
LAB_360d6248:
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360da580,"src/shared/cgroup-util.c",0x4e5,"cg_path_decode_unit");
  }
  if (*pcVar5 == '_') {
    pcVar5 = pcVar5 + 1;
  }
  iVar2 = FUN_360d747c(pcVar5,1);
  if (iVar2 != 0) {
    iVar2 = FUN_360d7588(pcVar5);
    if (iVar2 == 0) {
LAB_360d6208:
      iVar4 = __strdup(pcVar5);
      if (iVar4 == 0) {
        uVar3 = 0xfffffff4;
      }
      else {
        *param_2 = iVar4;
        uVar3 = 0;
      }
      goto LAB_360d6220;
    }
    if (*__s == '/') {
      do {
        __s = __s + 1;
      } while (*__s == '/');
      pcVar5 = strchrnul(__s,0x2f);
      sVar1 = strnlen(__s,(int)pcVar5 - (int)__s);
      *(undefined1 *)(sVar1 + ((uint)(auStack_20 + (iVar4 - (sVar1 + 0xf & 0xfffffff8))) >> 3) * 8)
           = 0;
      pcVar5 = memcpy((void *)(((uint)(auStack_20 + (iVar4 - (sVar1 + 0xf & 0xfffffff8))) >> 3) << 3
                              ),__s,sVar1);
      if (pcVar5 == (char *)0x0) goto LAB_360d6244;
      if (*pcVar5 == '_') {
        pcVar5 = pcVar5 + 1;
      }
      iVar4 = FUN_360d747c(pcVar5,0);
      if (iVar4 != 0) goto LAB_360d6208;
    }
  }
  uVar3 = 0xffffffea;
LAB_360d6220:
  if (iStack_1c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar3);
  }
  return uVar3;
}



//==== FUN_360d6404 @ 360d6404 size=336

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_360d6404(int param_1,int *param_2)

{
  char *pcVar1;
  char *pcVar2;
  size_t __n;
  int iVar3;
  undefined4 uVar4;
  uint uVar5;
  int *extraout_r1;
  int *piVar6;
  undefined4 extraout_r3;
  uint uVar7;
  undefined1 *puVar8;
  undefined4 unaff_r7;
  uint unaff_r8;
  int extraout_r12;
  undefined1 *puVar9;
  undefined4 uVar10;
  bool bVar11;
  undefined1 auStack_20 [4];
  int local_1c;
  
  puVar8 = &DAT_6b04cf44;
  local_1c = _DAT_6b04cf44;
  if (param_1 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d908c,"src/shared/cgroup-util.c",0x55e,"cg_path_get_machine_name");
  }
  if (param_2 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("machine","src/shared/cgroup-util.c",0x55f,"cg_path_get_machine_name");
  }
  pcVar1 = (char *)FUN_360d42f0(param_1,"/machine/");
  if ((pcVar1 == (char *)0x0) || (pcVar2 = strchrnul(pcVar1,0x2f), pcVar1 == pcVar2)) {
    uVar4 = 0xfffffffe;
  }
  else {
    __n = strnlen(pcVar1,(int)pcVar2 - (int)pcVar1);
    uVar7 = 0;
    iVar3 = -(__n + 0xf & 0xfffffff8);
    puVar9 = auStack_20 + iVar3;
    *(undefined1 *)(__n + ((uint)(auStack_20 + iVar3) >> 3) * 8) = 0;
    pcVar1 = memcpy((void *)(((uint)(auStack_20 + iVar3) >> 3) << 3),pcVar1,__n);
    bVar11 = pcVar1 == (char *)0x0;
    if (bVar11) {
      uVar10 = 0x360d6530;
      piVar6 = extraout_r1;
      uVar4 = extraout_r3;
      iVar3 = extraout_r12;
      uVar5 = entry();
      if (bVar11) {
        puVar9 = (undefined1 *)(uVar5 & unaff_r8 >> 0x15);
        uVar5 = uVar5 & uVar5 >> 2;
        uVar7 = uVar5 & iVar3 << 5;
      }
      *(undefined4 *)(puVar9 + -4) = uVar10;
      *(undefined4 *)(puVar9 + -8) = unaff_r7;
      *(int **)(puVar9 + -0xc) = param_2;
      *(undefined1 **)(puVar9 + -0x10) = puVar8;
      *(uint *)(puVar9 + -0x14) = uVar7;
      *(undefined4 *)(puVar9 + -0x18) = uVar4;
      if (uVar5 == 0) {
                    /* WARNING: Subroutine does not return */
        FUN_360d5c2c(&DAT_360d908c,"src/shared/cgroup-util.c",0x584,"cg_path_get_session");
      }
      if (piVar6 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
        FUN_360d5c2c("session","src/shared/cgroup-util.c",0x585,"cg_path_get_session");
      }
      iVar3 = FUN_360d42f0(uVar5,"/user/");
      if ((iVar3 != 0) && (pcVar1 = (char *)FUN_360d5f10(), pcVar1 != (char *)0x0)) {
        pcVar2 = strchrnul(pcVar1,0x2f);
        if ((7 < (int)pcVar2 - (int)pcVar1) &&
           (iVar3 = memcmp(pcVar2 + -8,".session",8), iVar3 == 0)) {
          iVar3 = __strndup(pcVar1,((int)pcVar2 - (int)pcVar1) + -8);
          if (iVar3 == 0) {
            uVar4 = 0xfffffff4;
          }
          else {
            *piVar6 = iVar3;
            uVar4 = 0;
          }
          return uVar4;
        }
      }
      return 0xfffffffe;
    }
    if (*pcVar1 == '_') {
      pcVar1 = pcVar1 + 1;
    }
    iVar3 = __strdup(pcVar1);
    if (iVar3 == 0) {
      uVar4 = 0xfffffff4;
    }
    else {
      *param_2 = iVar3;
      uVar4 = 0;
    }
  }
  if (local_1c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar4);
  }
  return uVar4;
}



//==== FUN_360d6554 @ 360d6554 size=220

undefined4 FUN_360d6554(int param_1,int *param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  char *__s;
  char *pcVar2;
  undefined4 uVar3;
  
  if (param_1 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d908c,"src/shared/cgroup-util.c",0x584,"cg_path_get_session",param_4);
  }
  if (param_2 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("session","src/shared/cgroup-util.c",0x585,"cg_path_get_session",param_4);
  }
  iVar1 = FUN_360d42f0(param_1,"/user/");
  if ((iVar1 != 0) && (__s = (char *)FUN_360d5f10(), __s != (char *)0x0)) {
    pcVar2 = strchrnul(__s,0x2f);
    if ((7 < (int)pcVar2 - (int)__s) && (iVar1 = memcmp(pcVar2 + -8,".session",8), iVar1 == 0)) {
      iVar1 = __strndup(__s,((int)pcVar2 - (int)__s) + -8);
      if (iVar1 == 0) {
        uVar3 = 0xfffffff4;
      }
      else {
        *param_2 = iVar1;
        uVar3 = 0;
      }
      return uVar3;
    }
  }
  return 0xfffffffe;
}



//==== FUN_360d6650 @ 360d6650 size=300

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_360d6650(int param_1,int param_2)

{
  char *__s;
  char *pcVar1;
  int iVar2;
  size_t __n;
  void *pvVar3;
  undefined4 uVar4;
  undefined1 auStack_28 [4];
  int local_24;
  
  local_24 = _DAT_6b04cf44;
  if (param_1 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d908c,"src/shared/cgroup-util.c",0x5af,"cg_path_get_owner_uid");
  }
  if (param_2 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("uid","src/shared/cgroup-util.c",0x5b0,"cg_path_get_owner_uid");
  }
  __s = (char *)FUN_360d42f0(param_1,"/user/");
  if (__s != (char *)0x0) {
    pcVar1 = strchrnul(__s,0x2f);
    if ((4 < (int)pcVar1 - (int)__s) && (iVar2 = memcmp(pcVar1 + -5,".user",5), iVar2 == 0)) {
      __n = strnlen(__s,((int)pcVar1 - (int)__s) - 5);
      *(undefined1 *)(__n + ((uint)(auStack_28 + -(__n + 0xf & 0xfffffff8)) >> 3) * 8) = 0;
      pvVar3 = memcpy((void *)(((uint)(auStack_28 + -(__n + 0xf & 0xfffffff8)) >> 3) << 3),__s,__n);
      if (pvVar3 == (void *)0x0) {
        uVar4 = 0xfffffff4;
      }
      else {
        uVar4 = FUN_360d37ec(pvVar3,param_2);
      }
      goto LAB_360d6710;
    }
  }
  uVar4 = 0xfffffffe;
LAB_360d6710:
  if (local_24 != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar4);
  }
  return;
}



//==== FUN_360d67a4 @ 360d67a4 size=316

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_360d67a4(char *param_1)

{
  char cVar1;
  int iVar2;
  char *pcVar3;
  size_t __n;
  undefined1 auStack_20 [4];
  int local_1c;
  
  cVar1 = *param_1;
  local_1c = _DAT_6b04cf44;
  if ((((cVar1 != '_' && cVar1 != '\0') && (cVar1 != '.')) &&
      (iVar2 = strcmp(param_1,"notify_on_release"), iVar2 != 0)) &&
     ((iVar2 = strcmp(param_1,"release_agent"), iVar2 != 0 &&
      (iVar2 = strcmp(param_1,"tasks"), iVar2 != 0)))) {
    pcVar3 = strrchr(param_1,0x2e);
    if (pcVar3 == (char *)0x0) {
LAB_360d68d0:
      __strdup(param_1);
      goto LAB_360d6808;
    }
    if (((int)pcVar3 - (int)param_1 != 6) || (iVar2 = memcmp(param_1,"cgroup",6), iVar2 != 0)) {
      __n = strnlen(param_1,(int)pcVar3 - (int)param_1);
      *(undefined1 *)(__n + ((uint)(auStack_20 + -(__n + 0xf & 0xfffffff8)) >> 3) * 8) = 0;
      memcpy((void *)(((uint)(auStack_20 + -(__n + 0xf & 0xfffffff8)) >> 3) << 3),param_1,__n);
      iVar2 = FUN_360d5db4();
      if (iVar2 < 0) goto LAB_360d68d0;
    }
  }
  FUN_360d3a4c(&DAT_360da5e8,param_1);
LAB_360d6808:
  if (local_1c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_360d68fc @ 360d68fc size=164

bool FUN_360d68fc(byte *param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  char *pcVar1;
  uint __c;
  byte *pbVar2;
  
  if (param_1 == (byte *)0x0) {
    return false;
  }
  if ((param_2 != 0) &&
     (pbVar2 = (byte *)FUN_360d34b8(param_1,"name=",param_3,param_4,param_4), pbVar2 != (byte *)0x0)
     ) {
    param_1 = pbVar2;
  }
  __c = (uint)*param_1;
  pbVar2 = param_1;
  if (__c != 0 && __c != 0x5f) {
    while( true ) {
      pbVar2 = pbVar2 + 1;
      pcVar1 = strchr("0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_",__c);
      if (pcVar1 == (char *)0x0) break;
      __c = (uint)*pbVar2;
      if (__c == 0) {
        return (int)pbVar2 - (int)param_1 < 0x1001;
      }
    }
  }
  return false;
}



//==== FUN_360d69a8 @ 360d69a8 size=192

int FUN_360d69a8(int param_1,int param_2,int param_3,int *param_4)

{
  undefined4 uVar1;
  int iVar2;
  char *pcVar3;
  code *UNRECOVERED_JUMPTABLE;
  
  if (param_4 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360da62c,"src/shared/cgroup-util.c",0x1ff,"cg_get_path");
  }
  if ((param_1 != 0) && (iVar2 = FUN_360d68fc(param_1,1), iVar2 == 0)) {
    return -0x16;
  }
  pcVar3 = (char *)__tls_get_addr(&PTR_360e3fdc);
  if (*pcVar3 == '\0') {
    iVar2 = FUN_360d469c("/sys/fs/cgroup");
    if (iVar2 < 1) {
      if (iVar2 == 0) {
        return -2;
      }
      return iVar2;
    }
    *pcVar3 = '\x01';
  }
  iVar2 = 0;
  if (param_1 != 0) {
    iVar2 = FUN_360d5e84();
  }
  if (iVar2 == 0) {
    if (param_3 == 0 || param_2 == 0) {
      if (param_2 == 0) {
        uVar1 = 0xffffffea;
        goto LAB_360d5cc0;
      }
      iVar2 = __strdup();
    }
    else {
      iVar2 = FUN_360d3ff0(param_2,"/",param_3,0);
    }
  }
  else if (param_2 != 0 && param_3 != 0) {
    iVar2 = FUN_360d3ff0("/sys/fs/cgroup/",iVar2,"/",param_2,"/",param_3,0);
  }
  else if (param_2 != 0) {
    iVar2 = FUN_360d3ff0("/sys/fs/cgroup/",iVar2,"/",param_2,0);
  }
  else if (param_3 != 0) {
    iVar2 = FUN_360d3ff0("/sys/fs/cgroup/",iVar2,"/",param_3,0);
  }
  else {
    iVar2 = FUN_360d3a4c("/sys/fs/cgroup/",iVar2);
  }
  if (iVar2 == 0) {
    uVar1 = 0xfffffff4;
  }
  else {
    FUN_360d4264(iVar2);
    uVar1 = 0;
    *param_4 = iVar2;
  }
LAB_360d5cc0:
                    /* WARNING: Could not recover jumptable at 0x360d5cc4. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  iVar2 = (*UNRECOVERED_JUMPTABLE)(uVar1);
  return iVar2;
}



//==== FUN_360d6a80 @ 360d6a80 size=136

int FUN_360d6a80(undefined4 param_1,undefined4 param_2,undefined4 *param_3)

{
  int iVar1;
  DIR *pDVar2;
  int *piVar3;
  int iVar4;
  char *local_14 [2];
  
  iVar4 = 0;
  local_14[0] = (char *)0x0;
  if (param_3 == (undefined4 *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360da65c,"src/shared/cgroup-util.c",0x6e,"cg_enumerate_subgroups");
  }
  iVar1 = FUN_360d69a8(param_1,param_2,0,local_14);
  if (iVar1 < 0) {
    iVar4 = iVar1;
  }
  else {
    pDVar2 = opendir(local_14[0]);
    if (pDVar2 == (DIR *)0x0) {
      piVar3 = __errno_location();
      iVar4 = -*piVar3;
    }
    else {
      *param_3 = pDVar2;
    }
  }
  free(local_14[0]);
  return iVar4;
}



//==== FUN_360d6b14 @ 360d6b14 size=784

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_360d6b14(int param_1,int param_2,int *param_3)

{
  int iVar1;
  size_t __n;
  void *__s1;
  int iVar2;
  int *piVar3;
  size_t sVar4;
  char *pcVar5;
  char acStack_880 [32];
  size_t local_860;
  int *local_85c;
  undefined *local_858;
  int *local_854;
  undefined1 *local_850;
  FILE *local_84c;
  char *local_848;
  char *local_844;
  char *local_840;
  char *local_83c;
  size_t local_834 [2];
  char acStack_82c [4];
  undefined1 auStack_828 [2044];
  int local_2c;
  
  local_854 = (int *)&DAT_6b04cf44;
  local_2c = _DAT_6b04cf44;
  local_85c = param_3;
  if (param_3 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d908c,"src/shared/cgroup-util.c",0x2e8,"cg_pid_get_path");
  }
  if (param_2 < 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("pid >= 0","src/shared/cgroup-util.c",0x2e9,"cg_pid_get_path");
  }
  if (param_1 == 0) {
    local_83c = "name=systemd";
  }
  else {
    iVar1 = FUN_360d68fc(param_1,1);
    if (iVar1 == 0) {
      iVar1 = -0x16;
      goto LAB_360d6d38;
    }
    local_83c = (char *)FUN_360d5e84(param_1);
  }
  pcVar5 = "/proc/self/cgroup";
  if (param_2 != 0) {
    pcVar5 = acStack_880;
    __sprintf_chk(pcVar5,1,0x19,"/proc/%lu/cgroup");
  }
  local_84c = fopen64(pcVar5,"re");
  if (local_84c == (FILE *)0x0) {
    piVar3 = __errno_location();
    if (*piVar3 == 2) {
      iVar1 = -3;
    }
    else {
      iVar1 = -*piVar3;
    }
  }
  else {
    local_850 = auStack_828;
    local_840 = "name=";
    local_844 = acStack_82c;
    local_858 = &DAT_360da6a8;
    __n = strlen(local_83c);
    while (pcVar5 = fgets(acStack_82c,0x800,local_84c), pcVar5 != (char *)0x0) {
      FUN_360d38f8(acStack_82c);
      pcVar5 = strchr(acStack_82c,0x3a);
      if (pcVar5 != (char *)0x0) {
        pcVar5 = pcVar5 + 1;
        local_848 = strchr(pcVar5,0x3a);
        if (local_848 != (char *)0x0) {
          *local_848 = '\0';
          local_834[1] = 0;
          __s1 = (void *)FUN_360d3888(pcVar5,local_834,local_858,local_834 + 1);
          if (__s1 != (void *)0x0) {
            do {
              sVar4 = local_834[0];
              if (local_834[0] == __n) {
                local_860 = local_834[0];
                iVar1 = memcmp(__s1,local_83c,__n);
                sVar4 = local_860;
                if (iVar1 != 0) goto LAB_360d6c90;
LAB_360d6d10:
                iVar2 = __strdup(local_848 + 1);
                if (iVar2 == 0) {
                  iVar1 = -0xc;
                }
                else {
                  iVar1 = 0;
                  *local_85c = iVar2;
                }
                goto LAB_360d6d30;
              }
LAB_360d6c90:
              if (((sVar4 == __n + 5) && (iVar1 = memcmp(__s1,local_840,5), iVar1 == 0)) &&
                 (iVar1 = memcmp((void *)((int)__s1 + 5),local_83c,__n), iVar1 == 0))
              goto LAB_360d6d10;
              __s1 = (void *)FUN_360d3888(pcVar5,local_834,&DAT_360da6a8,local_834 + 1);
            } while (__s1 != (void *)0x0);
          }
        }
      }
    }
    iVar1 = ferror(local_84c);
    if (iVar1 == 0) {
      iVar1 = -2;
    }
    else {
      piVar3 = __errno_location();
      iVar1 = -*piVar3;
    }
LAB_360d6d30:
    fclose(local_84c);
  }
LAB_360d6d38:
  if (local_2c != *local_854) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar1);
  }
  return;
}



//==== FUN_360d6e60 @ 360d6e60 size=152

int FUN_360d6e60(undefined4 *param_1)

{
  int iVar1;
  undefined1 *puVar2;
  undefined1 *puVar3;
  undefined1 *local_14 [2];
  
  if (param_1 == (undefined4 *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d908c,"src/shared/cgroup-util.c",0x457,"cg_get_root_path");
  }
  iVar1 = FUN_360d6b14("name=systemd",1,local_14);
  puVar3 = local_14[0];
  if (-1 < iVar1) {
    puVar2 = (undefined1 *)FUN_360d32ac(local_14[0],"/system");
    if (puVar3 == puVar2) {
      puVar3[1] = 0;
      puVar3 = local_14[0];
    }
    else if (puVar2 != (undefined1 *)0x0) {
      *puVar2 = 0;
      puVar3 = local_14[0];
    }
    iVar1 = 0;
    *param_1 = puVar3;
  }
  return iVar1;
}



//==== FUN_360d6f0c @ 360d6f0c size=364

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_360d6f0c(char *param_1,int *param_2)

{
  size_t sVar1;
  char *pcVar2;
  int iVar3;
  char *pcVar4;
  char *pcVar5;
  char *pcVar6;
  undefined4 uVar7;
  undefined4 *puVar8;
  undefined1 auStack_28 [8];
  char *local_20;
  int local_1c;
  
  puVar8 = (undefined4 *)auStack_28;
  local_20 = (char *)0x0;
  local_1c = _DAT_6b04cf44;
  if (param_2 == (int *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d908c,"src/shared/cgroup-util.c",0x481,"cg_get_machine_path");
  }
  if (param_1 == (char *)0x0) {
    pcVar2 = (char *)0x0;
LAB_360d6f8c:
    iVar3 = FUN_360d6e60(&local_20);
    if (iVar3 < 0) {
      pcVar4 = "";
LAB_360d6fac:
      if (param_1 != (char *)0x0) goto LAB_360d6fb4;
LAB_360d7028:
      pcVar5 = "";
      pcVar6 = pcVar5;
    }
    else {
      pcVar4 = local_20;
      if ((*local_20 != '/') || (local_20[1] != '\0')) goto LAB_360d6fac;
      pcVar4 = "";
      if (param_1 == (char *)0x0) goto LAB_360d7028;
LAB_360d6fb4:
      pcVar5 = "/";
      pcVar6 = pcVar2;
    }
    uVar7 = 0;
    *puVar8 = 0;
    iVar3 = FUN_360d3ff0(pcVar4,"/machine",pcVar5,pcVar6);
    if (iVar3 != 0) {
      *param_2 = iVar3;
      goto LAB_360d6fe0;
    }
  }
  else {
    sVar1 = strlen(param_1);
    iVar3 = -(sVar1 + 0x16 & 0xfffffff8);
    puVar8 = (undefined4 *)(auStack_28 + iVar3);
    pcVar2 = stpcpy(auStack_28 + iVar3 + 8,param_1);
    memcpy(pcVar2,".nspawn",8);
    pcVar2 = (char *)FUN_360d67a4(auStack_28 + iVar3 + 8);
    if (pcVar2 != (char *)0x0) goto LAB_360d6f8c;
  }
  uVar7 = 0xfffffff4;
LAB_360d6fe0:
  free(pcVar2);
  free(local_20);
  if (local_1c != _DAT_6b04cf44) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar7);
  }
  return;
}



//==== FUN_360d70a4 @ 360d70a4 size=228

int FUN_360d70a4(undefined4 param_1,undefined4 *param_2,int *param_3)

{
  int iVar1;
  undefined1 *__ptr;
  undefined1 *puVar2;
  void *local_20;
  undefined1 *local_1c [2];
  
  local_20 = (void *)0x0;
  iVar1 = FUN_360d6e60(&local_20);
  if (-1 < iVar1) {
    iVar1 = FUN_360d6b14("name=systemd",param_1,local_1c);
    __ptr = local_1c[0];
    if (-1 < iVar1) {
      iVar1 = FUN_360d42f0(local_1c[0],local_20);
      if (iVar1 == 0) {
        puVar2 = __ptr;
      }
      else {
        puVar2 = (undefined1 *)(iVar1 + -1);
      }
      if (param_3 != (int *)0x0) {
        iVar1 = __strdup(puVar2);
        if (iVar1 == 0) {
          iVar1 = -0xc;
          free(local_1c[0]);
          goto LAB_360d7148;
        }
        *param_3 = iVar1;
        __ptr = local_1c[0];
      }
      if (param_2 == (undefined4 *)0x0) {
        free(__ptr);
        iVar1 = 0;
      }
      else {
        iVar1 = 0;
        *puVar2 = 0;
        *param_2 = local_1c[0];
      }
    }
  }
LAB_360d7148:
  free(local_20);
  return iVar1;
}



//==== FUN_360d73f8 @ 360d73f8 size=116

int FUN_360d73f8(char *param_1)

{
  int iVar1;
  int iVar2;
  undefined4 *puVar3;
  
  iVar2 = 0;
  puVar3 = &DAT_360e3d70;
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("s","src/shared/unit-name.c",0x31,"unit_type_from_string");
  }
  while( true ) {
    puVar3 = puVar3 + 1;
    if (((char *)*puVar3 != (char *)0x0) && (iVar1 = strcmp((char *)*puVar3,param_1), iVar1 == 0))
    break;
    iVar2 = iVar2 + 1;
    if (iVar2 == 10) {
      return -1;
    }
  }
  return iVar2;
}



//==== FUN_360d747c @ 360d747c size=252

byte * FUN_360d747c(byte *param_1,int param_2)

{
  size_t sVar1;
  byte *pbVar2;
  int iVar3;
  char *pcVar4;
  byte *pbVar5;
  byte *pbVar6;
  byte *pbVar7;
  
  if (param_1 == (byte *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("n","src/shared/unit-name.c",0x46,"unit_name_is_valid");
  }
  sVar1 = strlen((char *)param_1);
  if ((sVar1 < 0x100) &&
     (pbVar2 = (byte *)strrchr((char *)param_1,0x2e), pbVar2 != (byte *)0x0 && pbVar2 != param_1)) {
    pbVar7 = (byte *)0x0;
    iVar3 = FUN_360d73f8(pbVar2 + 1);
    if (-1 < iVar3) {
      if (param_1 < pbVar2) {
        pbVar5 = param_1;
        do {
          pbVar6 = pbVar5 + 1;
          if ((*pbVar5 == 0x40) && (pbVar7 == (byte *)0x0)) {
            pbVar7 = pbVar5;
          }
          pcVar4 = strchr("@0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ:-_.\\",
                          (uint)*pbVar5);
          if (pcVar4 == (char *)0x0) {
            return (byte *)0x0;
          }
          pbVar5 = pbVar6;
        } while (pbVar6 != pbVar2);
        if (pbVar7 != (byte *)0x0) {
          if (pbVar7 == param_1) {
            return (byte *)0x0;
          }
          if (param_2 == 0) {
            return (byte *)(uint)(pbVar7 + 1 != pbVar6);
          }
        }
      }
      pbVar7 = (byte *)0x1;
    }
  }
  else {
    pbVar7 = (byte *)0x0;
  }
  return pbVar7;
}



//==== FUN_360d7588 @ 360d7588 size=80

bool FUN_360d7588(char *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  char *pcVar1;
  
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("n","src/shared/unit-name.c",0x150,"unit_name_is_template",param_4);
  }
  pcVar1 = strchr(param_1,0x40);
  if (pcVar1 == (char *)0x0) {
    return false;
  }
  return pcVar1[1] == '.';
}



//==== FUN_360d7660 @ 360d7660 size=424

int FUN_360d7660(char *param_1,undefined4 *param_2,int *param_3)

{
  FILE *__stream;
  int iVar1;
  size_t sVar2;
  void *__ptr;
  int iVar3;
  int *piVar4;
  uint uVar5;
  void *__ptr_00;
  stat64 sStack_88;
  
  if (param_1 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c(&DAT_360d934c,"src/shared/fileio.c",0x7d,"read_full_file");
  }
  if (param_2 == (undefined4 *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("contents","src/shared/fileio.c",0x7e,"read_full_file");
  }
  __stream = fopen64(param_1,"re");
  if (__stream == (FILE *)0x0) {
    piVar4 = __errno_location();
    return -*piVar4;
  }
  iVar1 = fileno(__stream);
  iVar1 = __fxstat64(3,iVar1,&sStack_88);
  if (iVar1 < 0) {
    piVar4 = __errno_location();
    __ptr = (void *)0x0;
    iVar1 = -*piVar4;
  }
  else if ((int)-(sStack_88.st_size._4_4_ + (uint)(0x400000 < (uint)sStack_88.st_size)) < 0 ==
           (SBORROW4(0,sStack_88.st_size._4_4_) !=
           SBORROW4(-sStack_88.st_size._4_4_,(uint)(0x400000 < (uint)sStack_88.st_size)))) {
    __ptr_00 = (void *)0x0;
    iVar1 = 0;
    uVar5 = (uint)sStack_88.st_size;
    if (sStack_88.st_size._4_4_ < (int)(uint)((uint)sStack_88.st_size == 0)) {
      uVar5 = 0x800;
    }
    while (__ptr = realloc(__ptr_00,uVar5 + 1), __ptr != (void *)0x0) {
      sVar2 = fread((undefined1 *)((int)__ptr + iVar1),1,uVar5 - iVar1,__stream);
      if (sVar2 == 0) {
        iVar3 = ferror(__stream);
        if (iVar3 == 0) {
          *(undefined1 *)((int)__ptr + iVar1) = 0;
          *param_2 = __ptr;
          if (param_3 != (int *)0x0) {
            *param_3 = iVar1;
          }
          iVar1 = 0;
          __ptr = (void *)0x0;
        }
        else {
          piVar4 = __errno_location();
          iVar1 = -*piVar4;
        }
        goto LAB_360d7730;
      }
      iVar1 = iVar1 + sVar2;
      if (0x400000 < uVar5 * 2) {
        iVar1 = -7;
        goto LAB_360d7730;
      }
      uVar5 = uVar5 * 2;
      __ptr_00 = __ptr;
    }
    iVar1 = -0xc;
    __ptr = __ptr_00;
  }
  else {
    __ptr = (void *)0x0;
    iVar1 = -7;
  }
LAB_360d7730:
  free(__ptr);
  fclose(__stream);
  return iVar1;
}



//==== FUN_360d7824 @ 360d7824 size=1332

int FUN_360d7824(int param_1,char *param_2,code *param_3,undefined4 param_4)

{
  byte bVar1;
  undefined1 uVar2;
  int iVar3;
  char *pcVar4;
  int iVar5;
  uint __c;
  int iVar6;
  int iVar7;
  int iVar8;
  int iVar9;
  byte *pbVar10;
  byte *local_3c;
  void *local_38;
  undefined4 local_34;
  undefined4 local_30;
  void *local_2c [2];
  
  local_3c = (byte *)0x0;
  local_38 = (void *)0x0;
  local_34 = 0;
  local_30 = 0;
  local_2c[0] = (void *)0x0;
  if (param_1 == 0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("fname","src/shared/fileio.c",0xcb,"parse_env_file_internal");
  }
  if (param_2 == (char *)0x0) {
                    /* WARNING: Subroutine does not return */
    FUN_360d5c2c("newline","src/shared/fileio.c",0xcc,"parse_env_file_internal");
  }
  iVar3 = FUN_360d7660(param_1,&local_3c,0);
  if (-1 < iVar3) {
    __c = (uint)*local_3c;
    if (__c != 0) {
      iVar9 = 0;
      iVar7 = -1;
      iVar6 = 0;
      iVar8 = -1;
      iVar3 = 0;
      pbVar10 = local_3c;
      do {
        uVar2 = (undefined1)__c;
        switch(iVar9) {
        case 0:
          pcVar4 = strchr("#;",__c);
          if (pcVar4 != (char *)0x0) goto LAB_360d7924;
          pcVar4 = strchr(" \t\n\r",__c);
          if (pcVar4 == (char *)0x0) {
            iVar7 = FUN_360d40e4(&local_38,&local_34,iVar6 + 2);
            if (iVar7 == 0) goto LAB_360d7cf0;
            iVar9 = 1;
            iVar7 = -1;
            *(undefined1 *)((int)local_38 + iVar6) = uVar2;
            iVar6 = iVar6 + 1;
          }
          break;
        case 1:
          pcVar4 = strchr(param_2,__c);
          if (pcVar4 == (char *)0x0) {
            if (__c == 0x3d) {
              iVar9 = 2;
              iVar8 = -1;
            }
            else {
              pcVar4 = strchr(" \t\n\r",__c);
              if (pcVar4 == (char *)0x0) {
                iVar7 = -1;
              }
              else if (iVar7 == -1) {
                iVar7 = iVar6;
              }
              iVar5 = FUN_360d40e4(&local_38,&local_34,iVar6 + 2);
              if (iVar5 == 0) goto LAB_360d7cf0;
              *(undefined1 *)((int)local_38 + iVar6) = uVar2;
              iVar6 = iVar6 + 1;
            }
          }
          else {
            iVar9 = 0;
            iVar6 = 0;
          }
          break;
        case 2:
          pcVar4 = strchr(param_2,__c);
          if (pcVar4 == (char *)0x0) {
            if (__c == 0x27) goto LAB_360d79f8;
            if (__c == 0x22) goto LAB_360d7a14;
            if (__c == 0x5c) {
              iVar9 = 4;
            }
            else {
              pcVar4 = strchr(" \t\n\r",__c);
              if (pcVar4 == (char *)0x0) goto LAB_360d7b60;
            }
          }
          else {
            *(undefined1 *)((int)local_38 + iVar6) = 0;
            if (local_2c[0] != (void *)0x0) {
              *(undefined1 *)((int)local_2c[0] + iVar3) = 0;
            }
LAB_360d7ad4:
            if (iVar7 != -1) {
              *(undefined1 *)((int)local_38 + iVar7) = 0;
            }
            iVar3 = (*param_3)(local_38,local_2c[0],param_4);
            if (iVar3 < 0) goto LAB_360d7cd8;
            iVar3 = 0;
            local_2c[0] = (void *)0x0;
            iVar9 = 0;
            local_30 = 0;
            iVar6 = 0;
          }
          break;
        case 3:
          pcVar4 = strchr(param_2,__c);
          if (pcVar4 != (char *)0x0) {
            *(undefined1 *)((int)local_38 + iVar6) = 0;
            if (local_2c[0] != (void *)0x0) {
              *(undefined1 *)((int)local_2c[0] + iVar3) = 0;
            }
            if (iVar8 != -1) {
              *(undefined1 *)((int)local_2c[0] + iVar8) = 0;
            }
            goto LAB_360d7ad4;
          }
          if (__c == 0x5c) {
            iVar9 = 4;
            iVar8 = -1;
          }
          else {
            pcVar4 = strchr(" \t\n\r",__c);
            if (pcVar4 == (char *)0x0) {
              iVar8 = -1;
            }
            else if (iVar8 == -1) {
              iVar8 = iVar3;
            }
LAB_360d7bb4:
            iVar5 = FUN_360d40e4(local_2c,&local_30,iVar3 + 2);
            if (iVar5 == 0) goto LAB_360d7cf0;
            *(undefined1 *)((int)local_2c[0] + iVar3) = uVar2;
            iVar3 = iVar3 + 1;
          }
          break;
        case 4:
          pcVar4 = strchr(param_2,__c);
          if (pcVar4 == (char *)0x0) {
LAB_360d7b60:
            iVar9 = FUN_360d40e4(local_2c,&local_30,iVar3 + 2);
            if (iVar9 == 0) {
LAB_360d7cf0:
              iVar3 = -0xc;
              free(local_2c[0]);
              goto LAB_360d798c;
            }
            iVar9 = 3;
            *(undefined1 *)((int)local_2c[0] + iVar3) = uVar2;
            iVar3 = iVar3 + 1;
          }
          else {
            iVar9 = 3;
          }
          break;
        case 5:
          if (__c == 0x27) {
LAB_360d7bdc:
            iVar9 = 2;
          }
          else {
            if (__c != 0x5c) goto LAB_360d7bb4;
            iVar9 = 6;
          }
          break;
        case 6:
          pcVar4 = strchr(param_2,__c);
          if (pcVar4 == (char *)0x0) {
            iVar9 = FUN_360d40e4(local_2c,&local_30,iVar3 + 2);
            if (iVar9 == 0) goto LAB_360d7cf0;
            iVar9 = 5;
            *(undefined1 *)((int)local_2c[0] + iVar3) = uVar2;
            iVar3 = iVar3 + 1;
          }
          else {
LAB_360d79f8:
            iVar9 = 5;
          }
          break;
        case 7:
          if (__c == 0x22) goto LAB_360d7bdc;
          if (__c != 0x5c) goto LAB_360d7bb4;
          iVar9 = 8;
          break;
        case 8:
          pcVar4 = strchr(param_2,__c);
          if (pcVar4 == (char *)0x0) {
            iVar9 = FUN_360d40e4(local_2c,&local_30,iVar3 + 2);
            if (iVar9 == 0) goto LAB_360d7cf0;
            iVar9 = 7;
            *(undefined1 *)((int)local_2c[0] + iVar3) = uVar2;
            iVar3 = iVar3 + 1;
          }
          else {
LAB_360d7a14:
            iVar9 = 7;
          }
          break;
        case 9:
          if (__c == 0x5c) {
            iVar9 = 10;
          }
          else {
            pcVar4 = strchr(param_2,__c);
            if (pcVar4 != (char *)0x0) {
              iVar9 = 0;
            }
          }
          break;
        case 10:
LAB_360d7924:
          iVar9 = 9;
        }
        pbVar10 = pbVar10 + 1;
        bVar1 = *pbVar10;
        __c = (uint)bVar1;
      } while (__c != 0);
      if (iVar9 - 2U < 7) {
        *(byte *)((int)local_38 + iVar6) = bVar1;
        if (local_2c[0] != (void *)0x0) {
          *(byte *)((int)local_2c[0] + iVar3) = bVar1;
        }
        if ((iVar9 == 3) && (iVar8 != -1)) {
          *(undefined1 *)((int)local_2c[0] + iVar8) = 0;
        }
        if (iVar7 != -1) {
          *(undefined1 *)((int)local_38 + iVar7) = 0;
        }
        iVar3 = (*param_3)(local_38,local_2c[0],param_4);
        if (iVar3 < 0) {
LAB_360d7cd8:
          free(local_2c[0]);
          goto LAB_360d798c;
        }
      }
    }
    iVar3 = 0;
  }
LAB_360d798c:
  free(local_38);
  free(local_3c);
  return iVar3;
}



//==== FUN_360d7d84 @ 360d7d84 size=76

void FUN_360d7d84(undefined4 param_1,undefined *param_2)

{
  if (param_2 == (undefined *)0x0) {
    param_2 = &DAT_360d8c14;
  }
  FUN_360d7824(param_1,param_2,&LAB_360d75e4);
  return;
}



//==== FUN_360d7dd8 @ 360d7dd8 size=492

ulonglong FUN_360d7dd8(uint param_1,uint param_2)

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
                    /* WARNING: Could not recover jumptable at 0x360d7e0c. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    uVar34 = (*(code *)(iVar2 * 0xc + 0x360d7e14))();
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



//==== FUN_360d7fc4 @ 360d7fc4 size=32

void FUN_360d7fc4(undefined4 param_1,int param_2)

{
  if (param_2 == 0) {
    raise(8);
    return;
  }
  FUN_360d7dd8();
  return;
}



//==== FUN_360d8268 @ 360d8268 size=76

void FUN_360d8268(undefined4 param_1,undefined4 param_2,int param_3,int param_4)

{
  if (param_4 == 0 && param_3 == 0) {
    raise(8);
    return;
  }
  FUN_360d82f0();
  return;
}



//==== FUN_360d82b4 @ 360d82b4 size=60

void FUN_360d82b4(uint param_1,int param_2,undefined4 param_3,undefined4 param_4,int *param_5)

{
  uint uVar1;
  longlong lVar2;
  
  lVar2 = FUN_360d832c();
  lVar2 = lVar2 * CONCAT44(param_4,param_3);
  uVar1 = (uint)lVar2;
  *param_5 = param_1 - uVar1;
  param_5[1] = param_2 - ((int)((ulonglong)lVar2 >> 0x20) + (uint)(param_1 < uVar1));
  return;
}



//==== FUN_360d82f0 @ 360d82f0 size=60

void FUN_360d82f0(uint param_1,int param_2,undefined4 param_3,undefined4 param_4,int *param_5)

{
  uint uVar1;
  longlong lVar2;
  
  lVar2 = FUN_360d87b8();
  lVar2 = lVar2 * CONCAT44(param_4,param_3);
  uVar1 = (uint)lVar2;
  *param_5 = param_1 - uVar1;
  param_5[1] = param_2 - ((int)((ulonglong)lVar2 >> 0x20) + (uint)(param_1 < uVar1));
  return;
}



//==== FUN_360d832c @ 360d832c size=1164

undefined8 FUN_360d832c(uint param_1,uint param_2,uint param_3,uint param_4)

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
      iVar2 = FUN_360d7dd8(uVar11,uVar13);
      FUN_360d7fc4(uVar11,uVar13);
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
      uVar3 = FUN_360d7dd8(uVar6 - uVar11,uVar13);
      FUN_360d7fc4(uVar6 - uVar11,uVar13);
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
        param_3 = FUN_360d7dd8(1,0);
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
        iVar2 = FUN_360d7dd8(uVar6,uVar13);
        FUN_360d7fc4(uVar6,uVar13);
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
        uVar5 = FUN_360d7dd8(uVar6 - uVar7,uVar13);
        FUN_360d7fc4(uVar6 - uVar7,uVar13);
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
      iVar4 = FUN_360d7dd8(iVar2,uVar13);
      FUN_360d7fc4(iVar2,uVar13);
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
      uVar5 = FUN_360d7dd8(uVar8 - uVar6,uVar13);
      FUN_360d7fc4(uVar8 - uVar6,uVar13);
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
      iVar4 = FUN_360d7dd8(uVar13,uVar11);
      FUN_360d7fc4(uVar13,uVar11);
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
      uVar5 = FUN_360d7dd8(uVar6 - uVar13,uVar11);
      FUN_360d7fc4(uVar6 - uVar13,uVar11);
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



//==== FUN_360d87b8 @ 360d87b8 size=1072

ulonglong FUN_360d87b8(uint param_1,uint param_2,uint param_3,uint param_4)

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
        param_3 = FUN_360d7dd8(1,0);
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
        iVar2 = FUN_360d7dd8(uVar3,uVar9);
        uVar11 = param_3 & 0xffff;
        FUN_360d7fc4(uVar3,uVar9);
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
        uVar6 = FUN_360d7dd8(uVar7 - uVar3,uVar9);
        FUN_360d7fc4(uVar7 - uVar3,uVar9);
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
      iVar5 = FUN_360d7dd8(iVar2,uVar9);
      FUN_360d7fc4(iVar2,uVar9);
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
      uVar6 = FUN_360d7dd8(uVar4 - uVar7,uVar9);
      FUN_360d7fc4(uVar4 - uVar7,uVar9);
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
    iVar2 = FUN_360d7dd8(param_2,uVar9);
    FUN_360d7fc4(param_2,uVar9);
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
    uVar4 = FUN_360d7dd8(uVar7 - uVar3,uVar9);
    FUN_360d7fc4(uVar7 - uVar3,uVar9);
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
      iVar5 = FUN_360d7dd8(uVar3,uVar9);
      FUN_360d7fc4(uVar3,uVar9);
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
      uVar6 = FUN_360d7dd8(uVar7 - uVar3,uVar9);
      FUN_360d7fc4(uVar7 - uVar3,uVar9);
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
        if (!(param_1 << iVar8 < (uint)lVar1 && uVar7 - uVar10 == uVar4)) goto LAB_360d88ac;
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
LAB_360d88ac:
  return CONCAT44(uVar3,uVar9);
}



//==== _DT_FINI @ 360d8be8 size=8

void _DT_FINI(void)

{
  return;
}



