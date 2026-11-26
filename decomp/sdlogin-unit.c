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



